---
name: teams-meeting-pipeline
description: "用于处理 Teams 会议摘要、作业重放与 Graph 订阅时。"
version: 1.1.0
author: Hermes Agent + Teknium
license: MIT
platforms: [linux, macos, windows]
prerequisites:
  env_vars: [MSGRAPH_TENANT_ID, MSGRAPH_CLIENT_ID, MSGRAPH_CLIENT_SECRET]
  commands: [hermes]
metadata:
  hermes:
    tags: [Teams, Microsoft Graph, Meetings, Productivity, Operations]
    # Channel-gated: this pipeline only makes sense on the Teams gateway
    # channel (and in cron jobs, where its scheduled summary/replay work
    # actually runs). Hidden from every other session's skills index.
    session_platforms: [teams, cron]
    related_docs:
      - /docs/guides/microsoft-graph-app-registration
      - /docs/user-guide/messaging/teams-meetings
      - /docs/guides/operate-teams-meeting-pipeline
---

# Teams 会议流水线

只要用户问到 Microsoft Teams 会议摘要、转录文本、录制文件、行动项、Graph 订阅，或任何关于 Teams 会议流水线的运维问题，就使用本技能。本技能适用于任何语言——下列触发词仅为示例，并非完整清单。

所有面向运维者的操作都是通过终端工具执行的 `hermes teams-pipeline` 子命令。本流水线没有新增的模型工具——命令行就是操作界面。

## 何时使用本技能

用户正在要求：
- 总结一场 Teams 会议／提取行动项／取出会议记录
- 检查流水线状态、查看某条已存储的会议作业，或查看最近的会议
- 重放／重跑某条失败的、或需要重新生成摘要的已存储作业
- 修改环境变量或配置后校验 Microsoft Graph 的配置
- 排查“会议摘要从未送达”或“没有新会议在入库”的问题
- 管理 Graph webhook 订阅（创建、续期、删除、查看）
- 搭建自动化的订阅续期（见下方陷阱）

多语言触发词示例（非完整清单）：
- 英语：“summarize the Teams meeting”、“pipeline status”、“replay job X”
- 土耳其语：“Teams meeting özetle”、“action item çıkar”、“toplantı notu”、“pipeline durumu”、“replay job”

## 前置条件

`hermes teams-pipeline` 命令行来自官方 `teams-pipeline` 目录插件，该插件需主动启用，默认不安装。若 `hermes teams-pipeline --help` 报未知命令而失败，请安装它（曾启用旧版内置 `teams_pipeline` 插件的配置档案会在 `hermes update` 时自动获得该插件）：

```bash
hermes plugins install teams-pipeline --enable
```

然后确认以下变量已在 `${HERMES_HOME:-~/.hermes}/.env` 中设置：

```bash
MSGRAPH_TENANT_ID=...
MSGRAPH_CLIENT_ID=...
MSGRAPH_CLIENT_SECRET=...
```

若缺少其中任何一项，请引导用户查阅 Azure 应用注册指南 `/docs/guides/microsoft-graph-app-registration`——流水线要能工作，需要一个已获管理员同意的 Graph 应用程序权限的 Azure AD 应用注册。

## 命令参考

### 状态与检查（从这里开始）

```bash
hermes teams-pipeline validate              # config snapshot — run first after any change
hermes teams-pipeline token-health          # Graph token status
hermes teams-pipeline token-health --force-refresh   # force a fresh token acquisition
hermes teams-pipeline list                  # recent meeting jobs
hermes teams-pipeline list --status failed  # only failed jobs
hermes teams-pipeline show <job-id>         # full detail of one job
hermes teams-pipeline subscriptions         # current Graph webhook subscriptions
```

### 重跑／调试

```bash
hermes teams-pipeline run <job-id>          # re-fetch + re-summarize a stored job (delivers nowhere)
hermes teams-pipeline fetch --meeting-id <id>   # dry-run: resolve meeting + transcript without persisting
hermes teams-pipeline fetch --join-web-url "<url>"   # dry-run by join URL
hermes teams-pipeline fetch --join-web-url "<url>" --organizer-user-id <id>   # organizer-scoped lookup (required for /meet/ short URLs)
```

### 订阅管理

```bash
hermes teams-pipeline subscribe \
  --resource communications/onlineMeetings/getAllTranscripts \
  --notification-url https://<your-public-host>/msgraph/webhook \
  --client-state "$MSGRAPH_WEBHOOK_CLIENT_STATE"

hermes teams-pipeline renew-subscription <sub-id> --expiration <iso-8601>
hermes teams-pipeline delete-subscription <sub-id>
hermes teams-pipeline maintain-subscriptions            # renew near-expiry ones
hermes teams-pipeline maintain-subscriptions --dry-run  # show what would be renewed
```

## 常见请求的决策树

- 用户问“为什么今天这场会议的摘要没收到？”→ 先用 `list --status failed`，再对相关行执行 `show <job-id>`。若该作业根本不存在，检查 `subscriptions`——webhook 可能已过期（见下方陷阱）。
- 用户问“配置是否正常工作？”→ 依次执行 `validate`、`token-health`、`subscriptions`。三项均通过后，安排一场测试会议，并用 `list` 检查是否出现新行。
- 用户问“重跑会议 X 的摘要”→ 用 `list` 找到作业 ID，用 `run <job-id>` 重新生成摘要（它不会重新发送摘要：用 `show <job-id>` 读取，并由你自己投递）。若再次失败，用 `show <job-id>` 查看错误，并用 `fetch --meeting-id` 试运行产物解析。
- 用户问“把会议 X 加入流水线”→ 通常不需要——流水线由订阅驱动，而非逐场会议驱动。若他们希望总结某场特定的历史会议，用 `fetch` 拉取转录文本，并在创建作业后执行 `run`。

## 关键陷阱：Graph 订阅会在 72 小时后过期

Microsoft Graph 将 webhook 订阅的上限设为 72 小时，且**不会自动续期**。若未安排 `maintain-subscriptions`，则任何一次手工创建订阅之后 3 天起，会议通知会静默停止送达。

当用户报告“流水线昨天还好用，今天什么都收不到”时：
1. 执行 `hermes teams-pipeline subscriptions`——若结果为空，或所有条目的 `expirationDateTime` 都早于当前时间，原因即在此。
2. 按上文所示用 `subscribe` 重新创建。
3. **立即搭建自动续期**，方式可以是 `hermes cron add`、systemd 定时器或普通 crontab。运维手册 `/docs/guides/operate-teams-meeting-pipeline#automating-subscription-renewal-required-for-production` 给出了三种方案。12 小时间隔是安全的（相对 72 小时上限有 6 倍余量）。

## 其他陷阱

- **转录文本尚未生成。** 会议结束后 Teams 需要一段时间来生成转录产物。对刚结束的会议执行 `fetch --meeting-id` 可能返回空。等待 2—5 分钟后重试，或者让 Graph webhook 自然驱动入库。
- **投递模式不匹配。** 若摘要已生成（`list` 显示成功）但在 Teams 中什么也没出现，请检查 `platforms.teams.extra.delivery_mode` 以及匹配的目标配置（`incoming_webhook_url` 或 `chat_id` 或 `team_id`+`channel_id`）。写入方从 config.yaml 或 `TEAMS_*` 环境变量读取这些配置。
- **Graph 应用权限。** 令牌获取干净（`token-health` 通过），但权限补加之后管理员同意未重新授予时，Graph API 调用会返回 401/403。请让用户回到 Azure 门户的应用注册页面，再次点击“Grant admin consent”。

## 相关文档

当用户需要的深度超出本技能范围时，指引其查阅以下文档：
- Azure 应用注册流程：`/docs/guides/microsoft-graph-app-registration`
- 完整流水线配置：`/docs/user-guide/messaging/teams-meetings`
- 运维手册（续期自动化、故障排查、上线检查清单）：`/docs/guides/operate-teams-meeting-pipeline`
- webhook 监听器配置：`/docs/user-guide/messaging/msgraph-webhook`
