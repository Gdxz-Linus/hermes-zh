# 原生 MCP 客户端（Native MCP Client）

Hermes Agent 内置 MCP 客户端，启动时连接 MCP 服务器、发现其工具，并把它们作为一等工具直接提供给智能体调用。不需要任何桥接命令行——MCP 服务器提供的工具与 `terminal`、`read_file` 这类内置工具并列出现。

## 什么时候用

凡是你想做到以下任一时使用：
- 连接 MCP 服务器，在 Hermes Agent 内使用它们的工具
- 通过 MCP 引入外部能力（文件系统访问、GitHub、数据库、各类 API）
- 运行本地基于 stdio 的 MCP 服务器（npx、uvx 或任意命令）
- 连接远程 HTTP/StreamableHTTP MCP 服务器
- 让 MCP 工具被自动发现，且在每个对话里都可用

若只是想在终端里临时、一次性调用某个 MCP 工具而不做任何配置，请看 `mcporter` 技能。

## 前置条件

- **MCP 的 Python 依赖** —— 标准 PM 安装通过 `all` 附加组已经包含。用 PM 添加 `mcp` 附加组。
- **Node.js** —— 基于 `npx` 的 MCP 服务器（多数社区服务器）需要
- **uv** —— 基于 `uvx` 的 MCP 服务器（Python 编写的服务器）需要

安装 MCP SDK：

```bash
python -c "import pm; pm.sync_venv(['mcp'], explicit=True)"
```

## 快速开始

在 `~/.hermes/config.yaml` 的 `mcp_servers` 键下添加 MCP 服务器：

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]
```

重启 Hermes Agent。启动时它会：
1. 连接到该服务器
2. 发现可用工具
3. 以 `mcp_time_*` 为前缀注册它们
4. 注入到所有平台工具集

之后就能自然地使用这些工具——直接让智能体取当前时间即可。

## 配置参考

`mcp_servers` 下每一项都是「服务器名 → 其配置」的映射。传输类型有两种：**stdio**（基于 command）与 **HTTP**（基于 url）。

### Stdio 传输（command + args）

```yaml
mcp_servers:
  server_name:
    command: "npx"             # (required) executable to run
    args: ["-y", "pkg-name"]   # (optional) command arguments, default: []
    env:                       # (optional) environment variables for the subprocess
      SOME_API_KEY: "value"
    timeout: 120               # (optional) per-tool-call timeout in seconds, default: 120
    connect_timeout: 60        # (optional) initial connection timeout in seconds, default: 60
```

### HTTP 传输（url）

```yaml
mcp_servers:
  server_name:
    url: "https://my-server.example.com/mcp"   # (required) server URL
    headers:                                     # (optional) HTTP headers
      Authorization: "Bearer sk-..."
    timeout: 180               # (optional) per-tool-call timeout in seconds, default: 120
    connect_timeout: 60        # (optional) initial connection timeout in seconds, default: 60
```

### 全部配置项

| 配置项 | 类型 | 默认值 | 说明 |
|-------------------|--------|---------|---------------------------------------------------|
| `command` | string | -- | 要运行的可执行文件（stdio 传输，必填） |
| `args` | list | `[]` | 传给该命令的参数 |
| `env` | dict | `{}` | 为子进程额外设置的环境变量 |
| `url` | string | -- | 服务器地址（HTTP 传输，必填） |
| `headers` | dict | `{}` | 每次请求附带的 HTTP 头 |
| `timeout` | int | `120` | 单次工具调用的超时秒数 |
| `connect_timeout` | int | `60` | 首次连接与发现阶段的超时秒数 |

注意：一个服务器配置必须有 `command`（stdio）或 `url`（HTTP）其中之一，不能两者都有。

## 工作原理

### 启动时发现

Hermes Agent 启动时，工具初始化阶段会调用 `discover_mcp_tools()`：

1. 从 `~/.hermes/config.yaml` 读取 `mcp_servers`
2. 为每个服务器在独立的后台事件循环中建立连接
3. 初始化 MCP 会话并调用 `list_tools()` 发现可用工具
4. 把每个工具注册进 Hermes 的工具注册表

### 工具命名约定

MCP 工具按以下模式注册：

```
mcp_{server_name}_{tool_name}
```

为兼容大模型 API，名称中的连字符与点会替换成下划线。

示例：
- 服务器 `filesystem`、工具 `read_file` → `mcp_filesystem_read_file`
- 服务器 `github`、工具 `list-issues` → `mcp_github_list_issues`
- 服务器 `my-api`、工具 `fetch.data` → `mcp_my_api_fetch_data`

### 自动注入

发现完成后，MCP 工具会自动注入到所有 `hermes-*` 平台工具集（CLI、Discord、Telegram 等）。这意味着 MCP 工具在每个对话里都可用，无需额外配置。

### 连接生命周期

- 每个服务器作为长期存活的 asyncio Task 运行在一个后台守护线程里
- 连接在整个智能体进程生命周期内保持
- 连接断开时自动重连，采用指数退避（最多重试 5 次，退避上限 60 秒）
- 智能体关闭时，所有连接被优雅关闭

### 可重复执行

`discover_mcp_tools()` 可重复执行——多次调用只会连接尚未连接的服务器。连接失败的服务器会在后续调用中重试。

## 传输类型

### Stdio 传输

最常见的传输方式。Hermes 把 MCP 服务器作为子进程拉起，通过 stdin/stdout 通信。

```yaml
mcp_servers:
  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/home/user/projects"]
```

该子进程继承一个**经过过滤的**环境（见下文安全一节），再加上你在 `env` 里显式指定的变量。

### HTTP / StreamableHTTP 传输

用于远程或共享的 MCP 服务器。要求所装的 `mcp` 包包含 HTTP 客户端支持（`mcp.client.streamable_http`）。

```yaml
mcp_servers:
  remote_api:
    url: "https://mcp.example.com/mcp"
    headers:
      Authorization: "Bearer sk-..."
```

如果你安装的 `mcp` 版本不支持 HTTP，该服务器会以 ImportError 失败，其他服务器照常工作。

## 安全

### 环境变量过滤

对于 stdio 服务器，Hermes **不会**把你的完整 shell 环境传给 MCP 子进程。只继承以下安全基线变量：

- `PATH`、`HOME`、`USER`、`LANG`、`LC_ALL`、`TERM`、`SHELL`、`TMPDIR`
- 任意 `XDG_*` 变量

其余所有环境变量（API 密钥、令牌、机密）一律排除，除非你通过 `env` 配置项显式加入。这防止凭据意外泄露给不可信的 MCP 服务器。

```yaml
mcp_servers:
  github:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      # Only this token is passed to the subprocess
      GITHUB_PERSONAL_ACCESS_TOKEN: "ghp_..."
```

### 错误信息中的凭据剥离

MCP 工具调用失败时，错误信息里任何类似凭据的模式都会在展示给模型之前被自动脱敏。覆盖：

- GitHub 个人访问令牌（`ghp_...`）
- OpenAI 风格密钥（`sk-...`）
- Bearer 令牌
- 对 `token`、`key`、`API_KEY`、`password`、`secret` 这类名称的通用赋值

## 排障

### 「MCP SDK not available -- skipping MCP tool discovery」

`mcp` Python 包没装。安装方式：

```bash
python -c "import pm; pm.sync_venv(['mcp'], explicit=True)"
```

### 「No MCP servers configured」

`~/.hermes/config.yaml` 里没有 `mcp_servers` 键，或该键为空。至少加一个服务器。

### 「Failed to connect to MCP server 'X'」

常见原因：
- **找不到命令**：`command` 指定的可执行文件不在 PATH 上。确认 `npx`、`uvx` 或相应命令已安装。
- **找不到包**：对 npx 服务器，npm 包可能不存在，或需要在 args 里加 `-y` 以自动安装。
- **超时**：服务器启动耗时过长。调大 `connect_timeout`。
- **端口冲突**：对 HTTP 服务器，可能是地址不可达。

### 「MCP server 'X' requires HTTP transport but mcp.client.streamable_http is not available」

括号中的原因（若有）是该导入自身的错误。瞬时故障（两个线程同时导入 SDK，或升级过程中依赖正处于替换中途）会在下一次连接尝试时重试，因此无需重启即可恢复。若该错误持续存在，说明 MCP 依赖已损坏，用 PM 重建记录在案的环境：

```bash
hermes pm repair
```

### 工具不出现

- 确认该服务器写在 `mcp_servers` 下（不是 `mcp` 或 `servers`）
- 确认 YAML 缩进正确
- 查 Hermes Agent 启动日志里的连接信息
- 工具名带 `mcp_{服务器}_{工具}` 前缀——按这个模式去找

### 连接反复断开

客户端最多重试 5 次，采用指数退避（1s、2s、4s、8s、16s，上限 60 秒）。如果服务器根本不可达，5 次后放弃。请检查服务器进程与网络连通性。

### stdio 运行器的传递依赖损坏（uv tool run）
若某个以独立工具形式打包的 Python MCP 服务器在导入阶段崩溃（例如 `free-search-mcp==0.13.1` 因 `selectolax` 1.0 弃用 `selectolax.parser.HTMLParser` 而崩溃）：
- 到 PyPI 查上游是否已发布修复该版本锁定的新版本（`free-search-mcp==0.14.1` 锁定 `selectolax==0.4.13`）；
- 或在 `config.yaml` 的 `uv tool run` 参数里追加 `--with "<依赖><版本>"`。
- 在终端里手动跑一次启动命令，确认 `returncode == 0` 且 stderr 干净。

### 判定一个目录是 MCP 服务器还是插件
`$HERMES_HOME/plugins/<名>/` 下的目录不一定都是插件（MCP 服务器也可以放这里，但机制完全不同）：

| 特征 | 是插件 | 是 MCP 服务器入口 |
| :--- | :--- | :--- |
| 有 `plugin.yaml` | 有 | 无 |
| 登记在 `config.yaml` 的 `plugins.enabled` | 有 | 无 |
| 登记在 `config.yaml` 的 `mcp_servers` | 无 | 有 |
| 加载方式 | Hermes 插件系统发现后 `register(ctx)` | 由 `mcp_servers.command` 启动子进程 |

两项登记都不满足的目录，就不是插件。回答用户「这个目录是做什么的」这类问题时，先看这两个登记点，不要凭目录位置推断。

### 验证 MCP 服务器真的能工作
不要凭「目录里有文件」或「配置里写了」就宣称可用，也不要凭日志里出现过报错就说它坏了。判据是三项：

1. 启动日志有注册行：`grep "MCP server '<名>'" logs/agent.log | tail -3`，应出现 `registered N tool(s): ...` 并列出工具名；
2. 实际调用一次工具，看返回内容真实可用；
3. 检查 stderr 有无回溯。只看 stdout 会漏。

**收尾阶段的报错不等于运行期不可用。** 实测某包（`free-search-mcp`）只在「调用过浏览器渲染引擎后关闭 stdin」时崩，而正常调用与关闭都干净。遇到这种「只在退出路径报错」的上游缺陷，正确做法是写一个自定义入口（自己持有一个事件循环，不经官方 `run()`），而不是把整个服务器判为不可用：

```python
# 官方入口（0.14.1 仍有此问题）
try:
    mcp.run()                     # 事件循环 A
finally:
    anyio.run(pool.shutdown)      # 新建循环 B，资源属于循环 A → RuntimeError
    anyio.run(cache.close)

# 自定义入口
asyncio.run(_serve())
    await mcp.run_stdio_async()
    finally:
        await pool.shutdown()     # 与启动同一个循环
        await cache.close()
```

然后在 `config.yaml` 里把 `args` 指向这个入口脚本（而不是官方包默认入口）：

```yaml
mcp_servers:
  search:
    command: C:/Users/<用户>/AppData/Local/hermes/bin/uv.exe
    args: [tool, run, --from, free-search-mcp==0.14.1, python, <自定义入口绝对路径>]
    connect_timeout: 180.0
    enabled: true
```

### 备份范围：只备份自写的入口脚本，不备份外部包本体

外部包本体在 uv 缓存（`~/AppData/Local/uv/cache/archive-v0/<hash>/`），版本钉在 `config.yaml`，新机器联网即拉，备份它没意义；而自写的入口脚本无上游、丢了无处可取，必须随插件备份一起保存。

移植到新机器时，在那份说明里写清「首次启动需联网拉包」，避免用户以为整套资产純离线可用。

### 外部包的安装应写进部署脚本，而不是只写在文档里

决定了「包本体不备份」，紧接着的问题就是「新机器怎么装上」。只在说明里写一句「需联网」等于把手工步骤留给用户，移植流程就断了。正确做法是给部署脚本加一个显式开关，由脚本完成安装并自证成功。

脚本要满足四点：

1. **版本号从 `config.yaml` 读，不硬编码**。包规格就写在 `mcp_servers.<名>.args` 的 `--from` 后面，用 `re.search(r"^\s*-\s*(<包名>[^\s\n]*)\s*$", text, re.M)` 抠出来。硬编码会在改配置后静默装错版本，而且报告仍是「安装成功」。
2. **用 `uv tool run --from <规格> python -c "import <模块>"` 作为安装兼验证**。这一条命令既完成拉包，又证明模块可导入；返回码 0 且 stdout 有输出才算成功。不要只跑 `uv pip install` 就宣称装好。
3. **失败时给出三条具体排查方向**：网络能否访问 PyPI、国内镜像 `set UV_INDEX_URL=https://pypi.tuna.tsinghua.edu.cn/simple`、代理 `set HTTPS_PROXY=...`。国内网络环境下第一条基本走不通，只报「安装失败」用户无从下手。
4. **安装失败不阻断其余部署**。配置与插件应先落地，MCP 包单独重试（`--install-mcp` 可重复执行），脚本末尾提示「修好网络后单独重试」。把整批部署回滚掉反而要重来一遍。

脚本定位 `uv` 的顺序：`$HERMES_HOME/bin/uv.exe` → PATH。Hermes 安装时自带，找不到说明安装不完整，此时应直接报告而不是回落到 `pip`。

### 核对 PyPI 上有没有新版，直接读 JSON 接口

```bash
curl -s https://pypi.org/pypi/<包名>/json
```

返回体里 `info.version` 是最新版本，`releases` 是全部版本到文件的映射，可直接看每个版本的体积判断是否只是元数据变更。用这个接口比翻网页快，也不受前端渲染影响。

**不要因为发现新版就直接升**：自定义入口脚本是针对特定版本的上游缺陷写的，新版内部结构可能已变。升级顺序固定为「改 `config.yaml` 的版本号 → 跑安装命令 → 重启网关确认 `registered N tool(s)` 条目数不变 → 失败则回退版本号」。条目数或工具名有变化，说明新版改了接口，入口脚本要跟着改。

### 测试部署脚本时先确认 `--check` 的语义，否则会误触发真实部署

部署脚本通常同时支持「只检查」与「实际部署」，两者的差别只在一个 flag。以 `--only <部分>` 单独试运行时报错最少、看起来像在试跑，实际是真实部署。**验证新加的分支一律显式带上 `--check`**（或该脚本约定的 dry-run flag），并在脚本的帮助文本里把无 flag 时的默认行为写清楚。

### 工具优先级与路由纪律
不要用「操作类的工具路由规则」污染 `SOUL.md` 或系统提示（例如「优先用 MCP 检索而不是内置的 web_search」）。操作优先级应当放在代码里：
- 用一个 `pre_tool_call` 插件钩子，在主 MCP 服务器健康时拦截次要工具；
- 让 `SOUL.md` 严格限定在身份、语言规范与脚本生成不变量上。

## 示例

### 时间服务器（uvx）

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]
```

会注册 `mcp_time_get_current_time` 这类工具。

### 文件系统服务器（npx）

```yaml
mcp_servers:
  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/home/user/documents"]
    timeout: 30
```

会注册 `mcp_filesystem_read_file`、`mcp_filesystem_write_file`、`mcp_filesystem_list_directory` 这类工具。

### 带认证的 GitHub 服务器

```yaml
mcp_servers:
  github:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      GITHUB_PERSONAL_ACCESS_TOKEN: "${GITHUB_PERSONAL_ACCESS_TOKEN}"
    timeout: 60
```

`${VAR}` 占位符在服务器连接时从环境（含 `~/.hermes/.env`）解析，因此令牌本身永远不会留在 `config.yaml` 里。

会注册 `mcp_github_list_issues`、`mcp_github_create_pull_request` 等工具。

### 远程 HTTP 服务器

```yaml
mcp_servers:
  company_api:
    url: "https://mcp.mycompany.com/v1/mcp"
    headers:
      Authorization: "Bearer ${COMPANY_API_KEY}"
      X-Team-Id: "engineering"
    timeout: 180
    connect_timeout: 30
```

### 多服务器

```yaml
mcp_servers:
  time:
    command: "uvx"
    args: ["mcp-server-time"]

  filesystem:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed/dir"]

  github:
    command: "npx"
    args: ["-y", "@modelcontextprotocol/server-github"]
    env:
      GITHUB_PERSONAL_ACCESS_TOKEN: "${GITHUB_PERSONAL_ACCESS_TOKEN}"

  company_api:
    url: "https://mcp.internal.company.com/mcp"
    headers:
      Authorization: "Bearer ${COMPANY_API_KEY}"
    timeout: 300
```

所有服务器的所有工具会同时注册并可用。每个服务器的工具都带各自名称前缀，避免冲突。

## 采样（服务器发起的模型请求）

Hermes 支持 MCP 的 `sampling/createMessage` 能力——MCP 服务器可以在工具执行过程中，通过智能体请求一次模型补全。这支撑了「智能体在环」的工作流（数据分析、内容生成、决策）。

采样**默认开启**。按服务器配置：

```yaml
mcp_servers:
  my_server:
    command: "npx"
    args: ["-y", "my-mcp-server"]
    sampling:
      enabled: true           # default: true
      model: "gemini-3-flash" # model override (optional)
      max_tokens_cap: 4096    # max tokens per request
      timeout: 30             # LLM call timeout (seconds)
      max_rpm: 10             # max requests per minute
      allowed_models: []      # model whitelist (empty = all)
      max_tool_rounds: 5      # tool loop limit (0 = disable)
      expose_client_tools: false # advertise extended sampling.tools capability
      log_level: "info"       # audit verbosity
```

服务器还可以在采样请求里带上 `tools`，以实现多轮、带工具增强的工作流。`max_tool_rounds` 配置用于防止工具调用陷入无限循环。除非设置 `expose_client_tools: true`，Hermes 不会声明支持扩展的 `sampling.tools` 客户端能力，因为某些严格的 MCP 服务器会在初始化阶段拒绝未知的采样子能力。多数服务器只需要普通采样；仅当服务器明确支持采样工具回调时才开启 `expose_client_tools`。逐服务器的审计指标（请求数、错误数、token 数、工具使用次数）可通过 `get_mcp_status()` 查看。

对不可信的服务器，用 `sampling: { enabled: false }` 关闭采样。

## 备注

- 从智能体角度看，MCP 工具是同步调用，但实际运行在专门的后台事件循环上，是异步的
- 工具结果以 JSON 返回，形式为 `{"result": "..."}` 或 `{"error": "..."}`
- 原生 MCP 客户端与 `mcporter` 相互独立——两者可以同时使用
- 服务器连接是持久的，在同一智能体进程内的所有对话之间共享
- 增删服务器需要重启智能体（目前没有热重载）
