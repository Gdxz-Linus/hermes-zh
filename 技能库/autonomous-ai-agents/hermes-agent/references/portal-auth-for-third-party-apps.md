# Nous Portal——以订阅为第三方应用认证（Nous Portal — authenticating third-party apps against the subscription）

反复出现的用户问题：「应用 X（Karakeep、OpenWebUI、LibreChat、OpenViking、LangChain 流水线、n8n 流程等）能不能使用我的 Nous Portal 订阅，而不用我复制粘贴 API 密钥——最好是通过我已有的 Portal 登录？」

诚实的答案包含三个常被混为一谈的架构层面。在提出方案之前，先依次过一遍这三层。

---

## 第一层——这东西是 Hermes 插件，还是独立应用？

这是必须**最先**回答的问题。尤其是「OpenViking」这一情形，容易让智能体判断出错。

| 场景 | 它实际上是什么 | 认证路径 |
|---|---|---|
| **OpenViking 记忆插件**（目录：`hermes plugins install openviking`） | 运行**在 Hermes 进程内部**的代码。它的 LLM 调用走 Hermes 已配置好的提供方。 | 若用户的 Hermes 已配置为使用 Portal，则已在用 Portal，无需额外操作。`OPENVIKING_API_KEY` 是 OpenViking *服务端自身*的认证，不是 LLM 认证。 |
| **OpenViking 独立服务端**（独立容器） | 独立的上下文数据库服务。如果它自己会调用 LLM，那是另一个 HTTP 客户端。 | 与任何外部应用相同——见下文第二层/第三层。 |
| **Karakeep、n8n、LibreChat、OpenWebUI，以及任何自托管应用** | 不同进程，往往在不同机器上。自行向 `inference-api.nousresearch.com` 发起 HTTPS 调用。 | 见下文第二层/第三层。 |

**要避免的误区**：对一个已经运行在 Hermes 内部的插件，不要把「通过 OAuth 接入 Portal」当作解决方案。那次 LLM 调用已经由 Hermes 的提供方配置完成认证。插件自身的服务端认证（例如与 OpenViking REST API 通信用的 `OPENVIKING_API_KEY`）与 Portal 无关。

---

## 第二层——对于真正外部的应用，Portal 实际暴露了什么？

`https://inference-api.nousresearch.com/v1` 上的 Portal 是一个 OpenAI 兼容的推理端点。它**只接受 bearer 令牌认证**：要么

1. **来自 `portal.nousresearch.com → API Keys` 的静态 API 密钥**，要么
2. **x402 协议的支付头**（Solana USDC，测试版，匿名，按请求计费）。

**不存在通用的 OAuth 2.0 授权服务器。** 不存在第三方应用可以注册为客户端的「用 Nous Portal 登录」单点登录。也不存在浏览器登录 Portal 后能扩展到同一台机器上其他应用的共享 cookie 或会话。

Hermes Agent 有一样*看起来*像 OAuth 的东西——`hermes login --provider nous` 打开浏览器，用户登录，令牌落到 `~/.hermes/auth.json`——但那只是**Hermes 专属的浏览器流程**。底层上它产生的是一个 Hermes 当作 bearer 使用的凭据。它不是 Karakeep 之类的应用可以实现客户端的公共 OAuth 提供方，因为从外部看它根本不是一个 OAuth 提供方。

---

## 第三层——能否在不改动 Portal 的前提下补上这个缺口？

可以。做法是一个**本地凭据代理**。即使没有公共 OAuth 流程，用户机器上的应用也可以：

1. 从 `~/.hermes/auth.json` 读出 Hermes 现有的 Portal 凭据。
2. 在 `http://localhost:NNNN/v1` 暴露一个本地 OpenAI 兼容端点。
3. 把收到的请求带上该 bearer 转发到 `inference-api.nousresearch.com/v1`。

随后 Karakeep/OpenWebUI 等应用指向 `http://localhost:NNNN/v1`，并把代理自己的令牌当作 API 密钥（`hermes proxy start` 会打印该令牌，并以仅所有者可访问的方式保存在 `$HERMES_HOME/proxy_token`：POSIX 上为 0600，Windows 上该文件继承所在目录的权限）。在该配置档下，每次启动都复用文件中的令牌，直到文件被删除，除非由 `HERMES_PROXY_TOKEN` 固定一个。用户从不需要到处复制 Portal 密钥——代理直接使用 Hermes 已经持有的凭据。

这在 Hermes 里可以放在哪里：

- `gateway/platforms/api_server.py` 是先例——它通过本地 OpenAI 兼容端点暴露智能体，但会走完整的智能体循环（包含工具调用）。代理版本则是**纯推理透传**：没有智能体循环，没有工具，只把 `/chat/completions` 附上用户已保存的 Portal bearer 转发到上游。
- 约 150 行，作为新的网关适配器，或 `plugins/` 下的一个插件。
- 令牌刷新：如果浏览器 OAuth 流程产出可刷新的令牌，凭据池的刷新逻辑已经存在。如果只是长期静态 bearer，那就更简单。

这确实有用，值得发布——它就是「让 $external_app 使用我的 Portal 订阅而不用复制粘贴密钥」这个问题的答案。

---

## Portal 上真正的 OAuth 提供方——什么时候值得提议？

只有当消费方是*另一个 Nous 自家产品*时（未来的 SDK、Nous 品牌扩展、需要按用户委托的 Discord 机器人集成等）。把它当作「让 Karakeep 使用我的 Portal 订阅」的答案来提议，就是向用户推销一个到不了他们手上的东西：即使 Portal 明天就上线 OAuth，Karakeep 的 LLM 提供方配置界面也只是 `base_url + bearer_token`，没有 OAuth 客户端、没有回调处理、没有令牌刷新。OpenAI 生态已经标准化在静态 bearer 上，下游应用不会为了适配新的认证流程而重做他们的配置交互。

今天真能帮到用户、且 Portal 不依赖第三方应用改动就能上线的功能：

- **有作用域、有名称、可吊销的 API 密钥**，附带最近使用时间。这正是人们期望从 OAuth 获得的体验（吊销泄露的密钥、看到是什么在用订阅、把密钥限定到特定模型），而形式是每个现有应用都已支持的。
- **按密钥的速率限制**，这样一个吵闹的应用能被限住，而不会吃掉用户留给 Hermes 自身的余量。

---

## 要点速查（供下次使用）

当用户问「$APP 能不能使用我的 Portal 订阅」：

1. 首先判断：是 Hermes 插件（运行在 Hermes 内部）还是独立应用？如果是插件，它已经通过 Hermes 的提供方配置在用 Portal——到此结束。
2. 如果是独立应用：目前从 Portal → API Keys 粘贴静态 API 密钥。Base URL 为 `https://inference-api.nousresearch.com/v1`。速率限制按订阅档位计算，按密钥生效。
3. 如果用户反驳「但我不想粘贴密钥」——那就是本地代理这一答案（第三层）。值得构建。不是 Portal 侧的 OAuth 路线图问题。
4. 混合配置（「某些事用 Portal，Hermes 智能体自身用 OpenRouter/Ollama Cloud」）完全受支持。Hermes 把智能体的提供方/模型与工具侧的 LLM 调用视为互相独立的配置；你可以把它们各自指向不同端点。

**关于工具网关（Tool Gateway）的说明**：Tool Gateway 公告中「没有独立账号、不必来回倒腾 API 密钥」的说法，特指 Hermes Agent 的*工具*（网页搜索、浏览器、图像生成、TTS）在 Hermes 被配置为以 Portal 作为提供方时经由 Portal 订阅流动。它**不是**在声称任意第三方应用会继承 Portal 认证。
