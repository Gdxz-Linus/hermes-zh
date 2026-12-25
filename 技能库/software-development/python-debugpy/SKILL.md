---
name: python-debugpy
description: "用于排查 Python 缺陷时：pdb 交互终端与 debugpy 远程协议（DAP）。"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos]
metadata:
  hermes:
    tags: [debugging, python, pdb, debugpy, breakpoints, dap, post-mortem]
    related_skills: [systematic-debugging, node-inspect-debugger]
---

# Python 调试器（pdb + debugpy）

## 概述

三种工具，按情形选用：

| 工具 | 适用情形 |
|---|---|
| **`breakpoint()` + pdb** | 本地、交互式、最简单。在源码中加入 `breakpoint()`，正常运行时即在该行处得到一个 REPL。 |
| **`python -m pdb`** | 无需改动源码，即在 pdb 下启动已有脚本。适合快速探查。 |
| **`debugpy`** | 远程 / 无头 / “附加到已在运行的进程”。使用 DAP，可从终端以脚本方式驱动，适用于长期存活的进程（gateway、daemon、PTY 子进程）。 |

**从 `breakpoint()` 开始。** 它是能够奏效的最省事做法。

## 使用时机

- 测试失败，而回溯信息未揭示某个值为何出错
- 需要单步执行某个函数，并观察集合的变更过程
- 长期运行的进程（hermes gateway、tui_gateway）行为异常，而无法重启它
- 事后剖析：近似生产环境的代码中抛出异常，而你想在崩溃现场检查局部变量
- 子进程 / 子任务（Python `_SlashWorker`、PTY bridge worker）才是缺陷真正的所在

**不适用于：** `print()` / `logging.debug` 一分钟内即可解决的问题，或 `pytest -vv --tb=long --showlocals` 已经揭示的问题。

## pdb 速查

在任意 pdb 提示符（`(Pdb)`）内：

| 命令 | 动作 |
|---|---|
| `h` / `h cmd` | 帮助 |
| `n` | 下一行（步过） |
| `s` | 步入 |
| `r` | 从当前函数返回 |
| `c` | 继续 |
| `unt N` | 继续执行至第 N 行 |
| `j N` | 跳转至第 N 行（仅限同一函数内） |
| `l` / `ll` | 列出当前行附近的源码 / 整个函数 |
| `w` | 位置（栈回溯） |
| `u` / `d` | 在栈中上移 / 下移 |
| `a` | 打印当前函数的参数 |
| `p expr` / `pp expr` | 打印 / 美化打印表达式 |
| `display expr` | 每次停下时自动打印 expr |
| `b file:line` | 设置断点 |
| `b func` | 在函数入口处断住 |
| `b file:line, cond` | 条件断点 |
| `cl N` | 清除第 N 号断点 |
| `tbreak file:line` | 一次性断点 |
| `!stmt` | 执行任意 Python（包括赋值） |
| `interact` | 在当前作用域进入完整的 Python REPL（Ctrl+D 退出） |
| `q` | 退出 |

`interact` 命令最为强大——你可以导入任意模块、检查复杂对象，甚至调用会改变状态的方法。局部变量默认只读；要从 `(Pdb)` 提示符修改其值，使用 `!x = 42`。

## 方案 1：本地断点

最省事。编辑该文件：

```python
def compute(x, y):
    result = some_helper(x)
    breakpoint()           # <-- drops into pdb here
    return result + y
```

正常执行该代码。你会停在 `breakpoint()` 那一行，并拥有对局部变量的完整访问权。

**提交前不要忘记移除 `breakpoint()`。** 使用 `git diff`，或使用带 `pattern="breakpoint\(\)"`、`file_glob="*.py"` 的 `search_files`。

## 方案 2：在 pdb 下启动脚本（不改源码）

```bash
python -m pdb path/to/script.py arg1 arg2
# Lands at first line of script
(Pdb) b path/to/script.py:42
(Pdb) c
```

## 方案 3：调试 pytest 测试

使用 `terminal` 与规范运行器进行非交互式诊断：

```bash
# Show locals in tracebacks without pdb:
scripts/run_tests.sh tests/path/to/test_file.py --showlocals --tb=long
```

`scripts/run_tests.sh` 在独立的子进程中捕获每个文件的输出，因此 `--pdb`
或 `--trace` 无法在其中提供交互式提示符。若只需交互式调试器，
请使用方案 5 中准备的独立开发/测试解释器（绝不要使用生产代次）：

```bash
.venv/bin/python -m pytest tests/foo_test.py::test_bar --pdb
```

这样做绕过了封闭环境的保障——调试时无妨，但推送前应在包装运行器下重跑确认。

## 方案 4：对任意异常做事后剖析

```python
import pdb, sys
try:
    run_the_thing()
except Exception:
    pdb.post_mortem(sys.exc_info()[2])
```

或包裹整个脚本：

```bash
python -m pdb -c continue script.py
# When it crashes, pdb catches it and you're in the frame of the exception
```

或在 repl/jupyter 中设置全局钩子：

```python
import sys
def excepthook(etype, value, tb):
    import pdb; pdb.post_mortem(tb)
sys.excepthook = excepthook
```

## 方案 5：用 debugpy 远程调试（附加到正在运行的进程）

适用于长期存活的进程：Hermes gateway、tui_gateway、常驻守护进程（daemon）、
已经行为异常且无法干净重启的进程。

### 准备

对 Hermes，请使用独立的开发检出与数据主目录，而非正在运行的生产
代次。遵循
[PM 开发者工作流](https://hermesagent.com/docs/reference/package-management#developer-workflow)
并激活该检出——PowerShell：`. .\activate.ps1`。声明的 `dev`
额外依赖包含 debugpy，而 PM 激活不会同步它（`all` 将其排除）。
通过 `terminal`，用准备好的检出中的 Python 构建一套全新的、调用方专属的
调试/测试环境：

```bash
source ./activate
python -m pm.build_env --source . --out .venv --group dev --group test
.venv/bin/python -c "import debugpy; print(debugpy.__file__)"
```

该输出目录不得已经存在。重建前先停止其进程，并仅移除那个一次性的环境
（有意为之）。为调试目标保持同一个隔离的
`HERMES_HOME`。`.venv/bin/python` 是这套显式构建的
调试环境，而非猜测得到的应用 venv，下述模式均通过它执行。不要向
正在运行的生产环境添加 debugpy；在那里复现问题时，只能使用已准备好的
调试目标，或在开发环境中安排重启。

### 模式 A：修改源码——进程在启动时等待调试器

在入口点顶部附近（或待调试的函数内）加入：

```python
import debugpy
debugpy.listen(("127.0.0.1", 5678))
print("debugpy listening on 5678, waiting for client...", flush=True)
debugpy.wait_for_client()
debugpy.breakpoint()       # optional: pause immediately once attached
```

启动该进程；它会阻塞在 `wait_for_client()` 上。

### 模式 B：不改源码——用 `-m debugpy` 启动

```bash
.venv/bin/python -m debugpy --listen 127.0.0.1:5678 --wait-for-client your_script.py arg1
```

模块入口的等价写法：

```bash
.venv/bin/python -m debugpy --listen 127.0.0.1:5678 --wait-for-client -m your.module
```

### 模式 C：附加到已在运行的进程

需要 PID，且目标环境中已预装 debugpy：

```bash
.venv/bin/python -m debugpy --listen 127.0.0.1:5678 --pid <pid>
# debugpy injects itself into the process. Then attach a client as below.
```

部分内核/安全配置会阻止基于 ptrace 的注入（`/proc/sys/kernel/yama/ptrace_scope`）。可用如下方式修正：
```bash
echo 0 | sudo tee /proc/sys/kernel/yama/ptrace_scope
```

### 从终端连接客户端

终端侧最简单的 DAP 客户端是 VS Code CLI 或一个小脚本。在 Hermes 内部有两个可行选项：

**选项 1：`debugpy` 自带的 CLI REPL**——并非官方特性，而是一个极小的 DAP 客户端脚本：

```python
# ~/.hermes/cache/scratch/dap_client.py
import socket, json, itertools, time, sys

HOST, PORT = "127.0.0.1", 5678
s = socket.create_connection((HOST, PORT))
seq = itertools.count(1)

def send(msg):
    msg["seq"] = next(seq)
    body = json.dumps(msg).encode()
    s.sendall(f"Content-Length: {len(body)}\r\n\r\n".encode() + body)

def recv():
    header = b""
    while b"\r\n\r\n" not in header:
        header += s.recv(1)
    length = int(header.decode().split("Content-Length:")[1].split("\r\n")[0].strip())
    body = b""
    while len(body) < length:
        body += s.recv(length - len(body))
    return json.loads(body)

send({"type": "request", "command": "initialize", "arguments": {"adapterID": "python"}})
print(recv())
send({"type": "request", "command": "attach", "arguments": {}})
print(recv())
send({"type": "request", "command": "setBreakpoints",
      "arguments": {"source": {"path": sys.argv[1]},
                    "breakpoints": [{"line": int(sys.argv[2])}]}})
print(recv())
send({"type": "request", "command": "configurationDone"})
# ... loop reading events and sending continue/stepIn/etc.
```

用于一次性自动化尚可，作为交互式体验则很痛苦。

**选项 2：从 VS Code / Cursor / Zed 附加**——若用户已打开其中之一，可添加 `launch.json`：

```json
{
  "name": "Attach to Hermes",
  "type": "debugpy",
  "request": "attach",
  "connect": { "host": "127.0.0.1", "port": 5678 },
  "justMyCode": false,
  "pathMappings": [
    { "localRoot": "${workspaceFolder}", "remoteRoot": "<hermes-agent-repo>" }
  ]
}
```

**选项 3：放弃 DAP，改用 `remote-pdb`**——这通常才是终端智能体真正想要的：

对于独立自有的 Python 项目，在该项目的开发依赖中声明 `remote-pdb`，
并通过该项目的包管理器准备其调试环境。这不是 Hermes SDK 的安装做法。
对 Hermes，优先使用已声明的 debugpy 依赖；下面的 remote-pdb 示例
要求单独声明、全新构建的调试环境，绝不可就地 pip install 到
选定的应用代次中。

在你的代码中：
```python
from remote_pdb import set_trace
set_trace(host="127.0.0.1", port=4444)   # blocks until connection
```

然后在终端中：
```bash
nc 127.0.0.1 4444
# You get a (Pdb) prompt exactly as if debugging locally.
```

当 `debugpy` 的 DAP 协议过于繁重时，`remote-pdb` 是最干净、对智能体最友好的选择。仅当你确实需要 IDE 集成时才使用 `debugpy`。

## 调试 Hermes 专属进程

### 测试
见方案 3。包装运行器会捕获子进程输出，因此要交互式使用 pdb，请直接运行 pytest。

### `run_agent.py` / CLI —— 一次性
在准备好的调试检出中，于可疑行附近加入 `breakpoint()`，然后
运行 `python hermes`。执行到暂停点时会交还控制权给你的终端。

### `tui_gateway` 子进程（由 `hermes --tui` 派生）
该网关作为 Node TUI 的子进程运行。可选：

**A. 修改网关源码：**
```python
# tui_gateway/server.py near the top of serve()
import debugpy
debugpy.listen(("127.0.0.1", 5678))
debugpy.wait_for_client()
```
从准备好的调试检出启动 `python hermes --tui`。TUI 会看起来卡住（其后端正在等待）。附加一个客户端；执行会在你 `continue` 时恢复。在假定子进程继承了调试环境之前，先检查该子进程的解释器与导入项。

**B. 在特定处理程序处使用 `remote-pdb`：**
```python
from remote_pdb import set_trace
set_trace(host="127.0.0.1", port=4444)   # in the RPC handler you want to trap
```
从 TUI 触发对应的斜杠命令，然后在另一个终端执行 `nc 127.0.0.1 4444`。

### `_SlashWorker` 子进程
同样的模式——在 worker 的 `exec` 路径中使用带 `set_trace()` 的 `remote-pdb`。该 worker 跨斜杠命令持久存在，因此首次触发会阻塞直到你连接；之后的斜杠命令正常通过，除非你重新布设。

### 网关（`gateway/run.py`）
长期存活。在处理程序处使用 `remote-pdb`，或者若你本来就要重启网关，则使用带 `--wait-for-client` 的 `debugpy`。

## 常见陷阱

1. **在并行或捕获输出的运行器下，pdb 会静默失效。** 你看不到提示符，测试只是挂住（pytest-xdist 与 `scripts/run_tests.sh` 按文件捕获的子进程都是如此）。要交互式调试，请直接对单个文件运行 pytest。

2. **在 CI / 非 TTY 环境下，`breakpoint()` 会挂住进程。** 本地使用是安全的；绝不要提交它。加一道 pre-commit grep 作为安全网。

3. **`PYTHONBREAKPOINT=0`** 会禁用所有 `breakpoint()` 调用。若断点未命中，先检查该环境变量：
   ```bash
   echo $PYTHONBREAKPOINT
   ```

4. **只有当你也调用 `wait_for_client()` 时，`debugpy.listen` 才会阻塞。** 否则执行会继续，你的第一个断点可能在客户端附加之前就已触发。

5. **在加固过的内核上，附加到 PID 会失败。** `ptrace_scope=1`（Ubuntu 默认值）仅允许同一用户对子进程执行 ptrace。变通办法：`echo 0 > /proc/sys/kernel/yama/ptrace_scope`（需要 root 权限），或从一开始就在 `debugpy` 下启动。

6. **线程。** `pdb` 只调试当前线程。对多线程代码，使用 `debugpy`（感知线程的 DAP），或为每个线程设置 `threading.settrace()`。

7. **asyncio。** `pdb` 可在协程中工作，但在 pdb 内使用 `await` 需要 Python 3.13+；在更早版本中需从 `interact` 模式执行 `await`。对 3.11/3.12，可用 `asyncio.run_coroutine_threadsafe` 的技巧，或通过 `asyncio.ensure_future` 以 `!stmt` 方式执行 await。

8. **`scripts/run_tests.sh` 会剥离凭据并设置 `HOME=<tmpdir>`。** 若你的缺陷依赖用户配置或真实 API 密钥，在包装运行器下不会复现。先用裸 `pytest` 调试复现，再在包装运行器下重新确认。

9. **fork / 多进程。** pdb 不会跟随 fork。每个子进程都需要各自的 `breakpoint()` 或 `set_trace()`。对 Hermes 子智能体，一次只调试一个进程。

## 验证清单

- [ ] 在独立构建的调试环境中确认：`.venv/bin/python -c "import debugpy; print(debugpy.__version__); print(debugpy.__file__)"`
- [ ] 远程调试时，确认端口确实在监听：`ss -tlnp | grep 5678`
- [ ] 第一个断点确实命中（若未命中，你很可能设了 `PYTHONBREAKPOINT=0`、处于并行/捕获输出的运行器下，或执行在附加之前已结束）
- [ ] `where` / `w` 显示预期的调用栈
- [ ] 调试后清理：已提交代码中没有散落的 `breakpoint()` / `set_trace()`
  （使用带 `pattern="breakpoint\(\)|set_trace\(|debugpy\.listen"`、`file_glob="*.py"` 的 `search_files`）

## 一次性方案

**“这个 dict 为什么少了一个键？”**
```python
# add above the KeyError site
breakpoint()
# then in pdb:
(Pdb) pp d
(Pdb) pp list(d.keys())
(Pdb) w                # how did we get here
```

**“这个测试单独跑通过，在整套里却失败。”**
```bash
scripts/run_tests.sh tests/the_test.py   # confirm it fails under the isolated runner first
# For interactive debugging, or if it only fails WITH other tests, use the
# independent development/test interpreter prepared in Recipe 5:
.venv/bin/python -m pytest tests/ -x --pdb
# Now it pdb-traps at the exact failing test after state accumulated.
```

**“我的异步处理程序死锁了。”**
```python
# Add at handler entry
import remote_pdb; remote_pdb.set_trace(host="127.0.0.1", port=4444)
```
触发该处理程序。执行 `nc 127.0.0.1 4444`，然后用 `w` 查看挂起的栈帧，用 `!import asyncio; asyncio.all_tasks()` 查看还有哪些任务处于待处理状态。

**“对 Ink 子进程 / 子进程中的崩溃做事后剖析。”**
```bash
PYTHONFAULTHANDLER=1 python -m pdb -c continue path/to/entrypoint.py
# On crash, pdb lands at the frame of the exception with full locals
```
