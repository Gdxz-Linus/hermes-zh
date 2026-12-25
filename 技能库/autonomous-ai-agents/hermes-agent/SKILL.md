---
name: hermes-agent
description: "用于使用、配置、设置主题、扩展与编排 Hermes Agent 时。"
version: 3.3.0
author: Hermes Agent + Teknium
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [hermes, setup, configuration, multi-agent, spawning, cli, gateway, bots, bot-mode, features, themes, skins, desktop-plugins, tui-widgets, petdex, development]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [claude-code, codex, opencode]
---

# Hermes Agent

Hermes Agent 是 Nous Research 推出的开源 AI 智能体框架，可运行在终端、原生桌面应用、即时通讯平台与 IDE 中。它与 Claude Code（Anthropic）、Codex（OpenAI）和 OpenClaw 属于同一类——即通过工具调用与系统交互的自主编码与任务执行智能体。Hermes 可对接任意模型提供方（OpenRouter、Anthropic、OpenAI、Google、DeepSeek、xAI、本地模型，以及另外 20 余个），并可在 Linux、macOS、Windows 与 WSL 上运行。

Hermes 的不同之处：

- **通过技能自我改进**——Hermes 把可复用的流程保存为技能，加载进后续会话，从而从经验中学习。
- **跨会话的持久记忆**——记住你是谁、你的偏好、环境细节与已获得的教训。记忆后端可替换。
- **多平台网关**——同一个智能体可运行在 Telegram、Discord、Slack、WhatsApp、iMessage、
  Signal、Matrix、Teams、Email 以及十多个平台上，且拥有完整工具权限，不只是聊天。
- **多种运行形态**——同一个智能体内核驱动 CLI、Ink TUI、原生 Electron 桌面应用、浏览器
  Webapp、Web 管理面板，以及面向 IDE（VS Code / Zed / JetBrains）的 ACP 服务。
- **与模型提供方无关**——可在工作流中途更换模型与提供方；凭据池会在多个 API 密钥之间自动轮换。
- **配置文件（Profile）**——以相互隔离的配置、会话、技能与记忆运行多个独立的 Hermes 实例。
- **可扩展与可换主题**——插件、MCP 服务、自定义工具、webhook 触发、定时任务调度、为每种形态换肤的皮肤、桌面端 UI 插件、TUI 小组件，以及宠物形象。

**本技能是一个索引中心。** 正文覆盖身份、快速开始、派生与编排，以及不可违反的硬性约束。其余内容都在参考文件中——**回答之前先加载（下方）对应的参考文件**；不要只凭正文回答细节问题。

**文档：** https://hermesagent.com/docs/

**用用户的语言回答配置问题。** 下面的命令与路径是给你用的。先把你能做的事和用户下一步要做的事讲清楚。在被问到或必要时再给出技术细节。若请求含义不明，问一个简短的问题就停下。不要让用户在内部概念之间做选择。例如，若有人要求把其机器人搬过来，整个首次回复可以是：「我们先从一个开始。把它的说明贴在这里，不要包含密钥，或者告诉我它是做什么的，我来帮你重建。」不要列举机器人类型、不要解释存储方式、不要承诺迁移历史、也不要假设存在导入工具。

## 适用范围与核实

本技能是一份简明操作指南，不是 Hermes 每一项功能的完整权威说明。如果某项 Hermes 功能、命令或设置未在此处或参考文件中提到，不要把这种未提及当作它不存在的证据。在给出否定回答之前，请核对在线仓库与官方文档。

核实的入口，按成本从低到高：

- **每一项已发布功能，各占一行：https://hermesagent.com/docs/llms.txt。** 凡遇到「Hermes 能做 X 吗？」或「X 怎么做？」，都从这里开始——它为整套文档建立索引，并链接到给出答案的页面。它在每次构建时都从文档目录树生成，因此从不落后于产品。用 `web_extract` 抓取它；网页工具
  关闭时用 `curl -s https://hermesagent.com/docs/llms.txt`。整套文档合成一个文件的版本在
  `/docs/llms-full.txt`。
- CLI 命令：`hermes --help`、`hermes <command> --help`，以及 `hermes_cli/main.py`
- 源码树：https://github.com/NousResearch/hermes-agent

绝不要凭记忆回答「Hermes 做不到这个」。Hermes 已发布的功能远多于本技能正文所描述的，而那个索引的存在就是为了让任何否定回答都可以被核实。

## 快速开始

```bash
# Install (shell installer — bootstraps PM, Python, dependencies, and the launcher)
curl -fsSL https://hermesagent.com/install.sh | bash

# Interactive chat (default surface; set display.interface: tui to launch the Ink TUI instead)
hermes

# Single query
hermes chat -q "What is the capital of France?"

# Setup wizard  /  pick model+provider  /  health check
hermes setup
hermes model
hermes doctor

# Other surfaces
hermes desktop                 # launch the native desktop app (alias: hermes gui)
hermes webapp                  # serve the Desktop/Webapp workspace in a browser
hermes dashboard               # web admin panel + embedded chat
hermes proxy                   # OpenAI-compatible local proxy backed by your OAuth provider
```

## 关键路径

```
~/.hermes/config.yaml       Main configuration (settings — never secrets)
~/.hermes/.env              API keys and secrets ONLY (under $HERMES_HOME if set)
$HERMES_HOME/skills/        Installed skills
~/.hermes/skins/            Custom themes (see references/themes.md)
~/.hermes/desktop-plugins/  Desktop app UI plugins (see references/desktop-plugins.md)
~/.hermes/tui-widgets/      TUI widget apps (see references/tui-widgets.md)
~/.hermes/pets/             Installed pet mascots (see references/petdex.md)
~/.hermes/state.db          Canonical session store (SQLite + FTS5)
~/.hermes/sessions/         Gateway routing index, request dumps, *.jsonl transcripts
~/.hermes/logs/             Gateway and error logs
~/.hermes/auth.json         OAuth tokens and credential pools
~/.hermes/hermes-agent/     Source code (if git-installed)
```

配置文件使用 `~/.hermes/profiles/<name>/`，目录布局相同。当某个配置文件处于激活状态时，用
`$HERMES_HOME` 解析出真实的宿主目录——绝不要硬编码 `~/.hermes`。

## 路由表——按任务加载对应参考文件

| 用户想要…… | 加载 |
|---|---|
| **下面未列出的任何内容——「Hermes 能做 X 吗？」、「X 怎么配置？」** | **https://hermesagent.com/docs/llms.txt** |
| Bot 模式：会聊天、执行常规例行任务、参与群聊或互相发消息的智能体（桌面端与 Webapp 的 Agents 侧栏；经典界面中的 Bots 标签页） | 文档：`/user-guide/bot-mode` |
| CLI 命令、子命令、参数，「X 怎么运行」 | `references/cli-reference.md` |
| 会话内的斜杠命令 | `references/slash-commands.md` |
| 模型提供方配置、API 密钥、OAuth | `references/providers-and-models.md` |
| config.yaml 各配置段、工具集、语音／STT／TTS | `references/configuration.md` |
| AGENTS.md / .hermes.md / CLAUDE.md 项目规则 | `references/project-context-files.md` |
| 密钥脱敏、个人身份信息、批准模式、「重置权限」 | `references/security-privacy.md` |
| 任务委派、定时任务、资料整编、看板 | `references/background-systems.md` |
| `hermes project` 工作区、多文件夹项目、桌面端侧栏分组 | `references/projects-and-folders.md` |
| MCP 服务（添加、目录、`hermes mcp`） | `references/native-mcp.md` |
| Webhook 路由与事件驱动的运行 | `references/webhooks.md` |
| 自定义主题／皮肤（「合成波主题」、「把那个金色 ● 改掉」） | `references/themes.md` + `templates/skin.yaml` |
| 桌面端应用 UI 元素（面板、小组件、⌘K 命令、页面） | `references/desktop-plugins.md` + `templates/plugin.js` |
| 实时 TUI 面板或模态小组件（滚动行情、时钟、仪表盘） | `references/tui-widgets.md` + `templates/clock.mjs` |
| 宠物形象——安装、选择、缩放、诊断 | `references/petdex.md` |
| Windows 特有问题（快捷键、WinError 10106、BOM） | `references/windows-quirks.md` |
| 排障：语音、工具缺失、网关、辅助模型 | `references/troubleshooting.md` |
| 贡献代码：新增工具、斜杠命令、测试 | `references/contributor-guide.md` |
| delegate_task 报出「capped at N」 | `references/delegate-task-concurrency-diagnosis.md` |
| 「X 应用能用我的 Nous Portal 订阅／OAuth 吗？」 | `references/portal-auth-for-third-party-apps.md` |
| 接入即时通讯平台（Telegram、Discord、Slack、WhatsApp 等） | 文档：`/user-guide/messaging` |

上面的参考文件清单不是功能清单——它是需要超出其文档页面才能说清的主题集合。对 Hermes 已发布的其他一切功能，抓取 `llms.txt`，它会把问题映射到给出答案的页面。

有两条换肤规则即使不加载参考文件也成立：**皮肤由你自己动手应用**（`hermes config set display.skin <name>`
——每种形态都会在约一秒内实时重绘；不要让用户去运行 `/skin`），以及**要调整某一个颜色就编辑当前生效的皮肤**（`hermes skin set <key> <hex>`）——绝不要去派生 `default`，那会丢掉调色板并重置背景。

## 派生额外的 Hermes 实例

把额外的 Hermes 进程作为完全独立的子进程运行——独立的会话、工具与环境。

### 何时用本方式而非 delegate_task

| | `delegate_task` | 派生 `hermes` 进程 |
|-|-----------------|--------------------------|
| 隔离程度 | 独立对话，共享进程 | 完全独立的进程 |
| 持续时长 | 分钟级（受父循环约束） | 数小时／数天 |
| 工具权限 | 父级工具的子集 | 完整工具权限 |
| 可交互 | 否 | 是（PTY 模式） |
| 适用场景 | 快速的并行子任务 | 长时间的自主任务 |

### 单次执行模式

```
terminal(command="hermes chat -q 'Research GRPO papers and write summary to ~/research/grpo.md'", timeout=300)

# Background for long tasks:
terminal(command="hermes chat -q 'Set up CI/CD for ~/myapp'", background=true)
```

### 交互式 PTY 模式（通过 tmux）

Hermes 使用 prompt_toolkit，它需要一个真实终端。交互式派生请用 tmux。一次调用里执行
`tmux send-keys -t agent1 'text' Enter` 即可提交：在输入停顿四分之一秒之后，Hermes 会把结束快速输入串的那个单独 Enter 当作提交，而多行粘贴内容内部的 Enter 仍然是换行。下面的做法会在短暂停顿后把 `Enter` 作为单独一次调用发送，因此提交立刻生效，不依赖上述时序。两个做法都等待 `❯` 输入提示符（默认皮肤的符号；如果你改过皮肤，就用你的皮肤提示符），而不是固定睡眠等待：首次启动可能远慢于几秒钟，而在提示符出现之前发送的输入会丢失。

```
# Start
terminal(command="tmux new-session -d -s agent1 -x 120 -y 40 'hermes'", timeout=10)

# Wait for the input prompt (❯), then send a message
terminal(command="for i in $(seq 90); do tmux capture-pane -t agent1 -p | grep -q '❯' && break; sleep 1; done; tmux capture-pane -t agent1 -p | grep -q '❯' && tmux send-keys -t agent1 'Build a FastAPI auth service' && sleep 0.5 && tmux send-keys -t agent1 Enter", timeout=100)

# Read output
terminal(command="sleep 20 && tmux capture-pane -t agent1 -p", timeout=5)

# Send follow-up
terminal(command="tmux send-keys -t agent1 'Add rate limiting middleware' && sleep 0.5 && tmux send-keys -t agent1 Enter", timeout=5)

# Exit
terminal(command="tmux send-keys -t agent1 '/exit' && sleep 0.5 && tmux send-keys -t agent1 Enter && sleep 2 && tmux kill-session -t agent1", timeout=10)
```

**没有 tmux**（`command -v tmux` 没有任何输出，例如较旧的 Hermes Docker 镜像）：把 Hermes 作为
PTY 后台进程运行，并用 `process_manage` 驱动它。标准输入仅在 `pty=true` 时存在。`submit` 会把文本连同键盘所发的回车键一起送出，Hermes 提交它的方式与单次调用 tmux `send-keys` 相同。下面的做法则是先 `write` 文本，停顿，再单独 `write` 那个回车（`"\r"`），因而不依赖输入串的时序。首次写入之前要等待输入提示符：启动期间 Hermes 会查询终端颜色然后清空它的输入缓冲，因此在提示符出现之前写入的文本会被静默丢弃。

```
terminal(command="hermes", background=true, pty=true)   # returns session_id
process_manage(action="log", session_id="<id>", limit=20)   # repeat, with terminal(command="sleep 1") between, until the ❯ prompt line shows
process_manage(action="write", session_id="<id>", data="Build a FastAPI auth service")
terminal(command="sleep 0.5")
process_manage(action="write", session_id="<id>", data="\r")
process_manage(action="log", session_id="<id>", limit=40)   # read the screen
process_manage(action="write", session_id="<id>", data="/exit")
terminal(command="sleep 0.5")
process_manage(action="write", session_id="<id>", data="\r")
```

### 多智能体协同

```
# Agent A: backend
terminal(command="tmux new-session -d -s backend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="for i in $(seq 90); do tmux capture-pane -t backend -p | grep -q '❯' && break; sleep 1; done; tmux capture-pane -t backend -p | grep -q '❯' && tmux send-keys -t backend 'Build REST API for user management' && sleep 0.5 && tmux send-keys -t backend Enter", timeout=100)

# Agent B: frontend
terminal(command="tmux new-session -d -s frontend -x 120 -y 40 'hermes -w'", timeout=10)
terminal(command="for i in $(seq 90); do tmux capture-pane -t frontend -p | grep -q '❯' && break; sleep 1; done; tmux capture-pane -t frontend -p | grep -q '❯' && tmux send-keys -t frontend 'Build React dashboard for user management' && sleep 0.5 && tmux send-keys -t frontend Enter", timeout=100)

# Check progress, relay context between them
terminal(command="tmux capture-pane -t backend -p | tail -30", timeout=5)
terminal(command="tmux send-keys -t frontend 'Here is the API schema from the backend agent: ...' && sleep 0.5 && tmux send-keys -t frontend Enter", timeout=5)
```

### 会话恢复

```
# Resume most recent session
terminal(command="tmux new-session -d -s resumed 'hermes --continue'", timeout=10)

# Resume specific session
terminal(command="tmux new-session -d -s resumed 'hermes --resume 20260225_143052_a1b2c3'", timeout=10)
```

### 要点提示

- **快速子任务优先用 `delegate_task`**——比派生一个完整进程开销更小
- **派生会改代码的智能体时使用 `-w`（工作树模式）**——可避免 git 冲突
- **为单次执行模式设置超时**——复杂任务可能需要 5-10 分钟
- **发出后无需再跟进的任务用 `hermes chat -q`**——不需要 PTY
- **已安装 tmux 时，交互式会话优先用 tmux**——`capture-pane` 读取的是渲染后的屏幕；
  PTY 后台方式只有原始输出日志
- **定时任务**请用 `cronjob` 工具，而不是派生子进程——它负责投递与重试
- **「delegate_task 被限制在 N 个」的报告**——见 `references/delegate-task-concurrency-diagnosis.md`。
  Hermes 中真实的限制路径有三处；若都没有触发，那就是模型自我限制，并把它说成「运行时限制了。」
- **「外部应用 $external_app 能用我的 Nous Portal 订阅／OAuth 吗？」**——见
  `references/portal-auth-for-third-party-apps.md`。按三个层面带用户走一遍（插件与应用之别、
  Portal 实际暴露了什么、本地代理转发的选项）。

## 运行形态（快速导览）

- **桌面应用**（`hermes desktop` / `hermes gui`）——适用于 macOS/Linux/Windows 的原生 Electron
  应用：流式对话、会话列表、Cmd+K 命令面板、拖入文件、系统通知，以及一份机器级注册表
  （设置 → 机器 → 已保存的连接）。添加远程后端就在那里操作：**添加连接 → 远程机器**
  （若要替换应用自身的后端则为 **主机器 → 连接方式 → 远程机器**：机器 URL、自动探测出的登录入口或令牌输入框、**保存并重新连接**）。添加连接的编辑器只提供 **会话令牌**（默认）或 **登录**（OAuth 路径；在提供方探测完成后其标签变为 **使用 `<provider>` 登录**，对于仅支持密码的后端则保持通用的 **登录**，它会在应用窗口中打开网关 Webapp 的 `/login` 页面——
  编辑器本身没有用户名／密码输入框），SSH 条目则填写单个复合字段 `user@host:port`。非交互式挂接需要同时具备 `HERMES_DESKTOP_REMOTE_URL` 与 `HERMES_DESKTOP_REMOTE_TOKEN`；仅在单机环境下，还可以从智能体侧栏把智能体指向它自己的后端（**连接到远程机器……**，当注册的机器超过一台后该项隐藏）。用 UI 插件扩展它——见 `references/desktop-plugins.md`。
- **Webapp**（`hermes webapp`）——重新设计过的桌面端工作区由网关在浏览器中提供（包含 Bot 模式：侧栏中的 **Agents** 与 **Group chats**、**Routines**、**Library**、**Hermes Market**、文件树、
  Git 变更审查、预览以及宿主终端——不是那个独立的 Web 管理面板）。仅在原生端可用的功能
  （全局快捷键、HUD 或窗口置顶浮层、操作系统窗口检查、启动外部终端、自动更新）保留在
  Electron 中；Agent Screen 与麦克风／剪贴板类功能需要 HTTPS 或 `127.0.0.1`（`localhost`）。
- **Web 管理面板**（`hermes dashboard`）——完整的管理后台：即时通讯渠道、MCP 服务、webhook、记忆、配置文件构建器，另有内嵌的 `hermes --tui` 对话。位于 OAuth／令牌校验之后。
- **Ink TUI**（`hermes --tui` 或 `display.interface: tui`）——带停靠式小组件应用的终端界面
  ——见 `references/tui-widgets.md`。
- **兼容 OpenAI 的代理**（`hermes proxy`）——由你登录的任意 OAuth 提供方支撑的本地 OpenAI API。让 Codex CLI、Aider、Cline 或任何脚本指向它，用 `hermes proxy start` 打印出的 API 密钥
  （同样存在于 `$HERMES_HOME/proxy_token`）。

## 硬性约束（无论加载了什么，都不可违反）

- **绝不破坏提示缓存**——不要在对话中途改动已有上下文、工具集或系统提示。唯一的例外是上下文压缩。
- **消息角色交替**——绝不能连续出现两条助手消息或两条用户消息；只有 `tool` 结果可以连续出现。
- **密钥放 `.env`，设置放 `config.yaml`**——绝不要让用户把非凭据类的设置写进 `.env`。
- **路径要适配配置文件**——代码中用 `get_hermes_home()`，会话中解析路径用 `$HERMES_HOME`。
- **绝不替用户手动编辑 `config.yaml`**——使用 `hermes config set KEY VAL`；一个错位的缩进就能损坏文件并使正在运行的网关中断。
