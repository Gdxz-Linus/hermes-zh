# 贡献者快速参考（Contributor Quick Reference）

面向偶尔参与贡献的人和 PR 作者。完整开发者文档：https://hermes-agent.nousresearch.com/docs/developer-guide/

### 项目布局（Project Layout）

```
hermes-agent/
├── run_agent.py          # AIAgent — core conversation loop
├── model_tools.py        # Tool discovery and dispatch
├── toolsets.py           # Toolset definitions
├── cli.py                # Interactive CLI (HermesCLI)
├── hermes_state.py       # SQLite session store
├── agent/                # Prompt builder, context compression, memory, model routing, credential pooling, skill dispatch
├── hermes_cli/           # CLI subcommands, config, setup, commands
│   ├── commands.py       # Slash command registry (CommandDef)
│   ├── config.py         # DEFAULT_CONFIG, env var definitions
│   └── main.py           # CLI entry point and argparse
├── tools/                # One file per tool
│   └── registry.py       # Central tool registry
├── gateway/              # Messaging gateway
│   └── platforms/        # Platform adapters (telegram, discord, etc.)
├── cron/                 # Job scheduler
├── tests/                # Extensive pytest suite (run via scripts/run_tests.sh)
└── website/              # Docusaurus docs site
```

配置：`~/.hermes/config.yaml`（设置）、`~/.hermes/.env`（API 密钥）——设置
`$HERMES_HOME` 时两者都位于该目录下。

### 添加工具（Adding a Tool）

涉及两个文件。自动发现会导入任何带有顶层
`registry.register()` 调用的 `tools/*.py`，但只有当工具名出现在某个工具集中时，
它才会被*暴露*给智能体。

**1. 创建 `tools/your_tool.py`：**
```python
import json, os
from tools.registry import registry

def check_requirements() -> bool:
    return bool(os.getenv("EXAMPLE_API_KEY"))

def example_tool(param: str, task_id: str = None) -> str:
    return json.dumps({"success": True, "data": "..."})

registry.register(
    name="example_tool",
    toolset="example",
    schema={"name": "example_tool", "description": "...", "parameters": {...}},
    handler=lambda args, **kw: example_tool(
        param=args.get("param", ""), task_id=kw.get("task_id")),
    check_fn=check_requirements,
    requires_env=["EXAMPLE_API_KEY"],
)
```

**2. 在 `toolsets.py` 中将它接入某个工具集**——把名称加入
`_HERMES_CORE_TOOLS`（所有平台）或某个特定工具集。

所有处理函数都必须返回 JSON 字符串。路径应使用 `get_hermes_home()`，
绝不要硬编码 `~/.hermes`。对于自定义/仅本地使用的工具，请在
`~/.hermes/plugins/` 中编写插件，而不是修改核心——参见开发者文档。

### 添加斜杠命令（Adding a Slash Command）

1. 在 `hermes_cli/commands.py` 的 `COMMAND_REGISTRY` 中添加 `CommandDef`
2. 在 `cli.py` → `process_command()` 中添加处理函数
3.（可选）在 `gateway/run.py` 中添加网关处理函数

所有使用方（帮助文本、自动补全、Telegram 菜单、Slack 映射）都会自动从中央注册表派生。

### 智能体循环（Agent Loop，高层概览）

```
run_conversation():
  1. Build system prompt
  2. Loop while iterations < max:
     a. Call LLM (OpenAI-format messages + tool schemas)
     b. If tool_calls → dispatch each via handle_function_call() → append results → continue
     c. If text response → return
  3. Context compression triggers automatically near token limit
```

### 测试（Testing）

使用标准运行器——它强制与 CI 保持一致（封闭的 `env -i`、清除凭据、TZ=UTC、
通过 `scripts/run_tests_parallel.py` 实现按文件子进程隔离——不使用 xdist，
工作进程数自动伸缩）：

```bash
scripts/run_tests.sh                          # full suite
scripts/run_tests.sh tests/tools/             # one directory
scripts/run_tests.sh tests/tools/test_x.py    # one file
scripts/run_tests.sh -v --tb=long             # pass-through pytest flags
```

- 测试会自动把 `HERMES_HOME` 重定向到临时目录——绝不接触真实的 `~/.hermes/`。
- 脚本会依次探测 `.venv`、`venv`，然后探测共享 worktree 的 venv。
- **Windows：** 包装脚本仅支持 POSIX；直接运行 pytest 的变通方法见
  `references/windows-quirks.md`。

**跨平台测试防护：** 使用仅限 POSIX 系统调用的测试需要跳过标记。代码库中已有的常见写法：
- 创建符号链接 → `@pytest.mark.skipif(sys.platform == "win32", reason="Symlinks require elevated privileges on Windows")`（见 `tests/cron/test_cron_script.py`）
- POSIX 文件模式（0o600 等）→ `@pytest.mark.skipif(sys.platform.startswith("win"), reason="POSIX mode bits not enforced on Windows")`（见 `tests/hermes_cli/test_auth_toctou_file_modes.py`）
- `signal.SIGALRM` → 仅限 Unix（单测试超时已不再直接使用它；参见 `tests/conftest.py::pytest_configure` 中的 win32 超时方法兼容层）
- 实时 Winsock / Windows 专用回归测试 → `@pytest.mark.skipif(sys.platform != "win32", reason="Windows-specific regression")`

**仅 monkeypatch `sys.platform` 还不够**，如果被测代码还调用
`platform.system()` / `platform.release()` / `platform.mac_ver()`。这些函数会独立
重新读取真实操作系统，因此在 Windows 运行器上设置 `sys.platform = "linux"` 的测试
仍会看到 `platform.system() == "Windows"`，并走 Windows 分支。应同时 patch 这三者：

```python
monkeypatch.setattr(sys, "platform", "linux")
monkeypatch.setattr(platform, "system", lambda: "Linux")
monkeypatch.setattr(platform, "release", lambda: "6.8.0-generic")
```

完整示例见 `tests/agent/test_prompt_builder.py::TestEnvironmentHints`。

### 系统提示词中的执行环境块（System prompt's execution-environment block）

关于主机/后端的真实信息（操作系统、`$HOME`、cwd、终端后端、shell）由
`agent/prompt_builder.py::build_environment_hints()` 输出。提示词作者必须遵守的关键
不变量：使用**远程**终端后端（`docker, singularity, modal, daytona, ssh, managed_modal`）时，
主机信息会被抑制，*所有*文件工具都在后端容器内运行——提示词绝不能描述
智能体无法触及的主机。

### 提交约定（Commit Conventions）

```
type: concise subject line

Optional body.
```

类型：`fix:`、`feat:`、`refactor:`、`docs:`、`chore:`

### 关键规则（Key Rules）

- **绝不要破坏提示词缓存**——不要在对话中途更改上下文、工具或系统提示词
- **消息角色交替**——绝不要连续出现两条助手消息或两条用户消息
- 所有路径都使用 `hermes_constants` 中的 `get_hermes_home()`（对配置档安全）
- 配置值放入 `config.yaml`，秘密放入 `.env`
- 新工具需要 `check_fn`，以便只在满足要求时出现
