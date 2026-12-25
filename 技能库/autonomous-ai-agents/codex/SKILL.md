---
name: codex
description: "用于通过 Hermes 终端把编码任务委托给 OpenAI Codex CLI（功能开发、PR）时。"
version: 1.0.1
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Coding-Agent, Codex, OpenAI, Code-Review, Refactoring]
    related_skills: [claude-code, hermes-agent]
---

# Codex CLI

通过 Hermes 终端将编码任务委托给 [Codex](https://github.com/openai/codex)。Codex 是 OpenAI 的自主编码智能体命令行工具。

## 何时使用

- 构建功能
- 重构
- PR 审查
- 批量修复 issue

需要 codex CLI 与一个 git 仓库。

## 前置条件

- 已安装 Codex：`npm install -g @openai/codex`
- 已配置 OpenAI 认证：`OPENAI_API_KEY`，或来自 Codex CLI 登录流程的 Codex OAuth 凭据
- **必须在 git 仓库内运行** —— Codex 拒绝在仓库之外运行
- 终端调用中使用 `pty=true` —— Codex 是交互式终端应用

对于 Hermes 自身，`model.provider: openai-codex` 使用由 Hermes 托管、位于 `~/.hermes/auth.json` 的 Codex OAuth（在 `hermes auth add openai-codex` 之后生效）。对于独立的 Codex CLI，有效的 CLI OAuth 会话可能位于 `~/.codex/auth.json`；不要仅凭 `OPENAI_API_KEY` 缺失就认定 Codex 认证缺失。

## 一次性任务

```
terminal(command="codex exec 'Add dark mode toggle to settings'", workdir="~/project", pty=true)
```

对于临时性工作（Codex 需要一个 git 仓库）：
```
terminal(command="cd $(mktemp -d) && git init && codex exec 'Build a snake game in Python'", pty=true)
```

## 后台模式（长任务）

```
# Start in background with PTY
terminal(command="codex exec --sandbox workspace-write 'Refactor the auth module'", workdir="~/project", background=true, pty=true)
# Returns session_id

# Monitor progress
process(action="poll", session_id="<id>")
process(action="log", session_id="<id>")

# Send input if Codex asks a question
process(action="submit", session_id="<id>", data="yes")

# Kill if needed
process(action="kill", session_id="<id>")
```

## 关键参数

| 参数 | 作用 |
|------|--------|
| `exec "prompt"` | 一次性执行，完成后即退出 |
| `--sandbox workspace-write`（`-s`） | 启用沙箱，但自动批准工作区内的文件改动（推荐的自动构建模式） |
| `--dangerously-bypass-approvals-and-sandbox` | 无沙箱、无审批（最快、最危险；`--yolo` 仍可作为隐藏别名使用） |
| `--sandbox danger-full-access` | 不使用 Codex 沙箱；当宿主服务上下文破坏 bubblewrap 时有效 |

> **已弃用：** `--full-auto` 仍然可用，但当前 CLI 会警告应改用 `--sandbox workspace-write`。

## Hermes 网关注意事项

当从 Hermes 网关/服务上下文（例如由 Telegram 驱动的智能体会话）调用 Codex CLI 时，即使同一命令在用户的交互式 shell 中可用，Codex 的 `workspace-write` 沙箱仍可能失败。典型症状是 bubblewrap/用户命名空间错误，例如 `setting up uid map: Permission denied` 或 `loopback: Failed RTM_NEWADDR: Operation not permitted`。

在该上下文中，建议优先使用：

```
codex exec --sandbox danger-full-access "<task>"
```

改用进程边界作为安全层：显式指定 `workdir`、启动前保持 git 状态干净、收窄任务提示、审查 `git diff`、运行针对性测试，并在提交大范围改动前由人工/智能体确认。

## PR 审查

克隆到临时目录以安全审查：

```
terminal(command="REVIEW=$(mktemp -d) && git clone https://github.com/user/repo.git $REVIEW && cd $REVIEW && gh pr checkout 42 && codex review --base origin/main", pty=true)
```

## 使用 worktree 并行修复 issue

```
# Create worktrees
terminal(command="git worktree add -b fix/issue-78 ~/.hermes/cache/scratch/issue-78 main", workdir="~/project")
terminal(command="git worktree add -b fix/issue-99 ~/.hermes/cache/scratch/issue-99 main", workdir="~/project")

# Launch Codex in each
terminal(command="codex --sandbox workspace-write exec 'Fix issue #78: <description>. Commit when done.'", workdir="~/.hermes/cache/scratch/issue-78", background=true, pty=true)
terminal(command="codex --sandbox workspace-write exec 'Fix issue #99: <description>. Commit when done.'", workdir="~/.hermes/cache/scratch/issue-99", background=true, pty=true)

# Monitor
process(action="list")

# After completion, push and create PRs
terminal(command="cd ~/.hermes/cache/scratch/issue-78 && git push -u origin fix/issue-78")
terminal(command="gh pr create --repo user/repo --head fix/issue-78 --title 'fix: ...' --body '...'")

# Cleanup
terminal(command="git worktree remove ~/.hermes/cache/scratch/issue-78", workdir="~/project")
```

## 批量 PR 审查

```
# Fetch all PR refs
terminal(command="git fetch origin '+refs/pull/*/head:refs/remotes/origin/pr/*'", workdir="~/project")

# Review multiple PRs in parallel
terminal(command="codex exec 'Review PR #86. git diff origin/main...origin/pr/86'", workdir="~/project", background=true, pty=true)
terminal(command="codex exec 'Review PR #87. git diff origin/main...origin/pr/87'", workdir="~/project", background=true, pty=true)

# Post results
terminal(command="gh pr comment 86 --body '<review>'", workdir="~/project")
```

## 规则

1. **始终使用 `pty=true`** —— Codex 是交互式终端应用，没有 PTY 会挂起
2. **需要 git 仓库** —— Codex 不会在 git 目录之外运行。临时性工作使用 `mktemp -d && git init`
3. **一次性任务使用 `exec`** —— `codex exec "prompt"` 执行完毕后干净退出
4. **构建时使用 `--sandbox workspace-write`** —— 自动批准沙箱内的改动（`--full-auto` 已为此弃用）
5. **长任务使用后台** —— 使用 `background=true`，并用 `process` 工具监控
6. **不要干扰** —— 用 `poll`/`log` 监控，对长时间运行的任务保持耐心
7. **可以并行** —— 批处理时同时运行多个 Codex 进程
