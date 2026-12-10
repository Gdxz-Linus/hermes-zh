# -*- coding: utf-8 -*-
"""LLM gateway quality probe: latency, packet loss, throughput.

Three layers, each statistically summarized:
  1. TCP connect latency x30        - pure network path
  2. HTTP GET /v1/models x30        - request/response round trip (incl. gateway)
  3. POST /v1/responses x20 (low)   - end-to-end inference latency + tok/s

Packet loss = TCP failures + HTTP failures (timeouts / 5xx).

Usage: python gateway_quality_probe.py [BASE_URL]
  BASE_URL default http://<服务器地址>:8006 ; API key read from
  %LOCALAPPDATA%\\hermes\\.env (LLM_GW_API_KEY).

Compare runs by diffing the medians; single-run p95/max on inference latency
is dominated by per-request output length randomness, not the path.
"""
import socket, time, json, os, sys, statistics, urllib.request, urllib.error

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://<服务器地址>:8006"
HOST_PORT = BASE.split("//", 1)[-1].split("/")[0]
HOST, _, PORT = HOST_PORT.partition(":")
PORT = int(PORT or 80)

def key_from_hermes_env():
    p = os.path.expandvars(r"%LOCALAPPDATA%\hermes\.env")
    if os.path.isfile(p):
        for line in open(p, encoding="utf-8", errors="replace"):
            if line.startswith("LLM_GW_API_KEY="):
                return line.split("=", 1)[1].strip()
    return os.environ.get("LLM_GW_API_KEY")

KEY = key_from_hermes_env()
if not KEY:
    sys.exit("no LLM_GW_API_KEY (hermes .env or environment)")

def stats(xs):
    if not xs:
        return "n=0"
    xs = sorted(xs)
    p95 = xs[max(0, int(len(xs) * 0.95) - 1)]
    return (f"n={len(xs)} min={xs[0]:.1f} med={statistics.median(xs):.1f} "
            f"mean={statistics.mean(xs):.1f} p95={p95:.1f} max={xs[-1]:.1f}")

# 1. TCP
lat, fail = [], 0
for _ in range(30):
    t0 = time.perf_counter()
    try:
        s = socket.create_connection((HOST, PORT), timeout=3); s.close()
        lat.append((time.perf_counter() - t0) * 1000)
    except OSError:
        fail += 1
    time.sleep(0.05)
print(f"[TCP] {stats(lat)} ms | loss {fail}/30 ({fail/30*100:.1f}%)")

# 2. HTTP
hlat, hfail = [], 0
for _ in range(30):
    req = urllib.request.Request(f"{BASE}/v1/models")
    req.add_header("Authorization", "Bearer " + KEY)
    t0 = time.perf_counter()
    try:
        r = urllib.request.urlopen(req, timeout=5); r.read()
        hlat.append((time.perf_counter() - t0) * 1000)
    except urllib.error.HTTPError as e:
        if e.code >= 500: hfail += 1
    except Exception:
        hfail += 1
    time.sleep(0.05)
print(f"[HTTP] {stats(hlat)} ms | fail {hfail}/30")

# 3. Inference
ilat, ifail, tps = [], 0, []
for _ in range(20):
    body = json.dumps({"model": "glm-5.3-flash",
        "input": [{"role": "user", "content": [{"type": "input_text", "text": "说'好'"}]}],
        "reasoning": {"effort": "low"}, "max_output_tokens": 500, "store": False}).encode()
    req = urllib.request.Request(f"{BASE}/v1/responses", data=body)
    req.add_header("Authorization", "Bearer " + KEY)
    req.add_header("Content-Type", "application/json")
    t0 = time.perf_counter()
    try:
        d = json.loads(urllib.request.urlopen(req, timeout=60).read())
        wall = time.perf_counter() - t0
        ilat.append(wall * 1000)
        ot = (d.get("usage", {}) or {}).get("output_tokens") or 0
        if wall > 0 and ot: tps.append(ot / wall)
    except Exception:
        ifail += 1
    time.sleep(0.3)
print(f"[INFER] latency {stats(ilat)} ms | {statistics.mean(tps):.1f} tok/s (n={len(tps)}) | fail {ifail}/20")
