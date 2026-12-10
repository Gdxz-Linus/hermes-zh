# Hermes 的线路协议（Wire protocol，`api_mode`）

Hermes 将线路格式称为 `api_mode`。**没有**字面名为
`responses` 的模式；OpenAI Responses 协议对应的是 `codex_responses` 传输层。

## 规范值（Canonical values）

`chat_completions` | `codex_responses` | `anthropic_messages` | `bedrock_converse` | `codex_app_server`

提供方插件也可以调用 `register_transport(<api_mode>, cls)` 并使用自己的方言；
`agent_init._EXPLICIT_API_MODES` 同样接受这些值。

## 配置写法（Config spellings，别名）

`hermes_cli/config_providers.py :: _API_MODE_ALIASES` 会在加载时进行规范化：

| written | becomes |
|---|---|
| `responses`, `openai-responses`, `openai_responses` | `codex_responses` |
| `openai`, `openai-chat`, `chat-completions`, `chatcompletions` | `chat_completions` |
| `anthropic`, `anthropic-messages`, `messages` | `anthropic_messages` |
| `bedrock`, `bedrock-converse` | `bedrock_converse` |

未知写法过去会被静默丢弃，然后传输层回退到按主机名猜测——
别名映射正是为此存在。应验证，而不是假设。

## 将线路固定到端点（Pinning a wire to an endpoint，可在模型切换后保留）

`model.api_mode` 属于*路由状态*：切换提供方会清除它（`drop_stale_model_route`），
选择器也会重写它，而且它仅在 `model.provider` 匹配时生效。若要无论使用哪个模型名
都把同一种线路保持在同一个端点上，应将该端点声明为命名提供方，并让
`model.provider` 指向它——这样线路就位于提供方配置块中，而不是模型配置块中：

```yaml
model:
  default: <model>
  provider: 'custom:<slug>'      # quoted: YAML reads a bare custom:x as a plain string, but quote it anyway
  base_url: ''
providers:
  <slug>:
    name: <slug>
    api: https://host/v1         # also accepts url/base_url
    key_env: SOME_API_KEY        # or api_key / key_cmd
    transport: codex_responses   # api_mode is accepted as an alias
    model: <model>
```

已验证的行为：切换到另一个提供方再切回来，线路仍会保留（切换只会清除
`model.api_mode`），并且即使 `model:` 块中没有 `api_mode`，该端点也始终使用
`codex_responses`。用 `hermes config set providers.<slug>.<field> <value>` 设置它
（允许嵌套键；绝不要手工编辑 YAML）。

注意事项：该条目只为*那个端点*固定线路，并非全局固定——切换到真实提供方
（gemini/anthropic/openai）时仍会使用该提供方自己的线路，这是正确的。另外，`hermes
model` 的选择器可能不会列出 `providers:` 中的条目，因此重新选择该端点要通过 config set，
而不是从菜单中选择。

## 设置位置（Where it is set）

- 主模型：`hermes config set model.api_mode responses`（设置位于 `config.yaml`，绝不放在 `.env`）。
  `delegation.api_mode` 用于设置子智能体的传输层。
- 切换提供方会**清除** `model.api_mode`/`model.base_url`（`hermes_cli/config.py :: clear_api_mode`）——
  切换提供方后需要重新设置。
- `hermes config unset model.api_mode` 会恢复为自动检测。

## 解析顺序（Resolution ladder，`agent/agent_init.py :: _resolve_api_mode`，先匹配者生效）

1. 实际路由 → `chat_completions`。
2. 显式 `api_mode`（规范值，或提供方插件注册的传输层）→ 原样使用。
3. 提供方属于 `{openai-codex, xai, xai-oauth}` → `codex_responses`。
4. 主机为 `chatgpt.com` 且路径为 `/backend-api/codex` → `codex_responses`（提供方会被重写）。
5. 主机为 `api.x.ai` → `codex_responses`。
6. `anthropic` / `api.anthropic.com` → `anthropic_messages`；基础 URL 以 `/anthropic` 结尾 → 同样如此。
7. Bedrock 主机模式 → `bedrock_converse`。

当端点是直接的 OpenAI URL，或
`_provider_model_requires_responses_api(model, provider)` 为真时，基于主机名的
`codex_responses` 也会稍后应用。若端点是第三方主机，请使用显式设置。

## 验证实际使用的线路（Proving which wire is actually used）

请求日志不会记录 `api_mode`。不要只相信配置文件——用一个一次性
`HERMES_HOME` 加上本地记录器（`scripts/fake_llm_probe.py`）来验证：

```bash
python scripts/fake_llm_probe.py 8123 reset &      # records method + path of every request
TH="$LOCALAPPDATA/Temp/hermes-probe"              # /tmp/hermes-probe on Linux
mkdir -p "$TH" && cp <hermes-home>/config.yaml "$TH/"
sed 's|^DEEPSEEK_BASE_URL=.*|DEEPSEEK_BASE_URL=http://127.0.0.1:8123/v1|' <hermes-home>/.env > "$TH/.env"
HERMES_HOME="$TH" hermes chat -Q -q "reply: ok"
```

实践中总结出的陷阱：

- **行内环境变量覆盖不会生效**——`DEEPSEEK_BASE_URL=... hermes ...` 会被忽略，因为
  dotenv 加载时会覆盖；调用会静默地发往真实端点。请使用带独立 `.env` 的一次性
  `HERMES_HOME`。
- 一次性 home 需要 `config.yaml`、`.env` 和 `auth.json`（如果已登录）。其中包含秘密副本——
  完成后删除该目录，不要把它留在 Temp 中。
- `/v1/models` 探测会在聊天调用之前到达，不能作为聊天线路的证据。
- 用非 SSE 响应体回答流式请求会得到
  `Codex Responses stream did not emit a terminal response`——这个字符串本身就证明
  正在使用 Responses 传输层。
- 然后用普通的 `hermes chat -Q -q "..."` 对真实端点进行确认。Responses 请求体会携带
  `"include":["reasoning.encrypted_content"]` 和 `"instructions"`，由 OpenAI SDK
  发送（`X-Stainless-*` 头）。
- 切换线路后，工具调用需要单独做一次快速验证：`hermes chat -Q -q "run echo hi and
  report the output"`。

## 兼容性（Compatibility）

任何提供 `/v1/responses` 的 OpenAI 兼容端点都可与 `codex_responses` 配合使用（vLLM 可以；
easycli 之类的本地订阅代理也可以——已端到端验证，包括通过
`input_image` 使用视觉能力）。仅提供 `/v1/chat/completions` 的端点会返回 404——请先检查。
不要从模式名称推断适用性（`codex_responses` 是标准 Responses 传输层，并非 Codex 专属）：
应改用真实请求探测端点。

### 本地订阅代理设置（Local subscription proxy setup，已验证的模式）

位于消费者订阅之前的本地反向代理（例如 easycli 代理 Google
Antigravity）应配置为命名提供方，而不是通过认证池：

```bash
hermes config set providers.<slug>.api http://127.0.0.1:<port>/v1
hermes config set providers.<slug>.key_env <KEY_NAME>
hermes config set providers.<slug>.api_mode codex_responses
hermes config set providers.<slug>.models '["<model-id>"]'   # optional whitelist for the picker
```
将静态密钥按 key_env 名称放入 `$HERMES_HOME/.env`；重启网关。先用 curl 直接验证
该代理（模型列表 + 一次聊天往返），再通过
`hermes chat -q "..." --provider <slug> --model <id>` 做端到端验证，然后确认回复已写入
`state.db`（`messages` 表）——仅有 CLI 摘要不会显示回复文本。
图像理解也通过同一线路工作（`input_image` 分片）；将
`auxiliary.vision.provider/model` 指向该代理，即可让视觉工具链经由它路由。
MSYS curl 会破坏 `-d` 请求体中的 UTF-8——在把乱码诊断为代理缺陷之前，应改用
Python urllib 而不是 curl 进行测试。

提供方条目上的 `models:` 白名单只有在
`discover_models: false` **也**设置时才会收窄选择器——如果启用发现（默认），选择器会
实时探测端点的 `/v1/models` 并显示完整目录，忽略该白名单。修改任一键后都要重启网关。

有些订阅代理同时暴露 `/v1/chat/completions` 和 `/v1/responses`；
Hermes 智能体使用时应优先选择 `codex_responses`——Responses 结构将
`reasoning` 部分与 `message` 分开（独立统计推理 token，多轮时重放加密链路），
而 chat_completions 会把推理隐藏在文本中或将其丢弃。在假设两个端点都存在之前，
请用真实请求验证。同一代理上的 Anthropic 风格 `/v1/messages` 和 Gemini 原生
`/v1beta/generateContent` 是供其他客户端使用的；Hermes 只使用前两种（没有 Gemini 原生
传输层——对于经过转换代理的 Gemini 模型，`codex_responses` 才是正确搭配）。

### 网关能力矩阵（Gateway capability matrix，信任自定义 Responses 网关前先探测）

自定义 Responses 网关可能接受该线路，却静默丢弃请求字段。依赖它之前，请用直接请求
逐项探测能力：

| Capability | Probe |
|---|---|
| Structured output | `"text": {"format": {"type": "json_schema", "name": ..., "strict": true, "schema": ...}}`——验证响应是有效 JSON，**并且**遵守 enum/`additionalProperties`（仅有效 JSON 本身不能证明任何事） |
| Tool calling round-trip | 回传 `function_call` + `function_call_output` 项（类型名是 `function_call_output`，不是 `function_call_result`） |
| Streaming | SSE 事件链 `response.created` → `output_text.delta` → `response.completed` |
| Encrypted reasoning replay | `include: ["reasoning.encrypted_content"]`——不返回 `encrypted_content` 的网关会静默降级多轮推理（Hermes 会跳过重放而不会崩溃） |
| Vision | `input_image` 分片**必须携带 `"detail"`**——见下方的陷阱 |

两个会产生误导性失败的陷阱：

- **API 中可选的字段，可能被网关的校验设为必填。** 使用固定版本 openai SDK
  重新校验请求的后端，会按字面强制执行 pydantic 参数（`ResponseInputImageParam.detail`
  在 HTTP API 中是可选的，但在那里是必填）。不带 `detail` 的视觉请求会返回 400，并伴随
  数百条 union 分支校验错误——真正原因（一条指出该字段 `missing` 的分支）被淹没在噪声中。
  Hermes 的转换器现在默认写入 `detail: "auto"`；直接测试网关时，务必包含它。
- **大型 pydantic union 错误会掩盖根因。** 当网关报告 “N validation errors:
  Input should be a valid string” 且 N 达到数百时，拆分消息并阅读
  `loc` 中指出字段名的分支——`missing`/`literal_error` 分支才指出实际问题。
  绝不要根据第一行就断定“网关不支持 X”。

在 Hermes 一侧，`ResponsesApiTransport.build_kwargs` 不会转换聊天风格的
`response_format`；辅助结构化输出经由 `extra_body` 传递，而
`_CodexCompletionsAdapter._build_responses_kwargs` 会把 `extra_body.response_format`
提升到 Responses 原生的顶层 `text.format`（json_schema 保留 name/strict/schema；
json_object 原样传递；未知类型保持不动）。如果新增 Responses 兼容路由，
请验证这一提升仍然有效。
