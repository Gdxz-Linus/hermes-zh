# Webhook 订阅（Webhook Subscriptions）

创建动态 webhook 订阅，让外部服务（GitHub、GitLab、Stripe、CI/CD、IoT 传感器、监控工具）通过向某个 URL POST 事件来触发 Hermes 智能体运行。

## 初始配置（必须先做）

在创建订阅之前，必须先启用 webhook 平台。用以下命令检查：
```bash
hermes webhook list
```

若输出 “Webhook platform is not enabled”，则进行配置：

### 方案 1：配置向导
```bash
hermes gateway setup
```
按提示启用 webhook、设置端口并设置全局 HMAC 密钥。

### 方案 2：手动配置
添加到 `~/.hermes/config.yaml`：
```yaml
platforms:
  webhook:
    enabled: true
    extra:
      port: 8644
      secret: "your-webhook-secret-here"
```

省略 `host` 会使用双栈默认值，同时监听 IPv4 与 IPv6。仅当你确实想限制绑定地址时才设置具体地址。

### 方案 3：环境变量
添加到 `${HERMES_HOME:-~/.hermes}/.env`：
```bash
WEBHOOK_ENABLED=true
WEBHOOK_PORT=8644
WEBHOOK_SECRET=your-webhook-secret-here
```

配置完成后，启动（或重启）gateway：
```bash
hermes gateway run
# Or if using systemd:
systemctl --user restart hermes-gateway
```

验证它正在运行：
```bash
curl http://localhost:8644/health
```

## 命令

所有管理操作均通过 `hermes webhook` CLI 命令完成：

### 创建订阅
```bash
hermes webhook subscribe <name> \
  --prompt "Prompt template with {payload.fields}" \
  --events "event1,event2" \
  --description "What this does" \
  --skills "skill1,skill2" \
  --deliver telegram \
  --deliver-chat-id "12345" \
  --secret "optional-custom-secret" \
  --signature generic
```

`--signature` 固定该路由接受的签名方案：`generic`（新路由的默认值；`X-Webhook-Signature-V2` + `X-Webhook-Timestamp` 或 Standard Webhooks）、`github`、`gitlab` 或 `linear`。GitHub、GitLab 与 Linear 发送方需要其对应的提供商取值，否则每次投递都会以 404 被拒绝（与未知路由相同的响应）。

返回 webhook URL 与一个掩码后的 HMAC 密钥（完整值位于 Hermes 主目录下的 `webhook_subscriptions.json` 中）。用户在其服务中配置向该 URL POST。

### 在智能体运行之前过滤或转换负载

有两种机制可收窄宽泛的事件流（例如 Todoist/GitHub 在每次更新时都会触发），使只有相关的负载才能唤醒智能体：

- **声明式 `filters`**（仅 config.yaml 路由）：针对负载字段、事件类型或请求头的条件列表——运算符有 `equals`、`not_equals`、`contains`、`exists`、`missing`、`in`、`in_file`、`regex`，并可用 `all`/`any`/`not` 分组。不匹配的事件以 HTTP 200 被忽略。
- **路由脚本**（subscribe 上的 `--script`，或配置路由上的 `script:`）：位于 `~/.hermes/scripts/` 下的脚本通过 stdin 以 JSON 接收负载。stdout 的 JSON 会在提示模板化之前替换负载；空 stdout、`[SILENT]` 或非零退出即忽略该 webhook。`.sh`/`.bash` 用 bash 运行，其余用 Python 运行。脚本不能位于 `~/.hermes/scripts/` 之外（路径穿越会被阻止）。

```bash
hermes webhook subscribe todoist-hermes \
  --prompt "Task changed: {payload.content}" \
  --script "todoist-hermes-label.py" \
  --deliver telegram --deliver-chat-id "12345"
```

完整过滤语法：https://hermesagent.com/docs/user-guide/messaging/webhooks#payload-filters

### 列出订阅
```bash
hermes webhook list
```

### 移除订阅
```bash
hermes webhook remove <name>
```

### 测试订阅
```bash
hermes webhook test <name>
hermes webhook test <name> --payload '{"key": "value"}'
```

## 提示模板

提示支持用 `{dot.notation}` 访问嵌套负载字段：

- `{issue.title}` —— GitHub issue 标题
- `{pull_request.user.login}` —— PR 作者
- `{data.object.amount}` —— Stripe 支付金额
- `{sensor.temperature}` —— IoT 传感器读数

若未指定提示，完整的 JSON 负载会被倾入智能体提示中。

## 常见模式

### GitHub：新 issue
```bash
hermes webhook subscribe github-issues \
  --events "issues" \
  --signature github \
  --prompt "New GitHub issue #{issue.number}: {issue.title}\n\nAction: {action}\nAuthor: {issue.user.login}\nBody:\n{issue.body}\n\nPlease triage this issue." \
  --deliver telegram \
  --deliver-chat-id "-100123456789"
```

然后在 GitHub 仓库 设置 → Webhooks → Add webhook 中：
- Payload URL：返回的 webhook_url
- Content type：application/json
- Secret：`~/.hermes/webhook_subscriptions.json` 中该路由的 `secret`（subscribe 会以掩码打印），或你用 `--secret` 传入的值
- Events："Issues"

### GitHub：PR 审查
```bash
hermes webhook subscribe github-prs \
  --events "pull_request" \
  --signature github \
  --prompt "PR #{pull_request.number} {action}: {pull_request.title}\nBy: {pull_request.user.login}\nBranch: {pull_request.head.ref}\n\n{pull_request.body}" \
  --skills "github-code-review" \
  --deliver github_comment
```

### Stripe：支付事件
```bash
hermes webhook subscribe stripe-payments \
  --events "payment_intent.succeeded,payment_intent.payment_failed" \
  --prompt "Payment {data.object.status}: {data.object.amount} cents from {data.object.receipt_email}" \
  --deliver telegram \
  --deliver-chat-id "-100123456789"
```

### CI/CD：构建通知
```bash
hermes webhook subscribe ci-builds \
  --events "pipeline" \
  --signature gitlab \
  --prompt "Build {object_attributes.status} on {project.name} branch {object_attributes.ref}\nCommit: {commit.message}" \
  --deliver discord \
  --deliver-chat-id "1234567890"
```

### 通用监控告警
```bash
hermes webhook subscribe alerts \
  --prompt "Alert: {alert.name}\nSeverity: {alert.severity}\nMessage: {alert.message}\n\nPlease investigate and suggest remediation." \
  --deliver origin
```

### 直接投递（不经过智能体，零 LLM 开销）

用于只需把通知推送到用户聊天的场景——不做推理，不走智能体循环——添加 `--deliver-only`。渲染后的 `--prompt` 模板即成为字面的消息正文，并被直接派发到目标适配器。

适用于：
- 外部服务推送通知（Supabase/Firebase webhooks → Telegram）
- 应原样转发的监控告警
- 智能体间 ping，即一个智能体向另一个智能体的用户告知某事
- 任何一次 LLM 往返纯属浪费的 webhook

```bash
hermes webhook subscribe antenna-matches \
  --deliver telegram \
  --deliver-chat-id "123456789" \
  --deliver-only \
  --prompt "🎉 New match: {match.user_name} matched with you!" \
  --description "Antenna match notifications"
```

投递成功时 POST 返回 `200 OK`，目标失败时返回 `502`——以便上游服务进行智能重试。HMAC 认证、速率限制与幂等性仍然生效。

要求 `--deliver` 是真实目标（telegram、discord、slack、github_comment 等）——`--deliver log` 会被拒绝，因为仅记录日志的直接投递没有意义。

### 让用户能回复某次投递

每个事件在各自独立的会话中运行，因此默认情况下目标聊天中的智能体没有该路由投递过什么的记录（“你指的是什么？”）。添加 `--mirror-to-session`，每条投递的消息还会以 `[Webhook delivery: <route>]` 加正文的形式写入该聊天的会话。默认关闭：正文会如同用户发送的一样进入对话（在 `--deliver-only` 路由上它是原始负载），因此仅对用户信任的来源使用。当该聊天尚无会话时跳过。

## 安全

- 每个订阅都会获得自动生成的 HMAC-SHA256 密钥（也可用 `--secret` 提供自己的）
- webhook 适配器对每个传入的 POST 校验签名
- config.yaml 中的静态路由不能被动态订阅覆盖
- 订阅持久化到 `~/.hermes/webhook_subscriptions.json`

## 工作原理

1. `hermes webhook subscribe` 写入 `~/.hermes/webhook_subscriptions.json`
2. webhook 适配器在每个传入请求时热重载该文件（受 mtime 门控，开销可忽略）
3. 当匹配某路由的 POST 到达时，适配器格式化提示并触发一次智能体运行
4. 智能体的响应被投递到配置的目标（Telegram、Discord、GitHub 评论等）

## 排查

若 webhook 不工作：

1. **gateway 在运行吗？** 用 `systemctl --user status hermes-gateway` 或 `ps aux | grep gateway` 检查
2. **webhook 服务器在监听吗？** `curl http://localhost:8644/health` 应返回 `{"status": "ok"}`
3. **检查 gateway 日志：** 在 `~/.hermes/logs/gateway.log` 中 `search_files` 查找 `webhook`（最旧的在前，每次 50 条：要找最新的，就用 `offset` 50、100、… 反复调用，直到某次调用返回少于 50 条），或用 `read_file` 读其最后一页
4. **签名不匹配？** 核对你的服务中的密钥与该路由在 `webhook_subscriptions.json` 中的 `secret`（或 `--secret` 传入的值）是否一致。GitHub 发送 `X-Hub-Signature-256`，GitLab 发送 `X-Gitlab-Token`。用 `--signature` 固定的路由会拒绝其他所有方案：用与发送方匹配的 `--signature` 重新运行 `subscribe`。
5. **防火墙/NAT？** webhook URL 必须能从该服务访问。本地开发时使用隧道（ngrok、cloudflared）。
6. **事件类型不对？** 检查 `--events` 过滤条件是否与服务发送的一致。用 `hermes webhook test <name>` 验证路由可正常工作。
