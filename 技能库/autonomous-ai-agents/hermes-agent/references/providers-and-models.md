# 提供方与模型别名（Providers & Model Aliases）

通过 `hermes model`（选择器）或 `hermes setup` 设置。35 个以上的提供方配置以插件形式随附在
`plugins/model-providers/` 下；同名用户插件会覆盖内置的。
完整文档：https://hermes-agent.nousresearch.com/docs/integrations/providers

### 提供方（Providers）

| 提供方 | 认证方式 | 密钥环境变量 |
|----------|------|----------------|
| openrouter | API 密钥 | `OPENROUTER_API_KEY` |
| anthropic | API 密钥 | `ANTHROPIC_API_KEY`（也支持 `CLAUDE_CODE_OAUTH_TOKEN`） |
| nous | OAuth 设备码 | `hermes auth add nous`（或 `NOUS_API_KEY`） |
| openai-codex | OAuth | `hermes auth add openai-codex` |
| qwen-oauth | OAuth（已停止） | 仅限已有的 `~/.qwen/oauth_creds.json`；新用户请选 `alibaba-token-plan`、`alibaba-coding-plan` 或 `alibaba` |
| minimax-oauth | OAuth | `hermes auth add minimax-oauth` |
| gemini | API 密钥 | `GOOGLE_API_KEY` 或 `GEMINI_API_KEY` |
| xai | API 密钥 | `XAI_API_KEY`（也支持 SuperGrok OAuth） |
| deepseek | API 密钥 | `DEEPSEEK_API_KEY` |
| zai（GLM） | API 密钥 | `GLM_API_KEY` / `ZAI_API_KEY` |
| minimax / minimax-cn | API 密钥 | `MINIMAX_API_KEY` / `MINIMAX_CN_API_KEY` |
| kimi-coding / -cn | API 密钥 | `KIMI_API_KEY` / `KIMI_CN_API_KEY` |
| alibaba（含 coding-plan） | API 密钥 | `DASHSCOPE_API_KEY` / `ALIBABA_CODING_PLAN_API_KEY` |
| xiaomi | API 密钥 | `XIAOMI_API_KEY` |
| huggingface | 令牌 | `HF_TOKEN` |
| fireworks / novita / nvidia / deepinfra / gmi / arcee / stepfun / upstage / kilocode / ai-gateway / opencode-zen / opencode-go / ollama-cloud | API 密钥 | `<NAME>_API_KEY` |
| bedrock / vertex / azure-foundry | 云 SDK / 密钥 | AWS SDK 凭据 / Vertex ADC / `AZURE_FOUNDRY_API_KEY` |
| custom | 配置 | config.yaml 里的 `model.base_url` 与 `model.api_key` |

GitHub Copilot（`copilot`、`copilot-acp`）是实验室插件，不在核心里：先
`hermes plugins install github-copilot`，再 `hermes auth add copilot`
（https://github.com/NousResearch/hermes-labs-plugins/tree/main/github-copilot）。

同一提供方的多个凭据会组成凭据池并自动轮换（`hermes auth`）。
主提供方失败时的回退链：`hermes fallback add|remove|list`。

### 用户自定义的模型别名

可在 CLI 与所有网关平台用 `/model <name>` 使用。解析由
`hermes_cli/model_switch.py::resolve_alias()` 完成；用户别名**先于**内置表检查，
所以用户定义的 `sonnet`/`grok` 会遮蔽内置的。

```yaml
# Full form
model_aliases:
  fav:
    model: claude-sonnet-4.6
    provider: anthropic
  local-qwen:
    model: qwen3.5:397b
    provider: custom
    base_url: "https://ollama.com/v1"
  theta:
    model: theta-1
    provider: custom
    base_url: "https://theta.example.com/v1"
    key_env: THETA_API_KEY        # or: api_key: "${THETA_API_KEY}"

# Short form ("provider/model"), also via CLI:
#   hermes config set model.aliases.fav openrouter/anthropic/claude-sonnet-4.6
model:
  aliases:
    fav: openrouter/anthropic/claude-sonnet-4.6
```

`/model fav` —— 只在当前会话生效；加上 `--global` 才会持久为默认值。

自带 `base_url` 的别名用自己的凭据认证（`api_key`，它同样接受 `"${VAR}"` 这种引用，或 `key_env`）。
两者都不设时，密钥按该别名的**主机**解析，绝不会从切换前生效的那个提供方带过来。

内置别名（按当前提供方在目录里解析）：`sonnet`、`opus`、`haiku`、`claude`、`gpt5`、`gpt`、`codex`、
`o3`、`o4`、`gemini`、`deepseek`、`grok`、`llama`、`qwen`、`minimax`、`nemotron`、`kimi`、`glm`、
`step`、`mimo`、`trinity`。
