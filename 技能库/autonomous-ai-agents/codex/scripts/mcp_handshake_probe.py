# -*- coding: utf-8 -*-
"""MCP 服务器握手探测：验证 stdio 类 MCP 服务器自身是否健康。

用途：当 Codex 或其他客户端「配置了 MCP 服务器但模型用不到工具」时，先用本脚本
排除服务器自身的问题。本脚本只测服务器能不能正确回应 JSON-RPC，不涉及客户端集成——
握手通过而模型仍拿不到工具，就是客户端集成层的问题。

用法：改下面两个常量，然后直接运行。
    python mcp_handshake_probe.py

判定：能打印出 serverInfo 与工具名数组即为健康。若报连接错误或超时，先查
server 脚本路径、解释器、依赖，与客户端配置无关。
"""

import json
import subprocess
import sys

# ── 按实际环境修改这两行 ──────────────────────────────────────────
PYTHON = sys.executable                                  # 服务器用哪个解释器跑
SERVER_SCRIPT = r"C:\Users\<用户名>\.codex\openviking_mcp.py"   # 服务器脚本绝对路径
# ────────────────────────────────────────────────────────────

# 需要调用的工具名与参数（留空则只握手，不调工具）
TOOL_NAME = ""
TOOL_ARGS: dict = {}


def main() -> int:
    proc = subprocess.Popen(
        [PYTHON, SERVER_SCRIPT],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, encoding="utf-8", bufsize=1,
    )

    messages = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2024-11-05", "capabilities": {},
                    "clientInfo": {"name": "probe", "version": "1.0"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
    ]
    if TOOL_NAME:
        messages.append({"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                         "params": {"name": TOOL_NAME, "arguments": TOOL_ARGS}})

    for msg in messages:
        proc.stdin.write(json.dumps(msg) + "\n")
    proc.stdin.flush()

    expected = 3 if TOOL_NAME else 2
    seen = set()
    for _ in range(expected):
        line = proc.stdout.readline()
        if not line:
            break
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            print("[警告] 收到非 JSON 行，服务器可能把日志写进了 stdout：", line[:120])
            continue
        msg_id = data.get("id")
        seen.add(msg_id)
        if msg_id == 1:
            result = data.get("result") or {}
            print("[1] initialize ->", result.get("protocolVersion"), result.get("serverInfo"))
        elif msg_id == 2:
            names = [t.get("name") for t in (data.get("result") or {}).get("tools") or []]
            print("[2] tools/list ->", names)
        elif msg_id == 3:
            content = (data.get("result") or {}).get("content") or []
            text = "".join(c.get("text", "") for c in content if isinstance(c, dict))
            print("[3] tools/call ->", f"返回 {len(text)} 字符")
            print("    前 200 字:", text[:200].replace("\n", " | "))

    proc.terminate()
    try:
        err = proc.stderr.read()
    except Exception:
        err = ""
    if err and err.strip():
        print("[stderr]", err[:400])

    ok = {1, 2}.issubset(seen) and (not TOOL_NAME or 3 in seen)
    print()
    print("结论:", "服务器自身健康" if ok else "服务器未能完成握手，先查脚本路径与依赖")
    if ok:
        print("提示: 握手通过不代表模型能用。还要验证客户端是否把工具放进了模型工具清单。")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
