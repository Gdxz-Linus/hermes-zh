# Nous Portal——让第三方应用通过订阅进行认证（authenticating third-party apps against the subscription）

用户反复问到的问题：“应用 X（Karakeep、OpenWebUI、LibreChat、OpenViking、
LangChain 流水线、n8n 流程等）能否使用我的 Nous Portal 订阅，而无需我复制粘贴
API 密钥——最好是通过我已经拥有的 Portal 登录？”

诚实的答案包含三个架构层次，人们常将它们混为一谈。提出方案之前，请按顺序
逐层梳理。

---

## 第 1 层——它是 Hermes 插件，还是独立应用？

这是**首先**要回答的问题。“OpenViking”这个案例尤其容易让智能体犯错。

| Surface | What it actually is | Auth path |
|---|---|---|
| **OpenViking 记忆插件（memory plugin）**（`plugins/memory/openviking/`） | 运行在 **Hermes 进程内部**的代码。其 LLM 调用通过 Hermes 已配置的提供方发出。 | 如果用户的 Hermes 已配置为使用 Portal，则已经使用 Portal。无需额外操作。`OPENVIKING_API_KEY` 是 OpenViking **服务器自身**的认证，不是 LLM 认证。 |
| **OpenViking 独立服务器（standalone server）**（独立容器） | 独立的上下文数据库服务。如果它自己调用 LLM，那是一个独立的 HTTP 客户端。 | 与任何外部应用相同——见下方第 2/3 层。 |
| **Karakeep、n8n、LibreChat、OpenWebUI、任何自托管应用** | 不同的进程，常常位于不同的机器。它会自行向 `inference-api.nousresearch.com` 发起 HTTPS 调用。 | 见下方第 2/3 层。 |

**要避免的陷阱**：不要向已经运行在 Hermes 内部的插件推销“通过 OAuth 接入
Portal”这一方案。该 LLM 调用已经通过 Hermes 的提供方配置完成认证。插件自己的
服务器认证（例如用于访问 OpenViking REST API 的 `OPENVIKING_API_KEY`）与
Portal 无关。

---

## 第 2 层——对于真正的外部应用，Portal 实际暴露了什么？

位于 `https://inference-api.nousresearch.com/v1` 的 Portal 是一个 OpenAI 兼容
推理端点。它**只接受 bearer token 认证**，方式为以下之一：

1. 来自 `portal.nousresearch.com → API Keys` 的**静态 API 密钥**，或
2. **x402 协议支付头**（Solana USDC，测试版，匿名，按请求计费）。

**没有通用 OAuth 2.0 授权服务器。** 没有可供第三方应用注册为客户端的
“Sign in with Nous Portal”SSO。浏览器登录 Portal 产生的共享 cookie 或会话，
不会扩展到同一台机器上的其他应用。

Hermes Agent 有一个*感觉*像 OAuth 的机制——`hermes login --provider nous`
打开浏览器，用户登录，令牌落到 `~/.hermes/auth.json`——但它是 **Hermes 专用的
浏览器流程**。底层产生的是 Hermes 用作 bearer 的凭据。它不是 Karakeep 等应用
可以实现客户端的公共 OAuth 提供方，因为从外部看它根本不是 OAuth 提供方。

---

## 第 3 层——能否在不改动 Portal 的情况下弥合差距？

可以。模式是**本地凭据代理（local credential-broker proxy）**。即使没有公开的
OAuth 流程，用户机器上的应用也可以：

1. 从 `~/.hermes/auth.json` 读取 Hermes 现有的 Portal 凭据。
2. 在 `http://localhost:NNNN/v1` 暴露一个本地 OpenAI 兼容端点。
3. 把传入请求转发到 `inference-api.nousresearch.com/v1`，并附上该 bearer。

然后让 Karakeep/OpenWebUI 等指向 `http://localhost:NNNN/v1`，并使用任意占位
密钥。用户永远不需要到处复制 Portal 密钥——代理依附于 Hermes 已持有的凭据。

在 Hermes 中可以放在哪里：

- `gateway/platforms/api_server.py` 是先例——它通过本地 OpenAI 兼容端点暴露
  智能体，但会走完整的智能体循环（包括工具调用等）。代理变体是**纯推理透传**：
  没有智能体循环，没有工具，只用用户存储的 Portal bearer 向上游转发
  `/chat/completions`。
- 约 150 行，作为新的网关适配器或 `plugins/` 下的插件。
- 令牌刷新：如果浏览器 OAuth 流程产生可刷新令牌，凭据池的刷新逻辑已经存在。
  如果是长期有效的静态 bearer，则更简单。

这确实有用，值得发布——它就是“让 $external_app 使用我的 Portal 订阅，而无需
复制粘贴密钥”的答案。

---

## Portal 上的真正 OAuth 提供方——何时值得推销？

只有当消费者是*另一个 Nous 第一方产品*（未来的 SDK、Nous 品牌扩展、需要按用户
委托的 Discord 机器人集成等）时才值得。把它当作“让 Karakeep 使用我的 Portal
订阅”的答案来推销，是在向用户兜售一个他们够不着的东西：即使 Portal 明天就上线
OAuth，Karakeep 的 LLM 提供方配置界面仍是 `base_url + bearer_token`，没有
OAuth 客户端、没有回调处理函数、没有令牌刷新。OpenAI 生态已标准化为静态
bearer，下游应用不会为了适配新的认证流程而重做配置界面。

今天真正能帮助用户、且 Portal 无需依赖第三方应用修改即可上线的功能：

- **有作用域、有名称、可撤销的 API 密钥**，带最后使用时间戳。它提供人们想从
  OAuth 获得的那类体验（撤销泄露的密钥、查看是什么在使用订阅、把密钥限定到
  特定模型），且采用所有现有应用都已支持的形态。
- **按密钥限流**，这样吵闹的应用会被限制，而不会吃掉用户留给 Hermes 本身的
  额度。

---

## 谈话要点速查表（Talking-points cheatsheet，供下次使用）

当用户问“$APP 能否使用我的 Portal 订阅”时：

1. 首先判断：是 Hermes 插件（运行在 Hermes 内），还是独立应用？如果是插件，
   它已经通过 Hermes 的提供方配置使用 Portal——到此为止。
2. 如果是独立应用：目前，请粘贴 Portal → API Keys 中的静态 API 密钥。
   Base URL 为 `https://inference-api.nousresearch.com/v1`。限流基于订阅层级，
   并按密钥应用。
3. 如果用户反驳“但我不想粘贴密钥”——那就是本地代理（local-broker-proxy）方案
   （第 3 层）。值得构建。这不是 Portal 侧 OAuth 路线图的问题。
4. 混合配置（“某些东西用 Portal，Hermes 智能体本身用 OpenRouter/Ollama
   Cloud”）完全受支持。Hermes 把智能体提供方 / 模型与工具侧 LLM 调用视为
   独立配置；你可以让它们各自指向不同的端点。

**关于 Tool Gateway 的说明**：Tool Gateway 公告中“无需单独账户、无需折腾
API 密钥”的宣传，特指当 Hermes 配置为使用 Portal 作为提供方时，Hermes Agent
的*工具*（网页搜索、浏览器、图像生成、TTS）经由 Portal 订阅流动。这**并不**
声称任意第三方应用会继承 Portal 认证。
