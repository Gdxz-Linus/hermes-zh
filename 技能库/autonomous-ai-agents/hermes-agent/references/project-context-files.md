# 项目上下文文件（Project Context Files）

Hermes 通过从工作目录读取上下文文件，把项目级指令注入系统提示词。发现顺序是
**先匹配者胜出**——每个会话只加载一个项目上下文来源。

| File (in priority order) | Discovery | Use when |
|---|---|---|
| `.hermes.md` / `HERMES.md` | 沿父目录向上查找直到 git 根目录，在 git 根目录停止 | 你想要分层项目规则（根目录 + 各包覆盖） |
| `AGENTS.md` / `agents.md` | **仅当前工作目录（Cwd only）**——子目录和父目录中的副本会被忽略 | 你想要可移植的智能体指令，在 Hermes、Claude Code、Codex 等中表现一致 |
| `CLAUDE.md` / `claude.md` | 仅当前工作目录 | 与 AGENTS.md 相同，Claude 风格 |
| `.cursorrules` / `.cursor/rules/*.mdc` | 仅当前工作目录 | 从 Cursor 迁移 |

`SOUL.md`（位于 `$HERMES_HOME`）是独立的，存在时始终加载——它设定智能体身份，
而不是项目规则。

### 选择正确的文件（Pick the right one）

- **使用 `.hermes.md`**：当你想要位于 cwd 之上（根目录 + 子树）的 Hermes 专用
  行为，或希望规则从父目录继承时。父目录遍历止于 git 根目录，因此主目录级别的
  `.hermes.md` 不会泄漏到每个项目（git 仓库的根目录就是边界）。
- **使用 `AGENTS.md`**：当同一个项目也会由其他智能体（Codex、Claude Code、
  OpenCode）处理时。这些工具对 `AGENTS.md` 都有自己的约定，而“仅当前工作
  目录”的契约使该文件保持可移植。
- **不要把项目规则放进 `~/.hermes/AGENTS.md`**（或任何其他主目录级别的
  位置）。当 Hermes 以该目录作为 cwd 运行时，文件会加载——但只对那一个目录
  生效。若需要跨项目上下文，请使用 `SOUL.md`（位于 `$HERMES_HOME`，仅用于
  身份）或通过 `hermes skills install` 安装技能。

### 大小与截断（Size and truncation）

每个上下文文件上限为 20,000 个字符。超过此长度的文件会按**头部 + 尾部**截断
（丢弃中间部分，并带有 `[...truncated...]` 标记）。对于大型项目规则，相比塞进
一个文件，更建议拆分成多个技能。

### 安全（Security）

所有上下文文件在进入系统提示词之前都会经过威胁模式扫描器。匹配提示词注入或
提示词武器（promptware）的模式会被替换为 `[BLOCKED: ...]` 占位符。这意味着
包含明显注入尝试的 `AGENTS.md` 不会到达模型——扫描器拦截的是内容，而不是
文件，因此文件其余部分仍会加载。

### 为单个会话禁用（Disable for one session）

`hermes --ignore-rules` 会跳过所有项目上下文文件（`.hermes.md`、`AGENTS.md`、
`CLAUDE.md`、`.cursorrules`）**以及** `SOUL.md` 身份的自动注入，还会跳过用户
配置、插件和 MCP 服务器。用它来隔离问题究竟出在你的配置还是 Hermes 本身。

### 示例：一个小型 `.hermes.md`（Example）

```markdown
# My Project

Hermes: when working in this repo, follow these rules.

## Build
- Always run `make test` before declaring a change done.
- Use `uv run` for Python, not `pip install`.

## Style
- Prefer `pathlib.Path` over `os.path`.
- No `print()` in production code — use the `logger`.
```

当 Hermes 在 `/home/me/projects/myrepo` 的任意子目录中运行时，
`/home/me/projects/myrepo/.hermes.md` 处的该文件会被自动加载；但在
`/home/me/other-project` 中运行时不会加载。
