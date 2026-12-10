# 安全与隐私开关（Security & Privacy Toggles）

常见的“为什么 Hermes 对我的输出 / 工具调用 / 命令做了 X？”开关——以及更改它们的
确切命令。其中大多数需要新会话（聊天中 `/reset`，或启动新的 `hermes` 调用），
因为它们在启动时只读取一次。

### 工具输出中的秘密脱敏（Secret redaction in tool output）

秘密脱敏**默认开启**——工具输出（终端 stdout、`read_file`、网页内容、子智能体
摘要等）在进入对话上下文和日志之前，会扫描其中类似 API 密钥、令牌和秘密的
字符串。正常使用时请保持启用：

```bash
hermes config set security.redact_secrets true       # keep enabled globally
```

**需要重启。** `security.redact_secrets` 在导入时被快照——在会话中途切换它
（例如从工具调用中执行 `export HERMES_REDACT_SECRETS=false`）**不会**对正在
运行的进程生效。请告诉用户在终端中通过配置修改它，然后启动新会话。这是有意
设计的——防止 LLM 在任务中途自行翻转该开关。

仅当你确实需要原始凭据样式字符串进行调试或脱敏器开发时才禁用：
```bash
hermes config set security.redact_secrets false
```

### 网关消息中的 PII 脱敏（PII redaction in gateway messages）

与秘密脱敏相互独立。启用后，网关会对用户 ID 做哈希，并在会话上下文到达模型
之前移除电话号码：

```bash
hermes config set privacy.redact_pii true    # enable
hermes config set privacy.redact_pii false   # disable (default)
```

### 命令审批提示（Command approval prompts）

默认情况下（`approvals.mode: smart`），Hermes 会让一个辅助 LLM 评估被标记为
破坏性的 shell 命令（`rm -rf`、`git reset --hard` 等）。模式包括：

- `smart`——对低风险命令自动批准一次，拒绝高风险命令，不确定时提示（默认）
- `manual`——始终提示
- `off`——跳过所有审批提示（等同于 `--yolo`）

```bash
hermes config set approvals.mode smart       # recommended middle ground
hermes config set approvals.mode off         # bypass everything (not recommended)
```

不更改配置的单次调用绕过：
- `hermes --yolo …`
- `export HERMES_YOLO_MODE=1`

注意：YOLO / `approvals.mode: off` **不会**关闭秘密脱敏。两者相互独立。

### “重置权限” / “让 Hermes 再次询问”

用户通常是指：清除累积的“始终允许”状态——**不是** yolo 模式，也**不是**
每次编辑的 diff 提示（后者不存在；文件写入从不经过审批提示，只有 shell 命令
会）。该状态保存在两个存储中：

1. Shell 命令允许列表：`hermes config set command_allowlist '[]'`
2. Shell 钩子同意记录（仅在存在时）：`rm -f ~/.hermes/shell-hooks-allowlist.json`

然后检查 `hermes config get approvals.mode`（不应为 `off`），并确认 `--yolo`
没有被写进他们的启动别名或 systemd 单元。

### Shell 钩子允许列表（Shell hooks allowlist）

某些 shell 钩子集成在触发之前需要显式加入允许列表。通过
`~/.hermes/shell-hooks-allowlist.json` 管理——钩子首次想要运行时，会以交互
方式提示。

### 禁用网页 / 浏览器 / 图像生成工具

若要完全让模型远离网络或媒体工具，请打开 `hermes tools` 并按平台切换。在
下一个会话（`/reset`）生效。工具集列表见 `references/configuration.md`。
