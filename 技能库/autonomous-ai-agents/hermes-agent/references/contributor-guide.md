# 贡献者快速参考（Contributor Quick Reference）

供偶发贡献者与 PR 作者使用。完整开发者文档：https://hermesagent.com/docs/developer-guide/

### 项目结构（Project Layout）

```
hermes-agent/
├── run_agent.py          # AIAgent — core conversation loop
├── cli.py                # Interactive CLI (HermesCLI)
├── persistence/          # Session storage contracts; persistence/sqlite/ is the SQLite store
├── persistence_assembly.py # open_persistence(): opens a profile's store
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
└── apps/docs/           # Docs site (content/en/ holds the developer guide)
```

配置：`~/.hermes/config.yaml`（各项设置）、`~/.hermes/.env`（API 密钥）——当设置了 `$HERMES_HOME` 时，两者都位于该目录之下。

### 添加一个工具（Adding a Tool）

共三处修改。发现机制会导入 `tools/registry.py::_TOOL_MODULES` 中列出的模块，而一个工具只有在其名称出现在某个工具集中之后才会被*暴露*给智能体。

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

**2. 将 `"tools.your_tool"` 加入 `tools/registry.py` 中的 `_TOOL_MODULES`。**
缺少该条目时 `just check` 会失败。

**3. 将它接入 `tools/toolsets.py` 中的某个工具集**——把名称加入 `_HERMES_CORE_TOOLS`（适用于所有平台），或加入某个特定工具集。

所有处理函数都必须返回 JSON 字符串。路径请使用 `get_hermes_home()`，绝不要硬编码 `~/.hermes`。对于自定义或仅本地使用的工具，请在 `~/.hermes/plugins/` 中编写插件，而不是改动核心代码——参见开发者文档。

### 添加一个斜杠命令（Adding a Slash Command）

1. 在 `hermes_cli/commands.py` 的 `COMMAND_REGISTRY` 中加入 `CommandDef`
2. 在 `cli.py` 中向 `process_command()` 加入处理函数
3. （可选）在 `gateway/run.py` 中加入网关处理函数

所有消费方（帮助文本、自动补全、Telegram 菜单、Slack 映射）都会自动从中央注册表派生。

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

使用 `scripts/run_tests.sh` 以获得与 CI 一致的行为。它会清空凭据、设置 `TZ=UTC`，并在所有平台上通过 `scripts/run_tests_parallel.py` 在单独的子进程中运行每个测试文件。它不使用 xdist。

```bash
scripts/run_tests.sh                          # full suite
scripts/run_tests.sh tests/tools/             # one directory
scripts/run_tests.sh tests/tools/test_x.py    # one file
scripts/run_tests.sh -v --tb=long             # pass-through pytest flags
```

- 测试会自动把 `HERMES_HOME` 重定向到临时目录——绝不触碰真实的 `~/.hermes/`。
- 在构建测试环境之前，请通过 PM 开发者工作流准备 Python。
- 运行 `python -m pm.build_env --source . --out .venv --group dev --group test`。输出目录必须尚不存在。重新生成之前，请停止其进程并仅删除该可弃置环境。
- 运行器会先探测仓库的 `.venv`、`venv` 以及标准源码安装方式下的 venv，之后才回退到 `HERMES_PYTHON`。每个候选环境都必须包含 pytest。
- **Windows：** 通过 Git Bash 运行同一个包装脚本。参见 `references/windows-quirks.md`。
- 修改 `pyproject.toml` 之后，运行 `hermes pm lock`，重新载入 `./activate`，然后将 `pyproject.toml` 与 `uv.lock` 一并提交。
  不要用裸 pip 或 uv 命令改动 Hermes 环境。

针对宿主特性的测试运行在真实宿主上。每个测试使用一个 `@pytest.mark.platforms(...)` 标记，例如 `@pytest.mark.platforms("windows", arch="arm64")`。不要通过改写 `sys.platform` 或平台探测结果来伪造宿主。

### 系统提示词中的执行环境块（System prompt's execution-environment block）

事实性的宿主与后端说明（操作系统、`$HOME`、cwd、终端后端、shell）由 `agent/prompt_builder.py::build_environment_hints()` 生成。对提示词作者而言，关键的约束条件是：当终端后端为**远程**（`docker, modal, daytona, ssh, managed_modal`，外加声明了 `is_remote` 的插件后端）时，宿主信息会被抑制，并且*每个*文件工具都在后端容器内运行——提示词绝不能描述智能体无法触及的宿主。

### 提交约定（Commit Conventions）

```
type: concise subject line

Optional body.
```

类型：`fix:`、`feat:`、`refactor:`、`docs:`、`chore:`

### 关键规则（Key Rules）

- **绝不破坏提示词缓存**——不要在对话中途改动上下文、工具或系统提示词
- **消息角色交替**——绝不允许连续两条助手消息或连续两条用户消息
- 所有路径都使用 `hermes_constants` 中的 `get_hermes_home()`（对配置档安全）
- 配置值写入 `config.yaml`，密钥写入 `.env`
- 新工具需要一个 `check_fn`，以便仅在满足要求时才出现
