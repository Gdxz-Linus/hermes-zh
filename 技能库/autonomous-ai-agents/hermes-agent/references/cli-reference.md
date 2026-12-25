# Hermes 命令行参考（CLI Reference）

任何内容看起来过时时的实时来源：`hermes --help`、`hermes <command> --help`、
https://hermes-agent.nousresearch.com/docs/reference/cli-commands

### 全局标志（Global Flags）

```
hermes [flags] [command]        (no subcommand = interactive chat)

  --version, -V             Show version
  -z, --oneshot PROMPT      One-shot: print ONLY the final response (for scripts/pipes)
  -m MODEL  --provider P    Model/provider override for this invocation
  -t, --toolsets LIST       Comma-separated toolsets for this invocation
  --resume, -r SESSION      Resume session by ID or title
  --continue, -c [NAME]     Resume by name, or most recent session
  --worktree, -w            Isolated git worktree mode (parallel agents)
  --skills, -s SKILL        Preload skills (comma-separate or repeat)
  --profile, -p NAME        Use a named profile
  --yolo                    Skip dangerous command approval
  --tui / --cli             Force the Ink TUI / classic REPL
  --ignore-rules            Skip AGENTS.md/SOUL.md/memory/skill injection
  --safe-mode               Disable ALL customizations (troubleshooting)
  --pass-session-id         Include session ID in system prompt
```

### 聊天（Chat）

```
hermes chat [flags]
  -q, --query TEXT          Single query, non-interactive
  --image PATH              Attach a local image to a single query
  -Q, --quiet               Suppress banner, spinner, tool previews
  --checkpoints             Enable filesystem checkpoints (/rollback)
  --max-turns N             Cap tool-calling iterations
  --source TAG              Session source tag (default: cli)
```
（外加上述全局标志）

### 配置（Configuration）

```
hermes setup [section]      Wizard (model|tts|terminal|gateway|tools|agent)
hermes model                Interactive model/provider picker
hermes fallback [add|remove|list]  Fallback provider chain
hermes config [show|edit|get|set|unset|path|env-path|check|migrate]
hermes login / logout       OAuth sign-in / clear stored auth
hermes doctor [--fix]       Check dependencies and config
hermes status [--full]      Component summary (--full: every section)
```

### 工具与技能（Tools & Skills）

```
hermes tools [list|enable NAME|disable NAME]   Per-platform toolsets (curses UI with no args)

hermes skills list|browse|search QUERY|inspect ID
hermes skills install ID    Hub identifier OR a direct https://…/SKILL.md URL
hermes skills config        Enable/disable skills per platform
hermes skills check|update|uninstall|publish PATH
hermes skills tap add REPO  Add a GitHub repo as a skill source
hermes bundles              Skill bundles (one /<name> alias loads several skills)
```

### MCP 服务器（MCP Servers）

```
hermes mcp add NAME (--url or --command) | remove | list | test NAME
hermes mcp add NAME --url URL --auth oauth   Remote server with OAuth sign-in
hermes mcp configure NAME             Toggle tool selection
hermes mcp-serve                      Run Hermes as an MCP server (mcp-serve plugin)
```
细节（传输方式、工具发现）：`references/native-mcp.md`。

### 网关（Gateway，消息平台）

```
hermes gateway run|install|start|stop|restart|status|setup
```

20 多个平台：Telegram、Discord、Slack、WhatsApp（Baileys + Business Cloud API）、iMessage（Photon——`hermes photon setup`）、Signal、Email、SMS、Matrix、Mattermost、Teams、LINE、SimpleX、ntfy、Google Chat、Home Assistant、DingTalk、Feishu、WeCom、Weixin、API Server、Webhooks。Open WebUI 通过 API Server 适配器接入。多数适配器随 `plugins/platforms/` 提供。
文档：https://hermes-agent.nousresearch.com/docs/user-guide/messaging/

### 会话（Sessions）

```
hermes sessions list|browse|rename ID TITLE|delete ID|export OUT|prune|stats
```

### 定时任务与 Webhook（Cron / Webhooks）

```
hermes cron list|create SCHED|edit ID|pause|resume|run ID|remove|status
    Schedules: '30m', 'every 2h', '0 9 * * *', ISO timestamp
hermes webhook subscribe NAME|list|remove NAME|test NAME
```
Webhook 的负载与路由：`references/webhooks.md`。

### 配置档（Profiles）

```
hermes profile list|create NAME (--clone|--clone-all|--clone-from)|use|show|delete
hermes profile rename A B | alias NAME | export NAME | import FILE
hermes profile migrate-identity A B   Retry a completed rename's session/routing identity migration
```

### 凭据与凭据池（Credentials & Pools）

```
hermes auth                 Interactive credential manager
hermes auth add [PROVIDER]  Add OAuth or API-key credential (nous, openai-codex, qwen-oauth, …)
hermes auth list|remove P IDX|reset PROVIDER|status
```
同一提供方的多个凭据构成一个凭据池，自动轮换并跳过已耗尽的密钥。

### 其他（Other）

```
hermes desktop / gui        Native desktop app
hermes dashboard            Web admin panel + embedded chat (--stop / --status)
hermes proxy                OpenAI-compatible local proxy backed by an OAuth provider
hermes portal               Quick setup / sign in via Nous Portal
hermes kanban <verb>        Multi-agent work-queue board
hermes project              Named multi-folder workspaces (see references/projects-and-folders.md)
hermes skin list|use|set    Switch/tweak skins (see references/themes.md)
hermes pets <verb>          Pet mascots (see references/petdex.md)
hermes memory setup|status|off|reset   Memory provider
hermes secrets bitwarden|onepassword   External secret stores
hermes moa                  Mixture-of-Agents slots
hermes hooks / security / backup / import / checkpoints / console
hermes logs [-f] [errors]   View agent/error logs
hermes send                 One-off message through a gateway platform
hermes pairing / plugins / insights / journey / computer-use
hermes acp                  ACP server (IDE integration)
hermes completion bash|zsh|fish
hermes update / uninstall
```

由插件与提供方提供的子命令（例如 `hermes photon setup`）只有在对应插件已安装并启用后才会出现。从 OpenClaw、Claude Code、Codex CLI 或 Cursor 导入（`hermes import-agent <agent>`，以及较旧的 `hermes claw migrate|cleanup`）来自 `agent-importers` 插件；一次新的 `hermes setup` 如果发现上述任一智能体，会主动提议安装它。

### 内容查找位置（Where to Find Things）

| 查找…… | 位置 |
|---|---|
| 配置选项 | `hermes config edit` · [配置文档](https://hermes-agent.nousresearch.com/docs/user-guide/configuration) |
| 工具 / 工具集 | `hermes tools list` · [工具参考](https://hermes-agent.nousresearch.com/docs/reference/tools-reference) |
| 技能目录 | `hermes skills browse` · [技能目录](https://hermes-agent.nousresearch.com/docs/reference/skills-catalog) |
| 提供方设置 | `hermes model` · [提供方指南](https://hermes-agent.nousresearch.com/docs/integrations/providers) |
| 环境变量 | `hermes config env-path` · [环境变量参考](https://hermes-agent.nousresearch.com/docs/reference/environment-variables) |
| 网关日志 | `~/.hermes/logs/gateway.log`（或 `hermes logs`） |
| 会话 | `hermes sessions browse`（读取 state.db） |
