---
name: himalaya
description: "用于通过 Himalaya CLI 在终端收发 IMAP/SMTP 邮件时：账号配置、邮件检索、撰写发送与附件管理。"
version: 1.1.0
author: community
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Email, IMAP, SMTP, CLI, Communication]
    homepage: https://github.com/pimalaya/himalaya
prerequisites:
  commands: [himalaya]
---

# Himalaya 邮件命令行工具

Himalaya 是一个命令行邮件客户端，可让你使用 IMAP、SMTP、Notmuch 或 Sendmail 后端从终端管理邮件。

本技能独立于 Hermes 的邮件网关适配器（Email gateway adapter）。网关适配器让人能够向智能体发送邮件，使用的是 Hermes 内置的 IMAP/SMTP 适配器；本技能让智能体通过终端工具操作邮箱，并需要外部的 `himalaya` 命令行程序。

## 参考资料

- `references/configuration.md`（配置文件设置 + IMAP/SMTP 认证）
- `references/message-composition.md`（用于撰写邮件的 MML 语法）

## 前置条件

1. 已安装 Himalaya 命令行程序（用 `himalaya --version` 验证）
2. 配置文件位于 `~/.config/himalaya/config.toml`
3. 已配置 IMAP/SMTP 凭据（密码以安全方式存储）

### 安装

```bash
# Pre-built binary (Linux/macOS — recommended)
curl -sSL https://raw.githubusercontent.com/pimalaya/himalaya/master/install.sh | PREFIX=~/.local sh

# macOS via Homebrew
brew install himalaya

# Or via cargo (any platform with Rust)
cargo install himalaya --locked
```

## 配置设置

运行交互式向导以设置账号：

```bash
himalaya account configure
```

或手动创建 `~/.config/himalaya/config.toml`：

```toml
[accounts.personal]
email = "you@example.com"
display-name = "Your Name"
default = true

backend.type = "imap"
backend.host = "imap.example.com"
backend.port = 993
backend.encryption.type = "tls"
backend.login = "you@example.com"
backend.auth.type = "password"
backend.auth.cmd = "pass show email/imap"  # or use keyring

message.send.backend.type = "smtp"
message.send.backend.host = "smtp.example.com"
message.send.backend.port = 587
message.send.backend.encryption.type = "start-tls"
message.send.backend.login = "you@example.com"
message.send.backend.auth.type = "password"
message.send.backend.auth.cmd = "pass show email/smtp"

# Folder aliases (himalaya v1.2.0+ syntax). Required whenever the
# server's folder names don't match himalaya's canonical names
# (inbox/sent/drafts/trash). Gmail is the common case — see
# `references/configuration.md` for the `[Gmail]/Sent Mail` mapping.
folder.aliases.inbox = "INBOX"
folder.aliases.sent = "Sent"
folder.aliases.drafts = "Drafts"
folder.aliases.trash = "Trash"
```

> **关于别名语法的注意事项。** v1.2.0 之前的文档使用
> `[accounts.NAME.folder.alias]` 子段（单数形式 `alias`）。
> v1.2.0 会静默忽略该形式——TOML 能正常解析，但别名解析器从不读取它，
> 因此每次查找都会回落到规范名称。在 Gmail 上，这意味着保存到“已发送”文件夹
> 会在 SMTP 投递成功*之后*失败，并且 `himalaya message send` 以非零状态退出。
> 任何依据该退出码重试的调用方（智能体、脚本、用户）都会重新执行整次发送
> ——包括 SMTP——从而向收件人产生重复邮件。务必使用 `folder.aliases.X`
> （复数形式、点分键、直接位于 `[accounts.NAME]` 之下）。

## Hermes 集成说明

- **读取、列出、搜索、移动、删除**均可直接通过 terminal 工具完成
- **撰写／回复／转发**——建议使用管道输入（`cat << EOF | himalaya template send`）以获得可靠性。交互式 `$EDITOR` 模式需配合 `pty=true`、后台模式与 process 工具使用，但需要了解该编辑器及其命令
- 使用 `--output json` 获取结构化输出，更便于程序解析
- `himalaya account configure` 向导需要交互式输入——使用 PTY 模式：`terminal(command="himalaya account configure", pty=true)`

## 常见操作

### 列出文件夹

```bash
himalaya folder list
```

### 列出邮件

列出 INBOX 中的邮件（默认）：

```bash
himalaya envelope list
```

列出指定文件夹中的邮件：

```bash
himalaya envelope list --folder "Sent"
```

分页列出：

```bash
himalaya envelope list --page 1 --page-size 20
```

### 搜索邮件

```bash
himalaya envelope list from john@example.com subject meeting
```

### 读取邮件

按 ID 读取邮件（显示纯文本）：

```bash
himalaya message read 42
```

导出原始 MIME：

```bash
himalaya message export 42 --full
```

### 回复邮件

若要从 Hermes 以非交互方式回复，读取原邮件、撰写回复并管道送入：

```bash
# Get the reply template, edit it, and send
himalaya template reply 42 | sed 's/^$/\nYour reply text here\n/' | himalaya template send
```

或手动构造回复：

```bash
cat << 'EOF' | himalaya template send
From: you@example.com
To: sender@example.com
Subject: Re: Original Subject
In-Reply-To: <original-message-id>

Your reply here.
EOF
```

全部回复（交互式——需要 $EDITOR，改用上面的模板方式）：

```bash
himalaya message reply 42 --all
```

### 转发邮件

```bash
# Get forward template and pipe with modifications
himalaya template forward 42 | sed 's/^To:.*/To: newrecipient@example.com/' | himalaya template send
```

### 撰写新邮件

**非交互方式（在 Hermes 中使用此方式）**——通过标准输入管道送入邮件内容：

```bash
cat << 'EOF' | himalaya template send
From: you@example.com
To: recipient@example.com
Subject: Test Message

Hello from Himalaya!
EOF
```

或使用头部参数：

```bash
himalaya message write -H "To:recipient@example.com" -H "Subject:Test" "Message body here"
```

注意：在没有管道输入的情况下，`himalaya message write` 会打开 `$EDITOR`。这种方式可配合 `pty=true` 与后台模式使用，但使用管道更简单、更可靠。

### 移动／复制邮件

移动到文件夹（目标文件夹在前，消息 ID 在后）：

```bash
himalaya message move "Archive" 42
```

复制到文件夹（目标文件夹在前，消息 ID 在后）：

```bash
himalaya message copy "Important" 42
```

### 删除邮件

```bash
himalaya message delete 42
```

### 管理标记

添加标记：

```bash
himalaya flag add 42 --flag seen
```

移除标记：

```bash
himalaya flag remove 42 --flag seen
```

## 多账号

列出账号：

```bash
himalaya account list
```

使用指定账号：

```bash
himalaya --account work envelope list
```

## 附件

保存邮件中的附件：

```bash
himalaya attachment download 42
```

保存到指定目录：

```bash
himalaya attachment download 42 --downloads-dir ~/Downloads
```

## 输出格式

多数命令支持用 `--output` 获取结构化输出：

```bash
himalaya envelope list --output json
himalaya envelope list --output plain
```

## 调试

启用调试日志：

```bash
RUST_LOG=debug himalaya envelope list
```

带回溯的完整跟踪：

```bash
RUST_LOG=trace RUST_BACKTRACE=1 himalaya envelope list
```

## 提示

- 使用 `himalaya --help` 或 `himalaya <command> --help` 查看详细用法。
- 消息 ID 相对于当前文件夹；切换文件夹后需重新列出。
- 撰写带附件的富文本邮件时，使用 MML 语法（见 `references/message-composition.md`）。
- 使用 `pass`、系统密钥环，或输出密码的命令以安全方式存储密码。
