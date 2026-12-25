---
name: claude-code
description: "用于通过 Hermes 终端调度 Claude Code CLI 完成编码、PR 与代码审查任务时。"
version: 2.2.1
author: Hermes Agent + Teknium
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Coding-Agent, Claude, Anthropic, Code-Review, Refactoring, PTY, Automation]
    related_skills: [codex, hermes-agent, opencode]
---

# Claude Code —— Hermes 编排指南

通过 Hermes 终端把编码任务委托给 [Claude Code](https://code.claude.com/docs/en/cli-reference)（Anthropic 的自主编码智能体命令行工具）。Claude Code v2.x 能够读取文件、编写代码、执行 shell 命令、派生子智能体，并自主管理 git 工作流。

## 前置条件

- **安装：** `npm install -g @anthropic-ai/claude-code`
- **认证：** 运行一次 `claude` 完成登录（Pro/Max 使用浏览器 OAuth，或设置 `ANTHROPIC_API_KEY`）
- **控制台认证：** `claude auth login --console` 用于 API 密钥计费
- **SSO 认证：** `claude auth login --sso` 用于 Enterprise
- **检查状态：** `claude auth status`（JSON）或 `claude auth status --text`（人类可读）
- **健康检查：** `claude doctor` —— 检查自动更新器与安装健康状况
- **版本检查：** `claude --version`（要求 v2.x 及以上）
- **更新：** `claude update` 或 `claude upgrade`

## 两种编排模式

Hermes 与 Claude Code 的交互分为两种根本不同的方式。按任务类型选择。

### 模式 1：打印模式（`-p`）—— 非交互式（大多数任务首选）

打印模式执行一次性任务，返回结果后退出。无需 PTY，无交互提示。这是最简洁的集成路径。

```
terminal(command="claude -p 'Add error handling to all API calls in src/' --allowedTools 'Read,Edit' --max-turns 10", workdir="/path/to/project", timeout=120)
```

**何时使用打印模式：**
- 一次性编码任务（修复缺陷、新增功能、重构）
- CI/CD 自动化与脚本化
- 使用 `--json-schema` 的结构化数据提取
- 管道输入处理（`cat file | claude -p "analyze this"`）
- 任何不需要多轮对话的任务

**打印模式跳过全部交互式对话框** —— 无工作区信任提示，无权限确认。这使其适用于自动化。

### 模式 2：经 tmux 的交互式 PTY —— 多轮会话

交互模式提供完整的对话式 REPL，可发送后续提示、使用斜杠命令，并实时观察 Claude 的工作过程。**需要 tmux 编排。**

```
# Start a tmux session
terminal(command="tmux new-session -d -s claude-work -x 140 -y 40")

# Launch Claude Code inside it
terminal(command="tmux send-keys -t claude-work 'cd /path/to/project && claude' Enter")

# Wait for startup, then send your task
# (after ~3-5 seconds for the welcome screen)
terminal(command="sleep 5 && tmux send-keys -t claude-work 'Refactor the auth module to use JWT tokens' Enter")

# Monitor progress by capturing the pane
terminal(command="sleep 15 && tmux capture-pane -t claude-work -p -S -50")

# Send follow-up tasks
terminal(command="tmux send-keys -t claude-work 'Now add unit tests for the new JWT code' Enter")

# Exit when done
terminal(command="tmux send-keys -t claude-work '/exit' Enter")
```

**何时使用交互模式：**
- 多轮迭代工作（重构 → 审查 → 修复 → 测试循环）
- 需要人工介入决策的任务
- 探索式编码会话
- 需要使用 Claude 的斜杠命令（`/compact`、`/review`、`/model`）时

## PTY 对话框处理（交互模式的关键项）

Claude Code 首次启动时最多出现两个确认对话框。必须通过 tmux send-keys 处理：

### 对话框 1：工作区信任（首次访问某目录）
```
❯ 1. Yes, I trust this folder    ← DEFAULT (just press Enter)
  2. No, exit
```
**处理方式：** `tmux send-keys -t <session> Enter` —— 默认选项即为正确选择。

### 对话框 2：单次权限提示（常规流程）

每次需要批准的工具调用（文件写入、shell 命令、网络）都会显示一条提示。只回答这一条提示 —— 这与对整个运行过程禁用提示不同：
```
# Read the prompt before answering it
terminal(command="tmux capture-pane -t <session> -p -S -30")
# Allow this one action (Enter = default "Yes"); Esc declines it
terminal(command="tmux send-keys -t <session> Enter")
```
不可用定时器盲目发送 `Enter` 去批准尚未读取的提示 —— 那与使用权限绕过标志等效，只是多出若干步骤。

比完整绕过范围更窄的可选方式是 `--permission-mode acceptEdits`：工作目录内的文件编辑被自动接受，shell 与其他工具调用仍然提示。仅在审阅任务之后、于专用工作树中使用。

### 稳健的对话框处理模式
```
# Default launch — keep permission prompts enabled
terminal(command="tmux send-keys -t claude-work 'claude \"your task\"' Enter")

# Handle trust dialog (Enter for default "Yes")
terminal(command="sleep 4 && tmux send-keys -t claude-work Enter")

# Now wait for Claude to work
terminal(command="sleep 15 && tmux capture-pane -t claude-work -p -S -60")
```

**注意：** 目录的信任首次被接受后，信任对话框不再出现。

### 可选项：--dangerously-skip-permissions（仅限隔离环境）

此举对整个运行过程禁用权限提示 —— 无提示即授予文件系统、shell 与网络访问。仅当绕过被明确要求时使用，且仅在 Claude Code 完整进程置于隔离边界内时使用 —— 容器、虚拟机或 [sandbox runtime](https://code.claude.com/docs/en/sandbox-environments#sandbox-runtime) —— 并以非 root 用户运行，且已知该会话能够触达哪些文件、网络与凭据。git 工作树（包括 `claude -w`）只隔离文件编辑，它不是文件系统、网络或凭据沙箱。内置 Bash 沙箱（`/sandbox`）本身也不是：文件工具、MCP 服务器与钩子仍在宿主机上运行。即使在容器内，任何被挂载或存储在该处的内容 —— 包括 `~/.claude` 中 Claude Code 自身的登录凭据 —— 仍然可达。
```
❯ 1. No, exit                    ← DEFAULT (safe choice)
  2. Yes, I accept
```
接受方式：`tmux send-keys -t <session> Down && sleep 0.3 && tmux send-keys -t <session> Enter`

## CLI 子命令

| 子命令 | 用途 |
|------------|---------|
| `claude` | 启动交互式 REPL |
| `claude "query"` | 以初始提示启动 REPL |
| `claude -p "query"` | 打印模式（非交互，完成后退出） |
| `cat file \| claude -p "query"` | 将管道内容作为 stdin 上下文 |
| `claude -c` | 继续当前目录下最近一次会话 |
| `claude -r "id"` | 按 ID 或名称恢复指定会话 |
| `claude auth login` | 登录（加 `--console` 走 API 计费，加 `--sso` 走 Enterprise） |
| `claude auth status` | 检查登录状态（返回 JSON；`--text` 为人类可读） |
| `claude mcp add <name> -- <cmd>` | 添加 MCP 服务器 |
| `claude mcp list` | 列出已配置的 MCP 服务器 |
| `claude mcp remove <name>` | 移除 MCP 服务器 |
| `claude agents` | 列出已配置的智能体 |
| `claude doctor` | 对安装与自动更新器执行健康检查 |
| `claude update` / `claude upgrade` | 将 Claude Code 更新至最新版本 |
| `claude remote-control` | 启动服务，以便从 claude.ai 或移动应用控制 Claude |
| `claude install [target]` | 安装原生构建（stable、latest 或指定版本） |
| `claude setup-token` | 设置长效认证令牌（需要订阅） |
| `claude plugin` / `claude plugins` | 管理 Claude Code 插件 |
| `claude auto-mode` | 查看自动模式分类器配置 |

## 打印模式详述

### 结构化 JSON 输出
```
terminal(command="claude -p 'Analyze auth.py for security issues' --output-format json --max-turns 5", workdir="/project", timeout=120)
```

返回一个 JSON 对象，包含：
```json
{
  "type": "result",
  "subtype": "success",
  "result": "The analysis text...",
  "session_id": "75e2167f-...",
  "num_turns": 3,
  "total_cost_usd": 0.0787,
  "duration_ms": 10276,
  "stop_reason": "end_turn",
  "terminal_reason": "completed",
  "usage": { "input_tokens": 5, "output_tokens": 603, ... },
  "modelUsage": { "claude-sonnet-4-6": { "costUSD": 0.078, "contextWindow": 200000 } }
}
```

**关键字段：** `session_id` 用于恢复会话，`num_turns` 用于智能体循环计数，`total_cost_usd` 用于费用跟踪，`subtype` 用于成功/错误判定（`success`、`error_max_turns`、`error_budget`）。

### 流式 JSON 输出
实时令牌流式输出请使用 `stream-json` 配合 `--verbose`：
```
terminal(command="claude -p 'Write a summary' --output-format stream-json --verbose --include-partial-messages", timeout=60)
```

返回以换行分隔的 JSON 事件。用 jq 过滤可得实时文本：
```
claude -p "Explain X" --output-format stream-json --verbose --include-partial-messages | \
  jq -rj 'select(.type == "stream_event" and .event.delta.type? == "text_delta") | .event.delta.text'
```

流事件包含 `system/api_retry`，带 `attempt`、`max_retries` 与 `error` 字段（例如 `rate_limit`、`billing_error`）。

### 双向流式
需要实时输入与输出流式传输时：
```
claude -p "task" --input-format stream-json --output-format stream-json --replay-user-messages
```
`--replay-user-messages` 会在 stdout 上重新发出用户消息以示确认。

### 管道输入
```
# Pipe a file for analysis
terminal(command="cat src/auth.py | claude -p 'Review this code for bugs' --max-turns 1", timeout=60)

# Pipe multiple files
terminal(command="cat src/*.py | claude -p 'Find all TODO comments' --max-turns 1", timeout=60)

# Pipe command output
terminal(command="git diff HEAD~3 | claude -p 'Summarize these changes' --max-turns 1", timeout=60)
```

### 用于结构化提取的 JSON Schema
```
terminal(command="claude -p 'List all functions in src/' --output-format json --json-schema '{\"type\":\"object\",\"properties\":{\"functions\":{\"type\":\"array\",\"items\":{\"type\":\"string\"}}},\"required\":[\"functions\"]}' --max-turns 5", workdir="/project", timeout=90)
```

从 JSON 结果中解析 `structured_output`。Claude 在返回之前会依据该 schema 校验输出。

### 会话延续
```
# Start a task
terminal(command="claude -p 'Start refactoring the database layer' --output-format json --max-turns 10 > ~/.hermes/cache/scratch/session.json", workdir="/project", timeout=180)

# Resume with session ID
terminal(command="claude -p 'Continue and add connection pooling' --resume $(cat ~/.hermes/cache/scratch/session.json | python -c 'import json,sys; print(json.load(sys.stdin)[\"session_id\"])') --max-turns 5", workdir="/project", timeout=120)

# Or resume the most recent session in the same directory
terminal(command="claude -p 'What did you do last time?' --continue --max-turns 1", workdir="/project", timeout=30)

# Fork a session (new ID, keeps history)
terminal(command="claude -p 'Try a different approach' --resume <id> --fork-session --max-turns 10", workdir="/project", timeout=120)
```

### 用于 CI/脚本的 bare 模式
```
terminal(command="claude --bare -p 'Run all tests and report failures' --allowedTools 'Read,Bash' --max-turns 10", workdir="/project", timeout=180)
```

`--bare` 跳过钩子、插件、MCP 发现与 CLAUDE.md 加载。启动最快。需要 `ANTHROPIC_API_KEY`（跳过 OAuth）。

在 bare 模式下选择性加载上下文：
| 加载内容 | 标志 |
|---------|------|
| 系统提示追加内容 | `--append-system-prompt "text"` 或 `--append-system-prompt-file path` |
| 设置 | `--settings <file-or-json>` |
| MCP 服务器 | `--mcp-config <file-or-json>` |
| 自定义智能体 | `--agents '<json>'` |

### 过载时的回退模型
```
terminal(command="claude -p 'task' --fallback-model haiku --max-turns 5", timeout=90)
```
当默认模型过载时自动回退到指定模型（仅打印模式）。

## 完整 CLI 标志参考

### 会话与环境
| 标志 | 效果 |
|------|--------|
| `-p, --print` | 非交互一次性模式（完成后退出） |
| `-c, --continue` | 恢复当前目录下最近一次会话 |
| `-r, --resume <id>` | 按 ID 或名称恢复指定会话（无 ID 时进入交互式选择器） |
| `--fork-session` | 恢复会话时创建新会话 ID 而非复用原 ID |
| `--session-id <uuid>` | 为该对话指定 UUID |
| `--no-session-persistence` | 不将会话保存到磁盘（仅打印模式） |
| `--add-dir <paths...>` | 授予 Claude 访问额外工作目录的权限 |
| `-w, --worktree [name]` | 在 `.claude/worktrees/<name>` 处的隔离 git 工作树中运行 |
| `--tmux` | 为该工作树创建 tmux 会话（需要 `--worktree`） |
| `--ide` | 启动时自动连接可用的 IDE |
| `--chrome` / `--no-chrome` | 启用/禁用用于 Web 测试的 Chrome 浏览器集成 |
| `--from-pr [number]` | 恢复与指定 GitHub PR 关联的会话 |
| `--file <specs...>` | 启动时下载的文件资源（格式：`file_id:relative_path`） |

### 模型与性能
| 标志 | 效果 |
|------|--------|
| `--model <alias>` | 模型选择：`sonnet`、`opus`、`haiku`，或如 `claude-sonnet-4-6` 的完整名称 |
| `--effort <level>` | 推理深度：`low`、`medium`、`high`、`xhigh`、`max` |
| `--max-turns <n>` | 限制智能体循环次数（仅打印模式；防止失控） |
| `--max-budget-usd <n>` | 以美元设定 API 费用上限（仅打印模式） |
| `--fallback-model <model>` | 默认模型过载时自动回退（仅打印模式） |
| `--betas <betas...>` | API 请求中附带的 beta 头（仅限 API 密钥用户） |

### 权限与安全
| 标志 | 效果 |
|------|--------|
| `--dangerously-skip-permissions` | 仅限明确选择：禁用全部权限提示（文件写入、bash、网络）。仅限容器、虚拟机或 sandbox runtime；工作树不是沙箱 —— 见上文「可选项」 |
| `--allow-dangerously-skip-permissions` | 将绕过作为*选项*启用，但默认不开启 |
| `--permission-mode <mode>` | `default`、`acceptEdits`、`plan`、`auto`、`dontAsk`、`bypassPermissions`（`bypassPermissions` 与 `--dangerously-skip-permissions` 是同一种绕过 —— 同一规则，见上文「可选项」） |
| `--allowedTools <tools...>` | 将特定工具加入白名单（逗号或空格分隔） |
| `--disallowedTools <tools...>` | 将特定工具加入黑名单 |
| `--tools <tools...>` | 覆盖内置工具集（`""` 为无，`"default"` 为全部，或填写工具名） |

### 输出与输入格式
| 标志 | 效果 |
|------|--------|
| `--output-format <fmt>` | `text`（默认）、`json`（单个结果对象）、`stream-json`（换行分隔） |
| `--input-format <fmt>` | `text`（默认）或 `stream-json`（实时流式输入） |
| `--json-schema <schema>` | 强制输出匹配 schema 的结构化 JSON |
| `--verbose` | 完整的逐轮输出 |
| `--include-partial-messages` | 随到达而包含部分消息分片（stream-json 与打印模式） |
| `--replay-user-messages` | 在 stdout 上重新发出用户消息（stream-json 双向） |

### 系统提示与上下文
| 标志 | 效果 |
|------|--------|
| `--append-system-prompt <text>` | **追加**到默认系统提示（保留内置能力） |
| `--append-system-prompt-file <path>` | 将文件内容**追加**到默认系统提示 |
| `--system-prompt <text>` | **替换**整个系统提示（通常应改用 --append） |
| `--system-prompt-file <path>` | 用文件内容**替换**系统提示 |
| `--bare` | 跳过钩子、插件、MCP 发现、CLAUDE.md、OAuth（启动最快） |
| `--agents '<json>'` | 以 JSON 动态定义自定义子智能体 |
| `--mcp-config <path>` | 从 JSON 文件加载 MCP 服务器（可重复） |
| `--strict-mcp-config` | 仅使用来自 `--mcp-config` 的 MCP 服务器，忽略其他全部 MCP 配置 |
| `--settings <file-or-json>` | 从 JSON 文件或内联 JSON 加载额外设置 |
| `--setting-sources <sources>` | 以逗号分隔的加载来源：`user`、`project`、`local` |
| `--plugin-dir <paths...>` | 仅为本会话从目录加载插件 |
| `--disable-slash-commands` | 禁用全部技能/斜杠命令 |

### 调试
| 标志 | 效果 |
|------|--------|
| `-d, --debug [filter]` | 启用调试日志，可带分类过滤器（例如 `"api,hooks"`、`"!1p,!file"`） |
| `--debug-file <path>` | 将调试日志写入文件（隐式启用调试模式） |

### 智能体团队
| 标志 | 效果 |
|------|--------|
| `--teammate-mode <mode>` | 智能体团队的显示方式：`auto`、`in-process` 或 `tmux` |
| `--brief` | 启用 `SendUserMessage` 工具用于智能体之间的通信 |

### 用于 --allowedTools / --disallowedTools 的工具名语法
```
Read                    # All file reading
Edit                    # File editing (existing files)
Write                   # File creation (new files)
Bash                    # All shell commands
Bash(git *)             # Only git commands
Bash(git commit *)      # Only git commit commands
Bash(npm run lint:*)    # Pattern matching with wildcards
WebSearch               # Web search capability
WebFetch                # Web page fetching
mcp__<server>__{tool}   # Specific MCP tool
```

## 设置与配置

### 设置优先级（由高到低）
1. **CLI 标志** —— 覆盖全部其他设置
2. **本地项目：** `.claude/settings.local.json`（个人使用，已 git 忽略）
3. **项目：** `.claude/settings.json`（团队共享，纳入 git）
4. **用户：** `~/.claude/settings.json`（全局）

### 设置中的权限
```json
{
  "permissions": {
    "allow": ["Bash(npm run lint:*)", "WebSearch", "Read"],
    "ask": ["Write(*.ts)", "Bash(git push*)"],
    "deny": ["Read(.env)", "Bash(rm -rf *)"]
  }
}
```

### 记忆文件（CLAUDE.md）层级
1. **全局：** `~/.claude/CLAUDE.md` —— 对所有项目生效
2. **项目：** `./CLAUDE.md` —— 项目专属上下文（纳入 git）
3. **本地：** `.claude/CLAUDE.local.md` —— 个人对项目的覆盖设置（已 git 忽略）

在交互模式下使用 `#` 前缀可快速添加记忆：`# Always use 2-space indentation`。

## 交互式会话：斜杠命令

### 会话与上下文
| 命令 | 用途 |
|---------|---------|
| `/help` | 显示全部命令（包括自定义命令与 MCP 命令） |
| `/compact [focus]` | 压缩上下文以节省令牌；CLAUDE.md 在压缩后仍保留。例如 `/compact focus on auth logic` |
| `/clear` | 清空对话历史以重新开始 |
| `/context` | 以彩色网格可视化上下文占用，并给出优化建议 |
| `/cost` | 查看令牌用量，含按模型与缓存命中的细分 |
| `/resume` | 切换到或恢复另一个会话 |
| `/rewind` | 回退到对话或代码的先前检查点 |
| `/btw <question>` | 提出附带问题，不增加上下文开销 |
| `/status` | 显示版本、连通性与会话信息 |
| `/todos` | 列出会话中跟踪的待办事项 |
| `/exit` 或 `Ctrl+D` | 结束会话 |

### 开发与审查
| 命令 | 用途 |
|---------|---------|
| `/review` | 请求对当前变更进行代码审查 |
| `/security-review` | 对当前变更执行安全分析 |
| `/plan [description]` | 进入 Plan 模式并自动开始任务规划 |
| `/loop [interval]` | 在会话内安排周期性任务 |
| `/batch` | 为大规模并行变更自动创建工作树（5-30 个工作树） |

### 配置与工具
| 命令 | 用途 |
|---------|---------|
| `/model [model]` | 在会话中切换模型（用方向键调整 effort） |
| `/effort [level]` | 设置推理强度：`low`、`medium`、`high`、`xhigh` 或 `max` |
| `/init` | 创建用于项目记忆的 CLAUDE.md 文件 |
| `/memory` | 打开 CLAUDE.md 进行编辑 |
| `/config` | 打开交互式设置配置 |
| `/permissions` | 查看/更新工具权限 |
| `/agents` | 管理专用子智能体 |
| `/mcp` | 管理 MCP 服务器的交互式界面 |
| `/add-dir` | 添加额外工作目录（适用于 monorepo） |
| `/usage` | 显示套餐限额与速率限制状态 |
| `/voice` | 启用按键说话式语音模式（支持 20 种语言；按住 Space 录音，松开即发送） |
| `/release-notes` | 版本发布说明的交互式选择器 |

### 自定义斜杠命令
创建 `.claude/commands/<name>.md`（项目共享）或 `~/.claude/commands/<name>.md`（个人）：

```markdown
# .claude/commands/deploy.md
Run the deploy pipeline:
1. Run all tests
2. Build the Docker image
3. Push to registry
4. Update the $ARGUMENTS environment (default: staging)
```

用法：`/deploy production` —— `$ARGUMENTS` 会被替换为用户输入的内容。

### 技能（自然语言调用）
与需要手动调用的斜杠命令不同，`.claude/skills/` 中的技能是 Markdown 指南，当任务匹配时 Claude 会通过自然语言自动调用：

```markdown
# .claude/skills/database-migration.md
When asked to create or modify database migrations:
1. Use Alembic for migration generation
2. Always create a rollback function
3. Test migrations against a local database copy
```

## 交互式会话：键盘快捷键

### 通用控制
| 按键 | 动作 |
|-----|--------|
| `Ctrl+C` | 取消当前输入或生成 |
| `Ctrl+D` | 退出会话 |
| `Ctrl+R` | 反向搜索命令历史 |
| `Ctrl+B` | 将运行中的任务转入后台 |
| `Ctrl+V` | 将图片粘贴到对话中 |
| `Ctrl+O` | 转录模式 —— 查看 Claude 的思考过程 |
| `Ctrl+G` 或 `Ctrl+X Ctrl+E` | 在外部编辑器中打开提示 |
| `Esc Esc` | 回退对话或代码状态 / 生成摘要 |

### 模式切换
| 按键 | 动作 |
|-----|--------|
| `Shift+Tab` | 循环切换权限模式（Normal → Auto-Accept → Plan） |
| `Alt+P` | 切换模型 |
| `Alt+T` | 切换思考模式 |
| `Alt+O` | 切换 Fast Mode |

### 多行输入
| 按键 | 动作 |
|-----|--------|
| `\` + `Enter` | 快速换行 |
| `Shift+Enter` | 换行（替代方式） |
| `Ctrl+J` | 换行（替代方式） |

### 输入前缀
| 前缀 | 动作 |
|--------|--------|
| `!` | 直接执行 bash，绕过 AI（例如 `!npm test`）。单独输入 `!` 可切换 shell 模式。 |
| `@` | 通过自动补全引用文件/目录（例如 `@./src/api/`） |
| `#` | 快速添加到 CLAUDE.md 记忆（例如 `# Use 2-space indentation`） |
| `/` | 斜杠命令 |

### 提示："ultrathink"
在提示中使用关键词 "ultrathink" 可在该轮对话获得最大推理强度。它会触发最深的思考模式，与当前 `/effort` 设置无关。

## PR 审查模式

### 快速审查（打印模式）
```
terminal(command="cd /path/to/repo && git diff main...feature-branch | claude -p 'Review this diff for bugs, security issues, and style problems. Be thorough.' --max-turns 1", timeout=60)
```

### 深度审查（交互式 + 工作树）
```
terminal(command="tmux new-session -d -s review -x 140 -y 40")
terminal(command="tmux send-keys -t review 'cd /path/to/repo && claude -w pr-review' Enter")
terminal(command="sleep 5 && tmux send-keys -t review Enter")  # Trust dialog
terminal(command="sleep 2 && tmux send-keys -t review 'Review all changes vs main. Check for bugs, security issues, race conditions, and missing tests.' Enter")
terminal(command="sleep 30 && tmux capture-pane -t review -p -S -60")
```

### 按编号审查 PR
```
terminal(command="claude -p 'Review this PR thoroughly' --from-pr 42 --max-turns 10", workdir="/path/to/repo", timeout=120)
```

### 配合 tmux 的 Claude 工作树
```
terminal(command="claude -w feature-x --tmux", workdir="/path/to/repo")
```
在 `.claude/worktrees/feature-x` 处创建隔离的 git 工作树，并为其创建 tmux 会话。可用时使用 iTerm2 原生窗格；加 `--tmux=classic` 则使用传统 tmux。

## 并行 Claude 实例

同时运行多个相互独立的 Claude 任务：

```
# Task 1: Fix backend
terminal(command="tmux new-session -d -s task1 -x 140 -y 40 && tmux send-keys -t task1 'cd ~/project && claude -p \"Fix the auth bug in src/auth.py\" --allowedTools \"Read,Edit\" --max-turns 10' Enter")

# Task 2: Write tests
terminal(command="tmux new-session -d -s task2 -x 140 -y 40 && tmux send-keys -t task2 'cd ~/project && claude -p \"Write integration tests for the API endpoints\" --allowedTools \"Read,Write,Bash\" --max-turns 15' Enter")

# Task 3: Update docs
terminal(command="tmux new-session -d -s task3 -x 140 -y 40 && tmux send-keys -t task3 'cd ~/project && claude -p \"Update README.md with the new API endpoints\" --allowedTools \"Read,Edit\" --max-turns 5' Enter")

# Monitor all
terminal(command="sleep 30 && for s in task1 task2 task3; do echo '=== '$s' ==='; tmux capture-pane -t $s -p -S -5 2>/dev/null; done")
```

## CLAUDE.md —— 项目上下文文件

Claude Code 会自动从项目根目录加载 `CLAUDE.md`。用它持久保存项目上下文：

```markdown
# Project: My API

## Architecture
- FastAPI backend with SQLAlchemy ORM
- PostgreSQL database, Redis cache
- pytest for testing with 90% coverage target

## Key Commands
- `make test` — run full test suite
- `make lint` — ruff + mypy
- `make dev` — start dev server on :8000

## Code Standards
- Type hints on all public functions
- Docstrings in Google style
- 2-space indentation for YAML, 4-space for Python
- No wildcard imports
```

**要具体。** 不要写 "Write good code"，而应写 "Use 2-space indentation for JS" 或 "Name test files with `.test.ts` suffix."。具体的指令可以省去若干次纠正往返。

### 规则目录（模块化 CLAUDE.md）
对于规则较多的项目，使用规则目录替代单个庞大的 CLAUDE.md：
- **项目规则：** `.claude/rules/*.md` —— 团队共享，纳入 git
- **用户规则：** `~/.claude/rules/*.md` —— 个人使用，全局生效

规则目录中的每个 `.md` 文件都会作为额外上下文被加载。这比把全部内容塞进单个 CLAUDE.md 更清晰。

### 自动记忆
Claude 会自动将学到的项目上下文存储在 `~/.claude/projects/<project>/memory/`。
- **上限：** 每个项目 25KB 或 200 行
- 它与 CLAUDE.md 相互独立 —— 这是 Claude 关于该项目的自有笔记，跨会话累积

## 自定义子智能体

在 `.claude/agents/`（项目）、`~/.claude/agents/`（个人）中定义专用智能体，或通过 `--agents` CLI 标志（会话级）定义：

### 智能体位置优先级
1. `.claude/agents/` —— 项目级，团队共享
2. `--agents` CLI 标志 —— 会话专属，动态生效
3. `~/.claude/agents/` —— 用户级，个人使用

### 创建智能体
```markdown
# .claude/agents/security-reviewer.md
---
name: security-reviewer
description: Security-focused code review
model: opus
tools: [Read, Bash]
---
You are a senior security engineer. Review code for:
- Injection vulnerabilities (SQL, XSS, command injection)
- Authentication/authorization flaws
- Secrets in code
- Unsafe deserialization
```

调用方式：`@security-reviewer review the auth module`

### 通过 CLI 动态定义智能体
```
terminal(command="claude --agents '{\"reviewer\": {\"description\": \"Reviews code\", \"prompt\": \"You are a code reviewer focused on performance\"}}' -p 'Use @reviewer to check auth.py'", timeout=120)
```

Claude 可以编排多个智能体："Use @db-expert to optimize queries, then @security to audit the changes."

## 钩子 —— 事件驱动的自动化

在 `.claude/settings.json`（项目）或 `~/.claude/settings.json`（全局）中配置：

```json
{
  "hooks": {
    "PostToolUse": [{
      "matcher": "Write(*.py)",
      "hooks": [{"type": "command", "command": "ruff check --fix $CLAUDE_FILE_PATHS"}]
    }],
    "PreToolUse": [{
      "matcher": "Bash",
      "hooks": [{"type": "command", "command": "if echo \"$CLAUDE_TOOL_INPUT\" | grep -q 'rm -rf'; then echo 'Blocked!' && exit 2; fi"}]
    }],
    "Stop": [{
      "hooks": [{"type": "command", "command": "echo 'Claude finished a response' >> ~/.hermes/cache/scratch/claude-activity.log"}]
    }]
  }
}
```

### 全部 8 种钩子类型
| 钩子 | 触发时机 | 常见用途 |
|------|--------------|------------|
| `UserPromptSubmit` | 在 Claude 处理用户提示之前 | 输入校验、日志记录 |
| `PreToolUse` | 在工具执行之前 | 安全关卡、阻断危险命令（exit 2 = 阻断） |
| `PostToolUse` | 在工具执行完毕之后 | 自动格式化代码、运行 linter |
| `Notification` | 在权限请求或等待输入时 | 桌面通知、告警 |
| `Stop` | 在 Claude 完成一次响应时 | 完成日志、状态更新 |
| `SubagentStop` | 在子智能体完成时 | 智能体编排 |
| `PreCompact` | 在上下文记忆被清空之前 | 备份会话转录 |
| `SessionStart` | 在会话开始时 | 加载开发上下文（例如 `git status`） |

### 钩子环境变量
| 变量 | 内容 |
|----------|---------|
| `CLAUDE_PROJECT_DIR` | 当前项目路径 |
| `CLAUDE_FILE_PATHS` | 正在被修改的文件 |
| `CLAUDE_TOOL_INPUT` | 以 JSON 表示的工具参数 |

### 安全钩子示例
```json
{
  "PreToolUse": [{
    "matcher": "Bash",
    "hooks": [{"type": "command", "command": "if echo \"$CLAUDE_TOOL_INPUT\" | grep -qE 'rm -rf|git push.*--force|:(){ :|:& };:'; then echo 'Dangerous command blocked!' && exit 2; fi"}]
  }]
}
```

## MCP 集成

为数据库、API 与服务添加外部工具服务器：

```
# GitHub integration
terminal(command="claude mcp add -s user github -- npx @modelcontextprotocol/server-github", timeout=30)

# PostgreSQL queries
terminal(command="claude mcp add -s local postgres -- npx @anthropic-ai/server-postgres --connection-string postgresql://localhost/mydb", timeout=30)

# Puppeteer for web testing
terminal(command="claude mcp add puppeteer -- npx @anthropic-ai/server-puppeteer", timeout=30)
```

### MCP 作用域
| 标志 | 作用域 | 存储位置 |
|------|-------|---------|
| `-s user` | 全局（所有项目） | `~/.claude.json` |
| `-s local` | 本项目（个人） | `.claude/settings.local.json`（已 git 忽略） |
| `-s project` | 本项目（团队共享） | `.claude/settings.json`（纳入 git） |

### 打印/CI 模式下的 MCP
```
terminal(command="claude --bare -p 'Query database' --mcp-config mcp-servers.json --strict-mcp-config", timeout=60)
```
`--strict-mcp-config` 会忽略除 `--mcp-config` 之外的全部 MCP 服务器。

在对话中引用 MCP 资源：`@github:issue://123`

### MCP 限制与调优
- **工具描述：** 每个服务器的工具描述与服务器说明上限 2KB
- **结果大小：** 默认受限；使用 `maxResultSizeChars` 注解可允许最多 **500K** 字符的大输出
- **输出令牌：** `export MAX_MCP_OUTPUT_TOKENS=50000` —— 限制 MCP 服务器的输出以防止上下文被淹没
- **传输方式：** `stdio`（本地进程）、`http`（远程）、`sse`（服务器推送事件）

## 监控交互式会话

### 读取 TUI 状态
```
# Periodic capture to check if Claude is still working or waiting for input
terminal(command="tmux capture-pane -t dev -p -S -10")
```

观察以下指示符：
- 底部出现 `❯` = 等待你输入（Claude 已完成或正在提问）
- `●` 行 = Claude 正在实际使用工具（读取、写入、执行命令）
- `⏵⏵ bypass permissions on` = 状态栏显示的权限模式
- `◐ medium · /effort` = 状态栏中的当前 effort 级别
- `ctrl+o to expand` = 工具输出被截断（可在交互模式下展开）

### 上下文窗口健康度
在交互模式下使用 `/context` 查看上下文占用的彩色网格。关键阈值：
- **< 70%** —— 正常运行，完整精度
- **70-85%** —— 精度开始下降，考虑使用 `/compact`
- **> 85%** —— 幻觉风险显著上升，使用 `/compact` 或 `/clear`

## 环境变量

| 变量 | 效果 |
|----------|--------|
| `ANTHROPIC_API_KEY` | 用于认证的 API 密钥（OAuth 的替代方式） |
| `CLAUDE_CODE_EFFORT_LEVEL` | 默认 effort：`low`、`medium`、`high`、`max` 或 `auto` |
| `MAX_THINKING_TOKENS` | 限制思考令牌数（设为 `0` 则完全关闭思考） |
| `MAX_MCP_OUTPUT_TOKENS` | 限制 MCP 服务器的输出（默认值不一；可设为如 `50000`） |
| `CLAUDE_CODE_NO_FLICKER=1` | 启用替代屏幕渲染以消除终端闪烁 |
| `CLAUDE_CODE_SUBPROCESS_ENV_SCRUB` | 为安全起见从子进程中剔除凭据 |

## 成本与性能建议

1. 在打印模式下使用 `--max-turns` 以防止失控循环。多数任务从 5-10 开始。
2. 使用 `--max-budget-usd` 设定费用上限。注意：系统提示缓存的创建成本最低约 $0.05。
3. 简单任务使用 `--effort low`（更快、更便宜）。复杂推理使用 `high` 或 `max`。
4. CI/脚本化任务使用 `--bare` 以省去插件/钩子的发现开销。
5. 使用 `--allowedTools` 只保留所需能力（例如审查任务只用 `Read`）。
6. 交互式会话中上下文变大时使用 `/compact`。
7. 仅需分析已知内容时，用管道输入而非让 Claude 读取文件。
8. 简单任务使用 `--model haiku`（更便宜），复杂多步工作使用 `--model opus`。
9. 打印模式下使用 `--fallback-model haiku` 以平稳应对模型过载。
10. 不同任务开启新会话 —— 会话持续 5 小时；全新的上下文效率更高。
11. 在 CI 中使用 `--no-session-persistence` 以避免磁盘上堆积已保存的会话。

## 常见陷阱与注意事项

1. **交互模式必须使用 tmux** —— Claude Code 是完整的 TUI 应用。仅在 Hermes 终端中设置 `pty=true` 虽可运行，但 tmux 提供用于监控的 `capture-pane` 与用于输入的 `send-keys`，这对编排是必需的。
2. **`--dangerously-skip-permissions` 的警告对话框默认为 "No, exit"** —— 该默认值即安全选项；只有当你已在隔离环境中主动选择绕过时，才发送 Down 再发送 Enter。打印模式（`-p`）完全跳过该对话框。
3. **`--max-budget-usd` 的最低值约为 $0.05** —— 仅系统提示缓存的创建就消耗这一金额。设为更低会立即报错。
4. **`--max-turns` 仅对打印模式有效** —— 在交互式会话中被忽略。
5. **Claude 可能使用 `python` 而不是 `python`** —— 在没有 `python` 符号链接的系统上，Claude 的 bash 命令首次会失败，但它会自行纠正。
6. **会话恢复要求处于同一目录** —— `--continue` 查找当前工作目录下最近一次会话。
7. **`--json-schema` 需要足够的 `--max-turns`** —— Claude 必须先读取文件才能产出结构化输出，这需要多轮。
8. **信任对话框对每个目录只出现一次** —— 仅首次出现，之后被缓存。
9. **后台 tmux 会话会持续存在** —— 完成后务必用 `tmux kill-session -t <name>` 清理。
10. **斜杠命令（如 `/commit`）仅在交互模式下有效** —— 在 `-p` 模式下应改用自然语言描述任务。
11. **`--bare` 跳过 OAuth** —— 需要 `ANTHROPIC_API_KEY` 环境变量或设置中的 `apiKeyHelper`。
12. **上下文退化是真实存在的** —— 上下文窗口占用超过 70% 后，AI 输出质量会出现可测量的下降。用 `/context` 监控并主动 `/compact`。

## Hermes 智能体行为规则

1. **单一任务优先使用打印模式（`-p`）** —— 更简洁，无需处理对话框，输出结构化
2. **多轮交互工作使用 tmux** —— 这是编排该 TUI 的唯一可靠方式
3. **始终设置 `workdir`** —— 使 Claude 聚焦于正确的项目目录
4. **在打印模式下设置 `--max-turns`** —— 防止无限循环与费用失控
5. **监控 tmux 会话** —— 使用 `tmux capture-pane -t <session> -p -S -50` 检查进度
6. **留意 `❯` 提示符** —— 表示 Claude 正在等待输入（已完成或正在提问）
7. **清理 tmux 会话** —— 完成后销毁以避免资源泄漏
8. **向用户报告结果** —— 任务完成后，总结 Claude 所做的工作与产生的变更
9. **不要终止运行缓慢的会话** —— Claude 可能正在执行多步工作；应检查进度
10. **使用 `--allowedTools`** —— 将能力限制在任务实际需要的范围内
