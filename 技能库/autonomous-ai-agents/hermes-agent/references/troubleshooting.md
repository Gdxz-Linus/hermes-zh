# 排障（Troubleshooting）

### 语音不工作
1. 检查 config.yaml 里的 `stt.enabled: true`
2. 核对提供方：`python -c "import pm; pm.sync_venv(['stt-whisper'], explicit=True)"`，或设置 API 密钥
3. 网关里用 `/restart`；CLI 里退出后重新启动。

### 工具不可用
1. `hermes tools`——检查该工具集是否对你的平台启用
2. 有些工具需要环境变量（看 `.env`）
3. 启用工具后先 `/reset`

### 模型/提供方问题
1. `hermes doctor`——检查配置与依赖
2. `hermes auth`——重新认证 OAuth 提供方（或 `hermes auth add <provider>`）
3. 检查 `.env` 里的 API 密钥是否正确
4. **GitHub Copilot**（`copilot` / `copilot-acp`）位于 `github-copilot` 实验室插件里（`hermes plugins install github-copilot`）；用 `hermes auth add copilot` 登录——`gh` CLI 的登录态不会被读取。

### 改动不生效
- **工具/技能：** `/reset` 会用更新后的工具集开一个新会话
- **配置改动：** 网关里用 `/restart`；CLI 里退出后重新启动。
- **代码改动：** 重启 CLI 或网关进程

### web_extract 返回的是过期页面（结果缓存）
`web_search`/`web_extract` 会把结果缓存 20 分钟（PR #94618）——
TTL 内重复抓取同一个 URL 会直接从缓存返回，看起来就像
「我网站上的改动没显示出来」。

自动豁免的地址（永远实时抓取，不缓存）：
- localhost / 127.0.0.1 / `*.local` / `*.localhost` / 单段局域网
  主机名 / 私有与链路本地 IP 段（开发服务器、热重载
  构建、聊天界面产物预览）
- 命中 `security.website_blocklist` 的 URL
- 失败的响应，以及由无密钥兜底提供的响应

在**公网**上开发测试用的站点（Vercel/Netlify 预览、
ngrok/cloudflared 隧道、预发域名）？公网域名不会自动豁免——把它写进 config.yaml：

```yaml
web:
  cache_exempt_hosts:      # 永远实时抓取；改动立即生效
    - mysite.vercel.app
    - "*.ngrok-free.app"
    - mysite.dev           # 后缀匹配：也覆盖 preview.mysite.dev
```

简单粗暴的做法：`web.cache_ttl_minutes: 1`（下限）或
`web.cache_enabled: false` 会把两个缓存全关掉。

### 技能不显示
1. `hermes skills list`——确认已安装
2. `hermes skills config`——检查平台是否启用
3. 显式加载：`hermes -s name`（或该技能自带的 `/<name>` 斜杠命令）

### 网关问题
先看日志：用 `read_file` 读 `~/.hermes/logs/gateway.log` 的最后一页（从 `total_lines` 算偏移），或用 `search_files` 搜 `[Ff]ailed to send|[Ee]rror`（命中按从旧到新返回，每次 50 条：要看最新的，就用 `offset` 50、100、…… 重搜，直到某次返回不足 50 条）。

常见网关问题：
- **SSH 登出后网关挂掉**：开启 linger：`sudo loginctl enable-linger $USER`
- **WSL2 关闭后网关挂掉**：WSL2 需要 `/etc/wsl.conf` 里设 `systemd=true` 才能运行 systemd 服务。没有它，网关会退回 `nohup`（会话关闭就挂）。
- **网关反复崩溃**：清掉失败状态：`systemctl --user reset-failed hermes-gateway`

### 平台专属问题
- **Discord 机器人没反应**：必须在 Bot → Privileged Gateway Intents 里打开 **Message Content Intent**。
- **Slack 机器人只在私聊里能用**：必须订阅 `message.channels` 事件。没有它，机器人会忽略公开频道。
- **Windows 专属问题**（`Alt+Enter` 换行、WinError 10106、带 BOM 的配置、行尾）：见 `references/windows-quirks.md`。

### 辅助模型不工作
如果 `auxiliary` 任务（视觉、压缩、session_search）静默失败，说明 `auto` 提供方找不到后端。要么设 `OPENROUTER_API_KEY` 或 `GOOGLE_API_KEY`，要么显式配置每个辅助任务的提供方：
```bash
hermes config set auxiliary.vision.provider <your_provider>
hermes config set auxiliary.vision.model <model_name>
```

### 「重置权限」/ 一律自动批准
见 `references/security-privacy.md`——清掉「始终允许」的记录，不要动 yolo 模式。
