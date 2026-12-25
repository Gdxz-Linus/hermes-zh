---
name: opencode
description: "用于将编码任务委托给 OpenCode 命令行时，含功能开发与 PR 审查。"
version: 1.2.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Coding-Agent, OpenCode, Autonomous, Refactoring, Code-Review]
    related_skills: [claude-code, codex, hermes-agent]
---

# OpenCode 命令行

把 [OpenCode](https://opencode.ai) 作为由 Hermes 的终端/进程工具调度的自主编码工作单元使用。OpenCode 是一个不绑定特定模型供应商的开源 AI 编码智能体，提供 TUI 与命令行两种界面。

## 何时使用

- 用户明确要求使用 OpenCode
- 你希望由一个外部编码智能体来实现／重构／审查代码
- 你需要可随时查看进度的长时间编码会话
- 你希望在隔离的工作目录／工作树中并行执行任务

## 前置条件

- 已安装 OpenCode：`npm i -g opencode-ai@latest` 或 `brew install anomalyco/tap/opencode`
- 已配置认证：`opencode auth login`，或设置供应商环境变量（OPENROUTER_API_KEY 等）
- 验证：`opencode auth list` 应至少显示一个供应商
- 代码任务需要 Git 仓库（推荐）
- 交互式 TUI 会话需要 `pty=true`

## 可执行文件解析（重要）

不同的 shell 环境可能解析到不同的 OpenCode 可执行文件。若在你的终端与 Hermes 之间行为不一致，请检查：

```
terminal(command="which -a opencode")
terminal(command="opencode --version")
```

如有需要，显式固定可执行文件路径：

```
terminal(command="$HOME/.opencode/bin/opencode run '...'", workdir="~/project", pty=true)
```

## 一次性任务

对范围明确、非交互的任务使用 `opencode run`：

```
terminal(command="opencode run 'Add retry logic to API calls and update tests'", workdir="~/project")
```

用 `-f` 附加上下文文件：

```
terminal(command="opencode run 'Review this config for security issues' -f config.yaml -f .env.example", workdir="~/project")
```

用 `--thinking` 显示模型的思考过程：

```
terminal(command="opencode run 'Debug why tests fail in CI' --thinking", workdir="~/project")
```

强制指定模型：

```
terminal(command="opencode run 'Refactor auth module' --model openrouter/anthropic/claude-sonnet-4", workdir="~/project")
```

## 交互式会话（后台）

对于需要多轮往返的迭代工作，在后台启动 TUI：

```
terminal(command="opencode", workdir="~/project", background=true, pty=true)
# Returns session_id

# Send a prompt
process(action="submit", session_id="<id>", data="Implement OAuth refresh flow and add tests")

# Monitor progress
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")

# Send follow-up input
process(action="submit", session_id="<id>", data="Now add error handling for token expiry")

# Exit cleanly — Ctrl+C
process(action="write", session_id="<id>", data="\x03")
# Or just kill the process
process(action="kill", session_id="<id>")
```

**重要：** 不要使用 `/exit`——它不是有效的 OpenCode 命令，反而会打开一个智能体选择对话框。请用 Ctrl+C（`\x03`）或 `process(action="kill")` 退出。

### TUI 快捷键

| 按键 | 作用 |
|-----|--------|
| `Enter` | 提交消息（必要时按两次） |
| `Tab` | 在智能体之间切换（build/plan） |
| `Ctrl+P` | 打开命令面板 |
| `Ctrl+X L` | 切换会话 |
| `Ctrl+X M` | 切换模型 |
| `Ctrl+X N` | 新建会话 |
| `Ctrl+X E` | 打开编辑器 |
| `Ctrl+C` | 退出 OpenCode |

### 恢复会话

退出后 OpenCode 会打印一个会话 ID。按如下方式恢复：

```
terminal(command="opencode -c", workdir="~/project", background=true, pty=true)  # Continue last session
terminal(command="opencode -s ses_abc123", workdir="~/project", background=true, pty=true)  # Specific session
```

## 常用参数

| 参数 | 用途 |
|------|-----|
| `run 'prompt'` | 一次性执行后退出 |
| `--continue` / `-c` | 继续上一次的 OpenCode 会话 |
| `--session <id>` / `-s` | 继续某个指定会话 |
| `--agent <name>` | 选择 OpenCode 智能体（build 或 plan） |
| `--model provider/model` | 强制指定模型 |
| `--format json` | 机器可读的输出／事件 |
| `--file <path>` / `-f` | 把文件附加到消息中 |
| `--thinking` | 显示模型思考块 |
| `--variant <level>` | 推理强度（high、max、minimal） |
| `--title <name>` | 为会话命名 |
| `--attach <url>` | 连接到正在运行的 opencode 服务 |

## 操作流程

1. 确认工具就绪：
   - `terminal(command="opencode --version")`
   - `terminal(command="opencode auth list")`
2. 对范围明确的任务，使用 `opencode run '...'`（无需 pty）。
3. 对迭代型任务，以 `background=true, pty=true` 启动 `opencode`。
4. 用 `process(action="poll"|"log")` 监控长任务。
5. 若 OpenCode 请求输入，通过 `process(action="submit", ...)` 回应。
6. 用 `process(action="write", data="\x03")` 或 `process(action="kill")` 退出。
7. 向用户总结文件改动、测试结果与后续步骤。

## PR 审查工作流

OpenCode 内置 PR 命令：

```
terminal(command="opencode pr 42", workdir="~/project", pty=true)
```

或者为隔离起见，在临时克隆中审查：

```
terminal(command="REVIEW=$(mktemp -d) && git clone https://github.com/user/repo.git $REVIEW && cd $REVIEW && opencode run 'Review this PR vs main. Report bugs, security risks, test gaps, and style issues.' -f $(git diff origin/main --name-only | head -20 | tr '\n' ' ')", pty=true)
```

## 并行工作模式

使用彼此独立的工作目录／工作树以避免冲突：

```
terminal(command="opencode run 'Fix issue #101 and commit'", workdir="~/.hermes/cache/scratch/issue-101", background=true, pty=true)
terminal(command="opencode run 'Add parser regression tests and commit'", workdir="~/.hermes/cache/scratch/issue-102", background=true, pty=true)
process(action="list")
```

## 会话与成本管理

列出历史会话：

```
terminal(command="opencode session list")
```

查看 token 用量与成本：

```
terminal(command="opencode stats")
terminal(command="opencode stats --days 7 --models anthropic/claude-sonnet-4")
```

## 常见陷阱

- 交互式 `opencode`（TUI）会话需要 `pty=true`。`opencode run` 命令不需要 pty。
- `/exit` 不是有效命令——它会打开智能体选择器。请用 Ctrl+C 退出 TUI。
- PATH 不一致可能导致选中错误的 OpenCode 可执行文件／模型配置。
- 若 OpenCode 看起来卡住，先查日志再杀进程：
  - `process(action="log", session_id="<id>")`
- 避免在并行的 OpenCode 会话之间共用一个工作目录。
- 在 TUI 中提交消息时 Enter 可能需要按两次（一次确认文本，一次发送）。

## 验证

冒烟测试：

```
terminal(command="opencode run 'Respond with exactly: OPENCODE_SMOKE_OK'")
```

成功判定标准：
- 输出中包含 `OPENCODE_SMOKE_OK`
- 命令退出且没有供应商／模型相关报错
- 对代码任务：预期的文件已被改动且测试通过

## 规则

1. 一次性自动化优先使用 `opencode run`——它更简单，且无需 pty。
2. 仅在需要迭代时使用交互式后台模式。
3. 始终把 OpenCode 会话限定在单个仓库／工作目录内。
4. 对长任务，依据 `process` 日志提供进度更新。
5. 报告具体结果（改动的文件、测试、遗留风险）。
6. 用 Ctrl+C 或 kill 退出交互式会话，绝不用 `/exit`。
