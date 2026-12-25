# Windows 专用怪癖（Windows-Specific Quirks）

Hermes 在 Windows 上原生运行（PowerShell、cmd、Windows Terminal、git-bash
mintty、VS Code 集成终端）。大部分功能都能直接用，但 Win32 与 POSIX 之间
有一些差异曾经坑过我们——踩到时把新的写在这里，好让下一个人（或下一个会话）
不必从头再踩一遍。

### 输入 / 按键绑定

**Alt+Enter 不会插入换行** —— Windows Terminal（以及 mintty）会在
prompt_toolkit 看到之前先把它抢去做全屏切换。改用 **Ctrl+Enter**
（CLI 在 Windows 上把它绑定为换行；原生 Ctrl+J 同理，无副作用）。
想看你的终端如何上报某次按键，在仓库根目录运行
`python scripts/keystroke_diagnostic.py`。

### 配置 / 文件

**首次运行报 HTTP 400 "No models provided"** —— `config.yaml` 被存成了带
UTF-8 BOM 的形式（记事本就会这样）。重新存为不带 BOM 的 UTF-8；
`hermes config edit` 会正确写入。

### `execute_code` / 沙箱

**沙箱子进程报 WinError 10106** —— 它建不了 `AF_INET` socket。根本原因
通常是 Hermes 的环境变量清理器把 `SYSTEMROOT`/`WINDIR`/`COMSPEC` 删掉了
（Python 的 `socket` 需要 `SYSTEMROOT` 才能找到 `mswsock.dll`），
而不是 Winsock LSP 坏了。`tools/code_execution_env.py` 里的
`_WINDOWS_ESSENTIAL_ENV_VARS` 白名单已经覆盖了这种情况；如果还是撞上，
在 `execute_code` 代码块里打印 `os.environ`，确认 `SYSTEMROOT` 有值。

### 在 Windows 上测试

先用 PM 准备检出。用它自带的 Python 3.14，在一个新路径上建一套
独立的测试环境：

```powershell
python -m pm.build_env --source . --out .venv --group dev --group test
```

该输出路径必须预先不存在。重建之前先停掉它的进程，并且只显式删除那个
一次性环境。不要往应用程序的 payload 里装东西，也不要改动已选定的依赖代际。

通过 Git Bash 运行标准测试脚本：

```bash
scripts/run_tests.sh tests/foo/test_bar.py -v --tb=short
```

这个脚本会自动发现 `.venv/Scripts/python.exe`，清除凭据与
`PYTHONPATH`，并对每个测试文件做隔离。要用外部测试环境时，
把 `HERMES_PYTHON` 设为那个环境的 Python 可执行文件。在脚本清掉
`PYTHONPATH` 之后，单靠 PM 的 shell 激活是拿不到 pytest 的。

### 路径 / 文件系统

**行尾。** Git 可能警告 `LF will be replaced by CRLF`。只是提示——仓库的
`.gitattributes` 会做归一化。不要让编辑器把已提交的 POSIX 换行文件
自动转成 CRLF。

**正斜杠几乎在任何地方都可用。** `C:/Users/...` 被每个 Hermes 工具和大多数
Windows API 接受。代码与日志里优先用正斜杠——免得在 bash 里为了反斜杠
做转义。
