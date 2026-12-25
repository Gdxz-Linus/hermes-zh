---
name: google-workspace
description: "用于通过 gws 命令行或 Python 操作 Gmail、Calendar、Drive、Contacts、Sheets 与 Docs 时。"
version: 1.2.0
author: Nous Research
license: MIT
platforms: [linux, macos, windows]
required_credential_files:
  - path: google_token.json
    description: Google OAuth2 令牌（由初始化脚本生成）
  - path: google_client_secret.json
    description: Google OAuth2 客户端凭据（从 Google Cloud 控制台下载）
metadata:
  hermes:
    tags: [Google, Gmail, Calendar, Drive, Sheets, Docs, Contacts, Email, OAuth]
    homepage: https://github.com/NousResearch/hermes-agent
    related_skills: [himalaya]
---

# Google Workspace

通过 Hermes 托管的 OAuth 与一层轻量的 CLI 封装，访问 Gmail、Calendar、Drive、Contacts、Sheets 与 Docs。当已安装 `gws` 时，本技能使用它作为执行后端以获得更广的 Google Workspace 覆盖范围；否则回退到随附的 Python 客户端实现。

已登录 Nous Portal？托管的 Gmail、Google Calendar、Drive、Docs、Sheets、Slides 与 Tasks 连接器覆盖相同的范围，且无需搭建 Google Cloud 项目或 OAuth 客户端（`manage_connections`）。当你希望使用自己的 OAuth 客户端、需要 Contacts，或需要使用 `gws` CLI 时，使用本技能。

## 参考资料

- `references/gmail-search-syntax.md` — Gmail 搜索运算符（is:unread、from:、newer_than: 等）
- `references/daily-brief.md` — 每日/晨间简报流程：日程 + 冲突 + 会议准备 + 来自 Gmail 与 Calendar 的紧急邮件。当用户要求晨间简报、会议准备，或“我的日历上有什么、哪些邮件需要处理”时加载它。

## 脚本

- `scripts/setup.py` — OAuth2 初始化（运行一次以完成授权）
- `scripts/google_api.py` — 兼容性封装 CLI。它在可用时优先使用 `gws` 执行操作，同时保留 Hermes 现有的 JSON 输出契约。

## 首次设置

该设置过程完全非交互——由你逐步驱动它，使其在 CLI、Telegram、Discord 或任何平台上都能工作。

请使用 Hermes 环境的 Python 运行初始化脚本，而不是无关的系统 Python。`--install-deps` 会通过 PM 同步 Hermes 声明的 Google extra；同步之后，重启 Hermes 并重新运行 OAuth 命令。如果无法导入 Hermes，请先使用 `hermes setup`，而不要用 pip 安装包。

先定义一个简写：

```bash
GSETUP="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/setup.py"
```

### 第 0 步：检查是否已完成设置

```bash
$GSETUP --check
```

如果它输出 `AUTHENTICATED`，跳到「用法」——设置已经完成。

### 第 1 步：分流——询问用户需要什么

在开始 OAuth 设置之前，向用户询问两个问题：

**问题 1：“你需要哪些 Google 服务？只需邮箱，还是也需要 Calendar/Drive/Sheets/Docs？”**

- **仅邮箱** → 他们完全不需要本技能。改用 `himalaya` 技能——它配合 Gmail 应用专用密码（Settings → Security → App Passwords）即可工作，2 分钟即可设置完成。无需 Google Cloud 项目。加载 himalaya 技能并遵循其设置说明。

- **邮箱 + Calendar** → 继续使用本技能，但在授权时使用 `--services email,calendar`，这样同意屏幕只请求他们实际需要的范围。

- **仅 Calendar/Drive/Sheets/Docs** → 继续使用本技能，并使用更窄的 `--services` 集合，例如 `calendar,drive,sheets,docs`。

- **完整 Workspace 访问权** → 继续使用本技能，并使用默认的 `all` 服务集合。

**问题 2：“你的 Google 账号是否使用高级保护（登录需要硬件安全密钥）？如果不确定，那大概没有使用——这是你必须显式加入的功能。”**

- **否 / 不确定** → 正常设置。继续下方步骤。
- **是** → 必须由他们的 Workspace 管理员把该 OAuth 客户端 ID 加入组织的允许应用列表，第 4 步才能生效。请提前告知他们。

### 第 2 步：创建 OAuth 凭据（一次性，约 5 分钟）

告知用户：

> 你需要一个 Google Cloud OAuth 客户端。这是一次性设置：
>
> 1. 创建或选择一个项目：
>    https://console.cloud.google.com/projectselector2/home/dashboard
> 2. 在 API Library 中启用所需的 API：
>    https://console.cloud.google.com/apis/library
>    启用：Gmail API、Google Calendar API、Google Drive API、
>    Google Sheets API、Google Docs API、People API
> 3. 在此创建 OAuth 客户端：
>    https://console.cloud.google.com/apis/credentials
>    Credentials → Create Credentials → OAuth 2.0 Client ID
> 4. 应用类型：“Desktop app” → Create
> 5. 如果该应用仍处于 Testing 状态，在此把用户的 Google 账号添加为测试用户：
>    https://console.cloud.google.com/auth/audience
>    Audience → Test users → Add users
> 6. 下载该 JSON 文件并告诉我文件路径
>
> Hermes CLI 重要提示：如果文件路径以 `/` 开头，不要在 CLI 中仅把裸路径作为独立消息发送，因为它可能被误认为斜杠命令。请改为放在一句话中发送，例如：
> `The JSON file path is: ~/Downloads/client_secret_....json`

一旦他们提供了路径：

```bash
$GSETUP --client-secret /path/to/client_secret.json
```

如果他们粘贴的是原始的 client ID / client secret 值而不是文件路径，请自己为他们写一个合法的 Desktop OAuth JSON 文件，保存在明确的位置（例如 `~/Downloads/hermes-google-client-secret.json`），然后针对该文件运行 `--client-secret`。

### 第 3 步：获取授权 URL

使用第 1 步选定的服务集合。示例：

```bash
$GSETUP --auth-url --services email,calendar --format json
$GSETUP --auth-url --services calendar,drive,sheets,docs --format json
$GSETUP --auth-url --services all --format json
```

这会返回包含 `auth_url` 字段的 JSON，同时把该确切 URL 保存到 `~/.hermes/google_oauth_last_url.txt`。

本步骤的智能体规则：
- 提取 `auth_url` 字段，并把该确切 URL 作为单行发送给用户。
- 告知用户浏览器在批准后很可能在 `http://localhost:1` 上失败，这是预期行为。
- 告知他们复制浏览器地址栏中重定向后的完整 URL。
- 如果用户遇到 `Error 403: access_denied`，直接把他们送到 `https://console.cloud.google.com/auth/audience`，把自己添加为测试用户。

### 第 4 步：交换授权码

用户会粘贴回类似 `http://localhost:1/?code=4/0A...&scope=...` 的 URL，或者只粘贴授权码字符串。两者都可以。`--auth-url` 步骤会在本地保存一个临时的待处理 OAuth 会话，以便 `--auth-code` 稍后完成 PKCE 交换，即使在无头系统上也能完成：

```bash
$GSETUP --auth-code "THE_URL_OR_CODE_THE_USER_PASTED" --format json
```

如果 `--auth-code` 因授权码过期、已被使用或来自较旧的浏览器标签页而失败，它现在会返回一个新的 `fresh_auth_url`。在这种情况下，立即把新 URL 发送给用户，并让他们只用最新的浏览器重定向重试。

### 第 5 步：验证

```bash
$GSETUP --check
```

应输出 `AUTHENTICATED`。设置完成——此后令牌会自动刷新。

### 说明

- 令牌存储在 `~/.hermes/google_token.json`，并自动刷新。
- 待处理的 OAuth 会话状态/验证器临时存储在 `~/.hermes/google_oauth_pending.json`，直到交换完成。
- 如果已安装 `gws`，`google_api.py` 会让它指向同一个 `~/.hermes/google_token.json` 凭据文件。用户无需运行单独的 `gws auth login` 流程。
- 撤销：`$GSETUP --revoke`

## 用法

所有命令都通过 API 脚本执行。设置 `GAPI` 作为简写：

```bash
GAPI="python ${HERMES_HOME:-$HOME/.hermes}/skills/productivity/google-workspace/scripts/google_api.py"
```

### Gmail

```bash
# Search (returns JSON array with id, from, subject, date, snippet)
$GAPI gmail search "is:unread" --max 10
$GAPI gmail search "from:boss@company.com newer_than:1d"
$GAPI gmail search "has:attachment filename:pdf newer_than:7d"

# Read full message (returns JSON with body text)
$GAPI gmail get MESSAGE_ID

# Send
$GAPI gmail send --to user@example.com --subject "Hello" --body "Message text"
$GAPI gmail send --to user@example.com --subject "Report" --body "<h1>Q4</h1><p>Details...</p>" --html
$GAPI gmail send --to user@example.com --subject "Hello" --from '"Research Agent" <user@example.com>' --body "Message text"

# Reply (automatically threads and sets In-Reply-To)
$GAPI gmail reply MESSAGE_ID --body "Thanks, that works for me."
$GAPI gmail reply MESSAGE_ID --from '"Support Bot" <user@example.com>' --body "Thanks"

# Labels
$GAPI gmail labels
$GAPI gmail modify MESSAGE_ID --add-labels LABEL_ID
$GAPI gmail modify MESSAGE_ID --remove-labels UNREAD
```

### Calendar

```bash
# List events (defaults to next 7 days)
$GAPI calendar list
$GAPI calendar list --start 2026-03-01T00:00:00Z --end 2026-03-07T23:59:59Z

# Create event (ISO 8601 with timezone required)
$GAPI calendar create --summary "Team Standup" --start 2026-03-01T10:00:00-06:00 --end 2026-03-01T10:30:00-06:00
$GAPI calendar create --summary "Lunch" --start 2026-03-01T12:00:00Z --end 2026-03-01T13:00:00Z --location "Cafe"
$GAPI calendar create --summary "Review" --start 2026-03-01T14:00:00Z --end 2026-03-01T15:00:00Z --attendees "alice@co.com,bob@co.com"

# Delete event
$GAPI calendar delete EVENT_ID
```

### Drive

```bash
# Search existing files
$GAPI drive search "quarterly report" --max 10
$GAPI drive search "mimeType='application/pdf'" --raw-query --max 5

# Get metadata for a single file
$GAPI drive get FILE_ID

# Upload a local file (auto-detects MIME type)
$GAPI drive upload /path/to/report.pdf
$GAPI drive upload /path/to/image.png --name "Logo.png" --parent FOLDER_ID

# Download (binary files download as-is; Google-native files export to a
# sensible default — Docs→pdf, Sheets→csv, Slides→pdf, Drawings→png)
$GAPI drive download FILE_ID
$GAPI drive download DOC_ID --output ~/doc.pdf
$GAPI drive download DOC_ID --export-mime text/plain --output ~/doc.txt

# Create a folder
$GAPI drive create-folder "Reports"
$GAPI drive create-folder "Q4" --parent FOLDER_ID

# Share
$GAPI drive share FILE_ID --email alice@example.com --role reader
$GAPI drive share FILE_ID --email alice@example.com --role writer --notify
$GAPI drive share FILE_ID --type anyone --role reader        # anyone with link
$GAPI drive share FILE_ID --type domain --domain example.com --role reader

# Delete — defaults to trash (reversible). Use --permanent to skip the trash.
$GAPI drive delete FILE_ID
$GAPI drive delete FILE_ID --permanent
```

### Contacts

```bash
$GAPI contacts list --max 20
```

### Sheets

```bash
# Create a new spreadsheet
$GAPI sheets create --title "Q4 Budget"
$GAPI sheets create --title "Inventory" --sheet-name "Stock"

# Read
$GAPI sheets get SHEET_ID "Sheet1!A1:D10"

# Write
$GAPI sheets update SHEET_ID "Sheet1!A1:B2" --values '[["Name","Score"],["Alice","95"]]'

# Append rows
$GAPI sheets append SHEET_ID "Sheet1!A:C" --values '[["new","row","data"]]'
```

### Docs

```bash
# Read (a tabbed Doc returns a "tabs" array; single-tab and legacy Docs also return "body")
$GAPI docs get DOC_ID
$GAPI docs get DOC_ID --tab TAB_ID     # read one tab of a tabbed Doc

# Create a new Doc (optionally seeded with body text)
$GAPI docs create --title "Meeting Notes"
$GAPI docs create --title "Draft" --body "First paragraph..."

# Append text to the end of an existing Doc
$GAPI docs append DOC_ID --text "Additional content to append"
$GAPI docs append DOC_ID --tab TAB_ID --text "..."   # --tab required when the Doc has multiple tabs
```

## 输出格式

所有命令都返回 JSON。用 `jq` 解析或直接读取。关键字段：

- **Gmail search**: `[{id, threadId, from, to, subject, date, snippet, labels}]`
- **Gmail get**: `{id, threadId, from, to, subject, date, labels, body}`
- **Gmail send/reply**: `{status: "sent", id, threadId}`
- **Calendar list**: `[{id, summary, start, end, location, description, htmlLink}]`
- **Calendar create**: `{status: "created", id, summary, htmlLink}`
- **Drive search**: `[{id, name, mimeType, modifiedTime, webViewLink}]`
- **Drive get**: `{id, name, mimeType, modifiedTime, size, webViewLink, parents, owners}`
- **Drive upload**: `{status: "uploaded", id, name, mimeType, webViewLink}`
- **Drive download**: `{status: "downloaded", id, name, path, mimeType}`
- **Drive create-folder**: `{status: "created", id, name, webViewLink}`
- **Drive share**: `{status: "shared", permissionId, fileId, role, type}`
- **Drive delete**: `{status: "trashed" | "deleted", fileId, permanent}`
- **Contacts list**: `[{name, emails: [...], phones: [...]}]`
- **Sheets get**: `[[cell, cell, ...], ...]`
- **Sheets create**: `{status: "created", spreadsheetId, title, spreadsheetUrl}`
- **Docs create**: `{status: "created", documentId, title, url}`
- **Docs append**: `{status: "appended", documentId, inserted_at, characters}`

## 规则

1. **未先与用户确认，绝不发送邮件、创建或删除日历事件、删除 Drive 文件、共享文件，或修改 Docs/Sheets。** 展示将要做什么（收件人、文件 ID、内容、共享角色）并请求批准。对于 `drive delete`，优先使用默认的回收站（可逆）而非 `--permanent`。
2. **首次使用前检查授权** — 运行 `setup.py --check`。如果失败，引导用户完成设置。
3. **复杂查询使用 Gmail 搜索语法参考** — 通过 `skill_view("google-workspace", file_path="references/gmail-search-syntax.md")` 加载它。
4. **日历时间必须包含时区** — 始终使用带偏移量的 ISO 8601（例如 `2026-03-01T10:00:00-06:00`）或 UTC（`Z`）。
5. **遵守速率限制** — 避免快速连续的 API 调用。尽可能批量读取。

## 故障排查

| 问题 | 修复方法 |
|---------|-----|
| `NOT_AUTHENTICATED` | 运行上方设置的第 2-5 步 |
| `REFRESH_FAILED` | 令牌已被撤销或过期——重做第 3-5 步 |
| `HttpError 403: Insufficient Permission` | 缺少 API 范围——执行 `$GSETUP --revoke` 后重做第 3-5 步 |
| `AUTHENTICATED (partial)` 或 “Token missing scopes” | 新的写入能力（Drive 写入/删除、Docs 创建/编辑）需要重新授权。执行 `$GSETUP --revoke` 后重做第 3-5 步以授予升级后的范围。 |
| `HttpError 403: Access Not Configured` | API 未启用——用户需要在 Google Cloud 控制台中启用它 |
| `ModuleNotFoundError` | 运行 `$GSETUP --install-deps` |
| 高级保护阻止授权 | Workspace 管理员必须把该 OAuth 客户端 ID 加入允许列表 |

## 撤销访问

```bash
$GSETUP --revoke
```
