"""Local OpenAI-shaped recorder: shows the path Hermes actually calls.

    python fake_llm_probe.py [port] [reset]

The first argument is the port (default 8123); pass "reset" as the second to truncate the log.
Every request is appended to requests.jsonl next to this script (method, path, body head,
headers minus secrets).

Point a throwaway HERMES_HOME's .env at http://127.0.0.1:<port>/v1 to capture the wire — an inline
environment override does NOT win over .env.

NOTE: streaming requests are answered with a single non-SSE body on purpose; the client then fails
with "... stream did not emit a terminal response", which is enough to identify the transport.
Serve real SSE events only if you need a full turn to succeed.
"""
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

LOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "requests.jsonl")
PORT = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 8123


class H(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _log(self, method, path, body):
        rec = {
            "t": time.strftime("%H:%M:%S"),
            "method": method,
            "path": path,
            "len": len(body),
            "head": body[:300].decode("utf-8", "replace"),
            "extras": {k: v for k, v in self.headers.items()
                       if k.lower() not in ("authorization", "content-length", "content-type",
                                            "accept", "host", "connection", "accept-encoding")},
        }
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def do_POST(self):
        n = int(self.headers.get("content-length") or 0)
        body = self.rfile.read(n) if n else b""
        self._log("POST", self.path, body)
        if "responses" in self.path:
            payload = {"id": "resp_probe", "object": "response", "status": "completed",
                       "model": "probe",
                       "output": [{"type": "message", "id": "msg_1", "role": "assistant",
                                   "content": [{"type": "output_text", "text": "ok", "annotations": []}]}],
                       "usage": {"input_tokens": 5, "output_tokens": 1, "total_tokens": 6}}
        else:
            payload = {"id": "chatcmpl_probe", "object": "chat.completion", "model": "probe",
                       "choices": [{"index": 0, "message": {"role": "assistant", "content": "ok"},
                                    "finish_reason": "stop"}],
                       "usage": {"prompt_tokens": 5, "completion_tokens": 1, "total_tokens": 6}}
        data = json.dumps(payload, ensure_ascii=False).encode()
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._log("GET", self.path, b"")
        data = b'{"object":"list","data":[]}'
        self.send_response(200)
        self.send_header("content-type", "application/json")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[2] == "reset" and os.path.exists(LOG):
        open(LOG, "w").close()
    print(f"recording to {LOG} on 127.0.0.1:{PORT}")
    ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
