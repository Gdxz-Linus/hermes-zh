# Webhook 订阅（Webhook Subscriptions）

创建动态 Webhook 订阅，让外部服务（GitHub、GitLab、Stripe、CI/CD、IoT 传感器、
监控工具）通过向某个 URL POST 事件来触发 Hermes 智能体运行。

## 设置（Setup，必须先完成）

必须先启用 webhook 平台，才能创建订阅。用以下命令检查：
```bash
hermes webhook list
```

如果提示“Webhook platform is not enabled”，请进行设置：

### 选项 1：设置向导（Setup wizard）
```bash
hermes gateway setup
```
按提示启用 webhook、设置端口，并设置全局 HMAC 秘密。

### 选项 2：手动配置（Manual config）
添加到 `~/.hermes/config.yaml`：
```yaml
platforms:
  webhook:
    enabled: true
    extra:
      port: 8644
      secret: "your-webhook-secret-here"
```

省略 `host` 会使用双栈默认值，同时监听 IPv4 和 IPv6。仅当你确实想限制绑定地址
时，才设置具体地址。

### 选项 3：环境变量（Environment variables）
添加到 `${HERMES_HOME:-~/.hermes}/.env`：
```bash
WEBHOOK_ENABLED=true
WEBHOOK_PORT=8644
WEBHOOK_SECRET=your-webhook-secret-here
```

配置完成后，启动（或重启）网关：
```bash
hermes gateway run
# Or if using systemd:
systemctl --user restart hermes-gateway
```

验证其正在运行：
```bash
curl http://localhost:8644/health
```

## 命令（Commands）

所有管理操作都通过 `hermes webhook` CLI 命令完成：

### 创建订阅（Create a subscription）
```bash
hermes webhook subscribe <name> \
  --prompt "Prompt template with {payload.fields}" \
  --events "event1,event2" \
  --description "What this does" \
  --skills "skill1,skill2" \
  --deliver telegram \
  --deliver-chat-id "12345" \
  --secret "optional-custom-secret"
```

返回 webhook URL 和 HMAC 秘密。用户将其服务配置为向该 URL POST。

### 在智能体运行之前过滤或转换载荷

有两种机制可以收窄宽泛的事件流（例如 Todoist/GitHub 每次更新都会触发），让只有
相关的载荷才唤醒智能体：

- **声明式 `filters`**（仅限 config.yaml 路由）：针对载荷字段、事件类型或请求头
  的条件列表——操作符包括 `equals`、`not_equals`、`contains`、`exists`、
  `missing`、`in`、`in_file`、`regex`，并支持 `all`/`any`/`not` 分组。
  不匹配的事件会以 HTTP 200 忽略。
- **路由脚本**（订阅时用 `--script`，或在 config 路由中用 `script:`）：
  `~/.hermes/scripts/` 下的脚本会从 stdin 收到 JSON 载荷。JSON stdout 会在
  提示词模板化之前替换载荷；空 stdout、`[SILENT]` 或非零退出码会忽略该
  webhook。`.sh`/`.bash` 用 bash 运行，其他都用 Python。脚本不能位于
  `~/.hermes/scripts/` 之外（路径穿越会被阻止）。

```bash
hermes webhook subscribe todoist-hermes \
  --prompt "Task changed: {payload.content}" \
  --script "todoist-hermes-label.py" \
  --deliver telegram --deliver-chat-id "12345"
```

完整过滤器语法：https://hermes-agent.nousresearch.com/docs/user-guide/messaging/webhooks#payload-filters

### 列出订阅（List subscriptions）
```bash
hermes webhook list
```

### 移除订阅（Remove a subscription）
```bash
hermes webhook remove <name>
```

### 测试订阅（Test a subscription）
```bash
hermes webhook test <name>
hermes webhook test <name> --payload '{"key": "value"}'
```

## 提示词模板（Prompt Templates）

提示词支持 `{dot.notation}`，用于访问嵌套载荷字段：

- `{issue.title}`——GitHub issue 标题
- `{pull_request.user.login}`——PR 作者
- `{data.object.amount}`——Stripe 付款金额
- `{sensor.temperature}`——IoT 传感器读数

如果未指定提示词，完整的 JSON 载荷会被转储到智能体提示词中。

## 常见模式（Common Patterns）

### GitHub：新 issue（new issues）
```bash
hermes webhook subscribe github-issues \
  --events "issues" \
  --prompt "New GitHub issue #{issue.number}: {issue.title}\n\nAction: {action}\nAuthor: {issue.user.login}\nBody:\n{issue.body}\n\nPlease triage this issue." \
  --deliver telegram \
  --deliver-chat-id "-100123456789"
```

然后在 GitHub 仓库的 Settings → Webhooks → Add webhook 中：
- Payload URL：返回的 webhook_url
- Content type：application/json
- Secret：返回的 secret
- Events：“Issues”

### GitHub：PR 审阅（PR reviews）
```bash
hermes webhook subscribe github-prs \
  --events "pull_request" \
  --prompt "PR #{pull_request.number} {action}: {pull_request.title}\nBy: {pull_request.user.login}\nBranch: {pull_request.head.ref}\n\n{pull_request.body}" \
  --skills "github-code-review" \
  --deliver github_comment
```

### Stripe：支付事件（payment events）
```bash
hermes webhook subscribe stripe-payments \
  --events "payment_intent.succeeded,payment_intent.payment_failed" \
  --prompt "Payment {data.object.status}: {data.object.amount} cents from {data.object.receipt_email}" \
  --deliver telegram \
  --deliver-chat-id "-100123456789"
```

### CI/CD：构建通知（build notifications）
```bash
hermes webhook subscribe ci-builds \
  --events "pipeline" \
  --prompt "Build {object_attributes.status} on {project.name} branch {object_attributes.ref}\nCommit: {commit.message}" \
  --deliver discord \
  --deliver-chat-id "1234567890"
```

### 通用监控告警（Generic monitoring alert）
```bash
hermes webhook subscribe alerts \
  --prompt "Alert: {alert.name}\nSeverity: {alert.severity}\nMessage: {alert.message}\n\nPlease investigate and suggest remediation." \
  --deliver origin
```

### 直接投递（Direct delivery，无智能体、零 LLM 成本）

如果你只想把通知推送到用户聊天中——不进行推理、不经过智能体循环——请添加
`--deliver-only`。渲染后的 `--prompt` 模板会成为字面消息正文，并直接派发到
目标适配器。

适用于：
- 外部服务推送通知（Supabase/Firebase webhook → Telegram）
- 应原样转发的监控告警
- 智能体之间的 ping，即一个智能体告诉另一个智能体的用户某些信息
- 任何 LLM 往返纯属浪费的 webhook

```bash
hermes webhook subscribe antenna-matches \
  --deliver telegram \
  --deliver-chat-id "123456789" \
  --deliver-only \
  --prompt "🎉 New match: {match.user_name} matched with you!" \
  --description "Antenna match notifications"
```

成功投递时 POST 返回 `200 OK`，目标失败时返回 `502`——这样上游服务可以智能重试。
HMAC 认证、限流和幂等性仍然适用。

要求 `--deliver` 是真实目标（telegram、discord、slack、github_comment 等）——
`--deliver log` 会被拒绝，因为仅记录日志的直接投递没有意义。

## 安全（Security）

- 每个订阅都会获得自动生成的 HMAC-SHA256 秘密（也可以用 `--secret` 提供自己的
  秘密）
- webhook 适配器会校验每个传入 POST 的签名
- config.yaml 中的静态路由不能被动态订阅覆盖
- 订阅持久化到 `~/.hermes/webhook_subscriptions.json`

## 工作原理（How It Works）

1. `hermes webhook subscribe` 写入 `~/.hermes/webhook_subscriptions.json`
2. webhook 适配器会在每个传入请求上热重载该文件（受 mtime 门控，开销可忽略）
3. 当匹配路由的 POST 到达时，适配器会格式化提示词并触发智能体运行
4. 智能体的响应会投递到配置的目标（Telegram、Discord、GitHub 评论等）

## 故障排查（Troubleshooting）

如果 webhook 不工作：

1. **网关在运行吗？** 用 `systemctl --user status hermes-gateway` 或
   `ps aux | grep gateway` 检查
2. **webhook 服务器在监听吗？** `curl http://localhost:8644/health` 应返回
   `{"status": "ok"}`
3. **检查网关日志：** `grep webhook ~/.hermes/logs/gateway.log | tail -20`
4. **签名不匹配？** 验证服务中的秘密与 `hermes webhook list` 中的一致。GitHub
   发送 `X-Hub-Signature-256`，GitLab 发送 `X-Gitlab-Token`。
5. **防火墙 / NAT？** webhook URL 必须能从该服务访问。本地开发可使用隧道
   （ngrok、cloudflared）。
6. **事件类型错误？** 检查 `--events` 过滤器是否与服务发送的内容匹配。用
   `hermes webhook test <name>` 验证路由可用。
