# 配置、工具集与语音（Configuration, Toolsets & Voice）

用 `hermes config edit` 或 `hermes config set section.key value` 修改。
完整参考：https://hermes-agent.nousresearch.com/docs/user-guide/configuration

### 配置段（最常用的键）

| 配置段 | 主要可选项 |
|---------|-------------|
| `model` | `default`、`provider`、`base_url`、`api_key`、`context_length`、`aliases` |
| `agent` | `max_turns` (90)、`tool_use_enforcement`、`service_tier`、`verify_on_stop` |
| `terminal` | `backend`（local/docker/ssh/modal/daytona/vercel_sandbox，或 singularity 这类插件后端）、`cwd`、`timeout` (180) |
| `compression` | `enabled`、`threshold` (0.50)、`target_ratio` (0.20) |
| `display` | `skin`、`interface`（cli/tui）、`language`、`show_reasoning`、`show_cost`、`pet` |
| `approvals` | `mode`（smart/manual/off）、`timeout`、`cron_mode` |
| `stt` | `enabled`、`provider`（local/groq/openai/mistral/elevenlabs/deepinfra） |
| `tts` | `provider`（edge/elevenlabs/openai/minimax/mistral/neutts/gemini/piper/kittentts/deepinfra/xai） |
| `memory` | `memory_enabled`、`user_profile_enabled`、`provider`、`write_approval` |
| `security` | `redact_secrets`、`website_blocklist` |
| `browser` | `headed`（false）、`engine`（auto/lightpanda）、`executable_path`（空字符串 = 自动探测 Chromium）、`user_data_dir`（空字符串 = 每个会话一个全新临时配置档）、`chromium_args`（[]）、`command_timeout`（Chromium 启动超时下限）、`cloud_provider`、`cdp_url`、`use_real_profile` |
| `delegation` | `model`、`provider`、`max_concurrent_children`、`max_iterations` (50)、`max_spawn_depth` |
| `checkpoints` | `enabled`、`max_snapshots` (50) |
| `curator` | `enabled`、`consolidate`（默认 false，需主动开启的辅助模型合并）、`interval_hours`、`stale_after_days` |

`hermes config check` 会报告旧配置里缺失的配置段。

### 工具集（Toolsets）

通过 `hermes tools`（交互式）或 `hermes tools enable/disable NAME` 启用与停用。
完整枚举：`tools/toolsets.py` 里的 `TOOLSETS` 字典（`_HERMES_CORE_TOOLS` 是大多数平台默认继承的集合）。

| 工具集 | 提供什么 |
|---------|-----------------|
| `web` / `search` | 网页检索与提取 / 仅检索的子集 |
| `browser` | `browser_exec`（Python CDP 辅助）、`browser_cdp`、`browser_dialog`、`browser_vault`——本地 Chromium、云提供方，或 `/browser connect`。停用该工具集即关闭浏览能力 |
| `terminal` | Shell 命令与进程管理 |
| `file` | 文件读、写、检索、打补丁 |
| `code_execution` | 沙箱内 Python 执行 |
| `coding` | 代码编辑辅助（基于 LSP） |
| `computer_use` | 桌面图形界面控制（cua-driver） |
| `vision` | 图像分析 |
| `image_gen` | 图像生成与图生图编辑 |
| `video` / `video_gen` | 视频分析 / 视频生成 |
| `x_search` | X（Twitter）检索（X OAuth 或 API 密钥） |
| `tts` | 文本转语音 |
| `skills` | 技能浏览与管理 |
| `memory` | 跨会话持久记忆 |
| `session_search` | 检索历史对话 |
| `context_engine` | 可插拔的上下文引擎钩子 |
| `project` | 具名多文件夹工作区工具 |
| `delegation` | 子智能体任务委托 |
| `cronjob` | 定时任务管理 |
| `clarify` | 向用户提问澄清 |
| `todo` | 会话内任务规划 |
| `kanban` | 多智能体工作队列工具（只对工作进程开放） |
| `debugging` | 额外的内省工具（默认关闭） |
| `safe` | 面向受限会话的最小低风险工具集 |
| `discord`、`discord_admin` | 服务集成（需对应凭据）。`homeassistant`（`ha_*` 工具）、`spotify`（`spotify_*` 工具）、`yuanbao`（`yb_*` 工具）以及 `feishu_doc` / `feishu_drive`（`feishu_*` 工具）都不是内置的：它们来自 `homeassistant` / `spotify` / `yuanbao` / `feishu` 目录插件（`hermes plugins install <name>`） |

Camofox 已不再内置：`hermes plugins install camofox` 会把它作为独立的 `camofox` 工具集装上，
带有自己的浏览器工具。已有的 Camofox 配置会在 `hermes update` 时自动迁移。

工具变更在 `/reset`（新会话）时生效——绝不在会话中途生效，以保护提示词缓存。

## 语音（Voice）

### STT（语音转文字）

来自消息平台的语音消息会被自动转写。

```yaml
stt:
  enabled: true
  provider: local   # local (faster-whisper, free) | groq | openai | mistral | elevenlabs | deepinfra
  local:
    model: base     # tiny, base, small, medium, large-v3, turbo
```

自动探测优先级：本地 faster-whisper（`python -c "import pm; pm.sync_venv(['stt-whisper'], explicit=True)"`）
→ Groq（`GROQ_API_KEY`，有免费层）→ OpenAI（`VOICE_TOOLS_OPENAI_KEY`）→ Mistral Voxtral（`MISTRAL_API_KEY`）。

### TTS（文字转语音）

| 提供方 | 环境变量 | 是否免费 |
|----------|---------|-------|
| Edge TTS（默认） | 无 | 免费 |
| ElevenLabs | `ELEVENLABS_API_KEY` | 有免费层 |
| OpenAI | `VOICE_TOOLS_OPENAI_KEY` | 付费 |
| MiniMax | `MINIMAX_API_KEY` | 付费 |
| Mistral | `MISTRAL_API_KEY` | 付费 |
| Gemini | `GOOGLE_API_KEY` | 有免费层 |
| NeuTTS / Piper / KittenTTS（本地） | 无 | 免费 |

语音命令：`/voice on`（语音对语音）、`/voice tts`（始终语音）、`/voice off`。
