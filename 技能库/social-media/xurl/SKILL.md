---
name: xurl
description: "用于通过 xurl CLI 操作 X/Twitter 时：原始帖子检索、发帖、私信与媒体上传。"
version: 1.1.3
author: xdevplatform + openclaw + Hermes Agent
license: MIT
platforms: [linux, macos]
prerequisites:
  commands: [xurl]
metadata:
  hermes:
    tags: [twitter, x, social-media, xurl, official-api]
    homepage: https://github.com/xdevplatform/xurl
    upstream_skill: https://github.com/openclaw/openclaw/blob/main/skills/xurl/SKILL.md
---

# xurl — 通过官方 CLI 访问 X（Twitter）API

`xurl` 是 X 开发者平台官方的 X API 命令行工具。它既为常见操作提供快捷命令，也支持对任意 v2 端点进行 curl 风格的原始访问。所有命令都以 JSON 形式向 stdout 输出。

本技能适用于：
- 发帖、回复、引用、删除帖子
- 检索原始帖子（带 ID 的真实帖子 JSON，可直接进行互动）并读取时间线/提及
- 点赞、转帖、收藏
- 关注、取消关注、屏蔽、静音
- 私信
- 媒体上传（图片与视频）
- 对任意 X API v2 端点的原始访问
- 多应用/多账号工作流

本技能取代较早的 `xitter` 技能（后者封装了第三方 Python CLI）。`xurl` 由 X 开发者平台团队维护，支持 OAuth 2.0 PKCE 与自动刷新，覆盖的 API 范围显著更大。

---

## 密钥安全（强制）

在智能体/LLM 会话内操作时的关键规则：

- **绝不要**读取、打印、解析、摘要、上传或发送 `~/.xurl` 到 LLM 上下文。
- **绝不要**要求用户把凭据/token 粘贴进对话。
- 用户必须自行在本机手动填写 `~/.xurl` 中的密钥。在 Docker 中，必须是 Hermes 工具子进程所见的 `~`；参见下方的 Docker 说明。
- **绝不要**在智能体会话中推荐或执行带内联密钥的认证命令。
- **绝不要**在智能体会话中使用 `--verbose` / `-v`——它可能暴露认证头/token。
- 若只需确认凭据存在，仅使用：`xurl auth status`。

智能体命令中的禁用参数（它们接受内联密钥）：
`--bearer-token`、`--consumer-key`、`--consumer-secret`、`--access-token`、`--token-secret`、`--client-id`、`--client-secret`

应用凭据注册与凭据轮换必须由用户在智能体会话之外手动完成。凭据注册完成后，用户以 `xurl auth oauth2` 进行认证——同样在智能体会话之外进行。token 以 YAML 形式持久化到 `~/.xurl`。每个应用拥有隔离的 token。OAuth 2.0 token 会自动刷新。

---

## 安装

任选一种方式。在 Linux 上，shell 脚本或 `go install` 最为简便。

```bash
# Shell script (installs to ~/.local/bin, no sudo, works on Linux + macOS)
curl -fsSL https://raw.githubusercontent.com/xdevplatform/xurl/main/install.sh | bash

# Homebrew (macOS)
brew install --cask xdevplatform/tap/xurl

# npm
npm install -g @xdevplatform/xurl

# Go
go install github.com/xdevplatform/xurl@latest
```

验证：

```bash
xurl --help
xurl auth status
```

如果 `xurl` 已安装，但 `auth status` 显示没有应用或 token，则用户需要手动完成认证——参见下一节。

---

## 一次性用户设置（由用户在智能体之外运行）

这些步骤必须由用户直接执行，而不得由智能体执行，因为它们涉及粘贴密钥。请把用户引导到这一代码块；不要替用户执行。

1. 在 https://developer.x.com/en/portal/dashboard 创建或打开一个应用
2. 将重定向 URI 设置为 `http://localhost:8080/callback`
3. 复制该应用的 Client ID 与 Client Secret
4. 在本地注册该应用（由用户运行）：
   ```bash
   xurl auth apps add my-app --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET
   ```
5. 进行认证（指定 `--app` 以将 token 绑定到你的应用）：
   ```bash
   xurl auth oauth2 --app my-app
   ```
   （此命令会打开浏览器以走 OAuth 2.0 PKCE 流程。）

   如果 X 在 OAuth 完成后的 `/2/users/me` 查询中返回 `UsernameNotFound` 错误或 403，请显式传入你的用户名（xurl v1.1.0+）：
   ```bash
   xurl auth oauth2 --app my-app YOUR_USERNAME
   ```
   这会将 token 绑定到你的用户名，并跳过出错的 `/2/users/me` 调用。
6. 将该应用设为默认，使所有命令都使用它：
   ```bash
   xurl auth default my-app
   ```
7. 验证：
   ```bash
   xurl auth status
   xurl whoami
   ```

完成上述步骤后，智能体即可使用下方任意命令，无需再做配置。OAuth 2.0 token 会自动刷新。

> **常见陷阱：** 如果在 `xurl auth oauth2` 中省略 `--app my-app`，OAuth token 会被保存到内置的 `default` 应用配置中——该配置没有 client-id 与 client-secret。此时即使 OAuth 流程看起来成功，命令也会因认证错误而失败。遇到该情况，重新运行 `xurl auth oauth2 --app my-app` 与 `xurl auth default my-app`。

> **Docker HOME 陷阱：** 在官方 Hermes Docker 布局中，`/opt/data` 是 `HERMES_HOME`，但 Hermes 工具子进程使用 `/opt/data/home` 作为 `HOME`。这意味着对 Hermes 运行的 `xurl` 命令而言，`~/.xurl` 解析为 `/opt/data/home/.xurl`，而不是 `/opt/data/.xurl`。请以相同的 HOME 运行用户设置：
> ```bash
> HOME=/opt/data/home xurl auth apps add my-app --client-id YOUR_CLIENT_ID --client-secret YOUR_CLIENT_SECRET
> HOME=/opt/data/home xurl auth oauth2 --app my-app YOUR_USERNAME
> HOME=/opt/data/home xurl auth default my-app YOUR_USERNAME
> HOME=/opt/data/home xurl auth status
> ```
> 如果 `HOME=/opt/data xurl auth status` 成功，但 `HOME=/opt/data/home xurl auth status` 显示没有应用或 token，则 Hermes 工具调用将看不到这些凭据。

---

## 快速参考

| 操作 | 命令 |
| --- | --- |
| 发帖 | `xurl post "Hello world!"` |
| 回复 | `xurl reply POST_ID "Nice post!"` |
| 引用 | `xurl quote POST_ID "My take"` |
| 删除帖子 | `xurl delete POST_ID` |
| 读取帖子 | `xurl read POST_ID` |
| 检索帖子 | `xurl search "QUERY" -n 10` |
| 当前身份 | `xurl whoami` |
| 查询用户 | `xurl user @handle` |
| 首页时间线 | `xurl timeline -n 20` |
| 提及 | `xurl mentions -n 10` |
| 点赞 / 取消点赞 | `xurl like POST_ID` / `xurl unlike POST_ID` |
| 转帖 / 撤销转帖 | `xurl repost POST_ID` / `xurl unrepost POST_ID` |
| 收藏 / 移除收藏 | `xurl bookmark POST_ID` / `xurl unbookmark POST_ID` |
| 列出收藏 / 点赞 | `xurl bookmarks -n 10` / `xurl likes -n 10` |
| 关注 / 取消关注 | `xurl follow @handle` / `xurl unfollow @handle` |
| 关注中 / 关注者 | `xurl following -n 20` / `xurl followers -n 20` |
| 屏蔽 / 取消屏蔽 | `xurl block @handle` / `xurl unblock @handle` |
| 静音 / 取消静音 | `xurl mute @handle` / `xurl unmute @handle` |
| 发送私信 | `xurl dm @handle "message"` |
| 列出私信 | `xurl dms -n 10` |
| 上传媒体 | `xurl media upload path/to/file.mp4` |
| 媒体状态 | `xurl media status MEDIA_ID` |
| 列出应用 | `xurl auth apps list` |
| 移除应用 | `xurl auth apps remove NAME` |
| 设置默认应用 | `xurl auth default APP_NAME [USERNAME]` |
| 单次指定应用 | `xurl --app NAME /2/users/me` |
| 认证状态 | `xurl auth status` |

说明：
- `POST_ID` 也接受完整 URL（例如 `https://x.com/user/status/1234567890`）——xurl 会自动提取 ID。
- 用户名带或不带前缀 `@` 均可。

---

## 命令详解

### 发帖

```bash
xurl post "Hello world!"
xurl post "Check this out" --media-id MEDIA_ID
xurl post "Thread pics" --media-id 111 --media-id 222

xurl reply 1234567890 "Great point!"
xurl reply https://x.com/user/status/1234567890 "Agreed!"
xurl reply 1234567890 "Look at this" --media-id MEDIA_ID

xurl quote 1234567890 "Adding my thoughts"
xurl delete 1234567890
```

### 读取与检索

`xurl search` 以你已认证的账号身份查询 X 索引，并返回原始帖子对象——ID、作者、完整正文——因此结果可以被立即互动（回复、点赞、转帖、引用）。当你需要的是真实帖子而非关于某主题的摘要式回答时，使用它。

```bash
xurl read 1234567890
xurl read https://x.com/user/status/1234567890

xurl search "golang"
xurl search "from:elonmusk" -n 20
xurl search "#buildinpublic lang:en" -n 15
```

对于 X Articles，请使用原始 API 模式，而不要使用 `read` 快捷命令。`xurl read`
期望给定的是帖子 ID 或帖子 URL；
不要在 `/2/tweets/...` 端点前放置 `read`。
请求 `article` 这个 tweet 字段，并从 JSON 响应中取出 `data.article.plain_text`：

```bash
xurl --app APP_NAME '/2/tweets/2057909493250539891?expansions=author_id,attachments.media_keys,referenced_tweets.id&tweet.fields=created_at,lang,public_metrics,context_annotations,entities,possibly_sensitive,conversation_id,in_reply_to_user_id,referenced_tweets,article'
```

### 用户、时间线、提及

```bash
xurl whoami
xurl user elonmusk
xurl user @XDevelopers

xurl timeline -n 25
xurl mentions -n 20
```

### 互动

```bash
xurl like 1234567890
xurl unlike 1234567890

xurl repost 1234567890
xurl unrepost 1234567890

xurl bookmark 1234567890
xurl unbookmark 1234567890

xurl bookmarks -n 20
xurl likes -n 20
```

### 社交图谱

```bash
xurl follow @XDevelopers
xurl unfollow @XDevelopers

xurl following -n 50
xurl followers -n 50

# Another user's graph
xurl following --of elonmusk -n 20
xurl followers --of elonmusk -n 20

xurl block @spammer
xurl unblock @spammer
xurl mute @annoying
xurl unmute @annoying
```

### 私信

```bash
xurl dm @someuser "Hey, saw your post!"
xurl dms -n 25
```

### 媒体上传

```bash
# Auto-detect type
xurl media upload photo.jpg
xurl media upload video.mp4

# Explicit type/category
xurl media upload --media-type image/jpeg --category tweet_image photo.jpg

# Videos need server-side processing — check status (or poll)
xurl media status MEDIA_ID
xurl media status --wait MEDIA_ID

# Full workflow
xurl media upload meme.png                  # returns media id
xurl post "lol" --media-id MEDIA_ID
```

---

## 原始 API 访问

快捷命令覆盖常见操作。对于其他任何用途，请对任意 X API v2 端点使用 curl 风格的原始模式：

```bash
# GET
xurl /2/users/me

# POST with JSON body
xurl -X POST /2/tweets -d '{"text":"Hello world!"}'

# DELETE / PUT / PATCH
xurl -X DELETE /2/tweets/1234567890

# Custom headers
xurl -H "Content-Type: application/json" /2/some/endpoint

# Force streaming
xurl -s /2/tweets/search/stream

# Full URLs also work
xurl https://api.x.com/2/users/me
```

---

## 全局参数

| 参数 | 简写 | 说明 |
| --- | --- | --- |
| `--app` | | 使用某个已注册的指定应用（覆盖默认应用） |
| `--auth` | | 强制指定认证类型：`oauth1`、`oauth2` 或 `app` |
| `--username` | `-u` | 使用哪个 OAuth2 账号（存在多个时） |
| `--verbose` | `-v` | **智能体会话中禁用**——会泄露认证头 |
| `--trace` | `-t` | 添加 `X-B3-Flags: 1` 追踪头 |

---

## 流式访问

流式端点会被自动识别。已知的端点包括：

- `/2/tweets/search/stream`
- `/2/tweets/sample/stream`
- `/2/tweets/sample10/stream`

在任意端点上用 `-s` 强制使用流式模式。

---

## 输出格式

所有命令都以 JSON 形式向 stdout 输出。结构对应 X API v2：

```json
{ "data": { "id": "1234567890", "text": "Hello world!" } }
```

错误同样为 JSON：

```json
{ "errors": [ { "message": "Not authorized", "code": 403 } ] }
```

---

## 常见工作流

### 发带图片的帖子
```bash
xurl media upload photo.jpg
xurl post "Check out this photo!" --media-id MEDIA_ID
```

### 回复某个对话
```bash
xurl read https://x.com/user/status/1234567890
xurl reply 1234567890 "Here are my thoughts..."
```

### 检索并互动
```bash
xurl search "topic of interest" -n 10
xurl like POST_ID_FROM_RESULTS
xurl reply POST_ID_FROM_RESULTS "Great point!"
```

### 查看自己的活动
```bash
xurl whoami
xurl mentions -n 20
xurl timeline -n 20
```

### 多应用（凭据已手动预配置）
```bash
xurl auth default prod alice               # prod app, alice user
xurl --app staging /2/users/me             # one-off against staging
```

---

## 错误处理

- 任何错误都会产生非零退出码。
- API 错误仍会以 JSON 形式打印到 stdout，因此可以解析。
- 认证错误 → 让用户在智能体会话之外重新运行 `xurl auth oauth2`。
- 需要调用者用户 ID 的命令（点赞、转帖、收藏、关注等）会通过 `/2/users/me` 自动获取该 ID。此处的认证失败会表现为认证错误。

---

## 智能体工作流

1. 验证前置条件：`xurl --help` 与 `xurl auth status`。
2. 在使用 `xurl search` 之前，先确认意图。当任务需要真实的帖子对象、已认证账号的上下文，或需要为某个 X 写操作铺路时，就应使用它——当用户想要能够互动的帖子、而不仅仅是关于某主题的摘要时，它是合适的接口。
3. **检查默认应用是否具备凭据。** 解析 `auth status` 的输出。默认应用以 `▸` 标记。如果默认应用显示 `oauth2: (none)`，但另一个应用拥有有效的 oauth2 用户，则告知用户运行 `xurl auth default <that-app>` 来修复。这是最常见的配置错误——用户添加了一个自定义名称的应用，却从未将其设为默认，于是 xurl 一直尝试那个空的 `default` 配置。
4. 如果认证完全缺失，停止操作并把用户引导到“一次性用户设置”一节——不要尝试自行注册应用或传入密钥。
5. 以一次低成本读取开始（`xurl whoami`、`xurl user @handle`、`xurl search ... -n 3`），以确认可达性。
6. 在任何写操作（发帖、回复、点赞、转帖、私信、关注、屏蔽、删除）之前，确认目标帖子/用户以及用户的意图。
7. 只有 `xurl` 命令的输出（或原始 X API 响应）才能证明某个改变状态的 X 操作已发生。绝不要依据任何其他来源——检索结果、摘要或先前上下文——报告写操作已完成。
8. 直接使用 JSON 输出——每个响应本身已是结构化的。
9. 绝不要把 `~/.xurl` 的内容粘贴回对话中。

---

## 故障排查

| 症状 | 原因 | 修复 |
| --- | --- | --- |
| OAuth 流程成功后仍出现认证错误 | token 被保存到 `default` 应用（无 client-id/secret），而非你命名的应用 | 先运行 `xurl auth oauth2 --app my-app`，再运行 `xurl auth default my-app` |
| OAuth 过程中出现 `unauthorized_client` | 应用类型在 X 控制面板中被设为 “Native App” | 在 User Authentication Settings 中改为 “Web app, automated app or bot” |
| OAuth 之后立即在 `/2/users/me` 上出现 `UsernameNotFound` 或 403 | X 无法从 `/2/users/me` 稳定返回用户名 | 重新运行 `xurl auth oauth2 --app my-app YOUR_USERNAME`（xurl v1.1.0+）以显式传入用户名 |
| 每个请求都返回 401 | token 已过期或默认应用不对 | 检查 `xurl auth status`——确认 `▸` 指向拥有 oauth2 token 的应用 |
| `client-forbidden` / `client-not-enrolled` | X 平台入驻/套餐问题 | 控制面板 → Apps → Manage → 迁移到 “Pay-per-use” 套餐 → Production 环境 |
| `CreditsDepleted` | X API 余额为 $0 | 在 Developer Console → Billing 购买额度（最低 $5） |
| 图片上传时出现 `media processing failed` | 默认类别为 `amplify_video` | 加上 `--category tweet_image --media-type image/png` |
| X 控制面板中出现两个 “Client Secret” 值 | UI 缺陷——第一个实际上是 Client ID | 在 “Keys and tokens” 页面确认；ID 以 `MTpjaQ` 结尾 |

---

## 附注

- **速率限制：**X 按端点施加速率限制。出现 429 意味着等待后重试。写端点（post、reply、like、repost）的限制比读端点更严格。
- **权限范围（Scopes）：**OAuth 2.0 token 使用较宽的范围。某个具体操作出现 403 通常意味着 token 缺少某个 scope——让用户重新运行 `xurl auth oauth2`。
- **token 刷新：**OAuth 2.0 token 会自动刷新。无需操作。
- **多应用：**每个应用拥有隔离的凭据/token。用 `xurl auth default` 或 `--app` 切换。
- **单应用多账号：**用 `-u / --username` 选择，或用 `xurl auth default APP USER` 设置默认账号。
- **token 存储：**`~/.xurl` 是 YAML 文件。在 Docker 中，使用 Hermes 子进程的 HOME（官方镜像中为 `/opt/data/home`），以便 token 落在 `/opt/data/home/.xurl`。绝不要读取该文件或把它发送到 LLM 上下文。
- **成本：**X API 访问在具有实际使用量时通常为付费。许多失败属于套餐/权限问题，而非代码问题。

---

## 归属

- 上游 CLI：https://github.com/xdevplatform/xurl（X 开发者平台团队，Chris Park 等）
- 上游智能体技能：https://github.com/openclaw/openclaw/blob/main/skills/xurl/SKILL.md
- Hermes 适配：按 Hermes 技能约定重新排版；安全护栏逐字保留。
