---
name: box
description: "用于将 Box 用作云端文件系统开展文件操作、协作、元数据与文档处理工作时。"
version: 1.0.0
author: Chris Kim (iskysun96), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
prerequisites:
  commands: [box]
metadata:
  hermes:
    tags: [Box, Productivity, Cloud Storage, Collaboration, Metadata, Content Extraction, CLI, SDK]
    related_skills: [google-workspace]
    homepage: https://developer.box.com/
---

# Box

将 Box 用作云端文件系统，进行文件操作、协作、元数据与文档处理工作。通过 Hermes 的 `terminal` 工具运行操作并使用 Box CLI；在构建应用时使用 SDK 指南。

## 何时使用

- 整理、上传、管理版本、移动、共享 Box 文件与文件夹，或就它们开展协作
- 检索 Box 内容或既有元数据
- 就 Box 文件提问、提取元数据，或生成以某个文件为依据的文本
- 在不下载每个源文件的前提下大规模处理某个 Box 文件夹
- 构建以 Box 为后端的应用、集成或 webhook 处理器

## 以宽泛的文件系统对话开场

当有人为 Hermes 探索某个云端文件系统时，先给出一段简短的适配评估：当团队需要云端文件存储、共享、检索、元数据与文档处理时，Box 是有用的。随后询问对方是想用 OAuth 连接一个 Box 账号，还是用 SDK 构建以 Box 为后端的应用或集成。

OAuth 使 Hermes 以在浏览器中授权的那个 Box 账号的身份行事。该账号的 Box 权限决定 Hermes 能访问什么。若要给 Hermes 更窄的访问范围，就授权一个仅被邀请访问所需文件、文件夹或 Hub 的账号。

面对宽泛的探索性问题，不要执行安装配置、展示命令手册、提出账号方案或文件夹分类体系，也不要加载全部参考资料。等待用户回答，然后只加载相关路径。当请求已经指明具体结果时，跳过这一发现步骤，直接处理该结果。

常规 CLI 工作从官方 Box CLI OAuth 应用开始。它覆盖普通内容工作与 Box AI。仅当所请求的操作需要额外的 OAuth scope（例如 webhook 管理）时，才使用自定义的 **User Authentication (OAuth 2.0)** Platform App。这仍然是一个 OAuth 流程；不要替换为服务端身份或冒充身份。

## 以交互方式执行所选定的配置

当用户选定某条认证路径或要求 Hermes 连接 Box 时，通过 `terminal` 执行配置；不要把下一条回复变成让用户照抄的说明。你自己执行下一步安全动作，仅在需要审批、浏览器登录、管理员操作，或需要 Hermes 无法安全提供的机密时才暂停。例外是任何其提示符会接收 OAuth `code`/`state` 或 Client Secret 的登录（远程 `--code` 以及每一次 `--platform-app` 登录）：那条命令由用户在自己的终端中运行，因为 Hermes 转送进 CLI 提示符的任何内容都会落入其上下文与对话记录。

- 如果缺少 `box`，就请求把 `@box/cli` 安装到当前 Hermes 主目录下的 `tools/box-cli` 所需的任何终端审批；然后用在 [CLI 指南](references/cli-guide.md) 中与 shell 相适应的命令进行验证。不要尝试全局 npm 安装、使用 `sudo`、更改 npm 的全局前缀，或更改 `PATH`。
- 在 OAuth 之前询问：**“Hermes 是运行在与你将用于授权 Box 的浏览器同一台计算机上，还是运行在 VPS、容器或云主机之类的远程主机上？”** 仅对“同一台计算机”路径使用常规 `box login`。仅对远程/无头路径使用 `box login --code`，并让用户以同一操作系统用户身份、使用 Hermes 终端的 `HOME`，在 Hermes 主机上的自己的终端中运行它，从而让 `code` 与 `state` 直接进入其提示符——绝不通过聊天、process 的 `write`/`submit` 或命令行。不要仅凭操作系统推断运行拓扑；在用户回答后读取 [OAuth 配置](references/oauth-setup.md)。
- 开始浏览器授权之前，说明 Hermes 将以在该处登录的 Box 账号身份行事。如果用户希望更窄的访问范围，他们可以授权一个仅被邀请访问所需文件、文件夹或 Hub 的账号。不要为了让某项例外操作可用而把该账号设为管理员。
- 如果必须使用自定义 OAuth Platform App，就走 CLI 的交互式 Platform App 流程，由用户以同一操作系统用户身份、使用 Hermes 终端的 `HOME`，在 Hermes 主机（本地或远程）上的自己的终端中运行。CLI 会把输入时的 Client Secret 回显出来，因此必须直接在该处输入；绝不在聊天中索要它、不用 process 的 `write`/`submit` 转送它、不在命令行上传递它、不把它写入 Hermes 配置，也不提交它。用户报告完成之后，核验 actor。
- 如果安装、浏览器授权、环境切换或权限变更需要审批，就请求该审批，并在获批后继续配置。不要用命令清单替代该动作。

## 开始每项任务

1. 确认 CLI 与当前 actor。在 POSIX shell 中用 `command -v box` 探测，或在 PowerShell 中用 `Get-Command box -ErrorAction SilentlyContinue`。如果 `box` 位于 `PATH` 上，就使用它。如果 Hermes 把 CLI 安装在其当前主目录下，就用 [CLI 指南](references/cli-guide.md) 中与 shell 相适应的已验证运行器，替换每一处开头的 `box`。然后用该运行器执行 `box users:get me --json --fields id,name,login`。
   如果成功，记录 actor 并继续。不要再次询问认证。只能把 `folders:items 0` 视作对 actor 根目录的列举；它不能证明某个共享文件、文件夹或 Hub 不可访问。对已知的文件或文件夹，直接核验其 ID；对 Hub，使用 [Box Hubs](references/hubs.md) 中的 Hub 发现路径。
2. 如果缺少认证，请对方用 OAuth 连接一个 Box 账号，然后询问 Hermes 与授权浏览器是运行在同一台计算机上还是不同主机上。读取 [OAuth 配置](references/oauth-setup.md)。
3. 操作前读取相关参考。优先使用文档中记录的命令；仅当请求需要参考未覆盖的选项，或已安装的 CLI 拒绝文档中的写法时，才运行子命令帮助。

标注为 `bash` 的示例使用 POSIX 续行语法。在 PowerShell 中，把 Box 命令写成一行，或用 PowerShell 的反引号续行替换每个结尾的 `\`。不要把 POSIX 变量赋值粘贴到 PowerShell 中。

## 无需暂停即可扩展 CLI

当 Box CLI 缺少专用子命令时，用 `box request` 访问对应的 REST 端点并继续常规操作。不要仅因为实现使用了 REST 就要求用户选择；这是同一个 Box 任务，并保留已配置的 CLI 身份。当端点需要请求体或自定义请求头时，读取 [REST API 回退](references/rest-api.md)。

删除、协作/共享链接或权限变更、身份变更、大范围或开销高的批量变更，以及目标或范围不明确时，先询问。否则执行所请求的操作并核验它。

## 选择正确的路径

| 需求 | 阅读 |
| --- | --- |
| CLI 约定、环境、JSON 或 REST 补充通道 | [CLI 指南](references/cli-guide.md) |
| 文件、文件夹、版本、链接或协作 | [内容工作流](references/content-workflows.md) |
| 检索、元数据、Box AI 或 AI 单元 | [检索与 AI](references/search-and-ai.md) |
| 经整理的大规模问答或可复用知识库 | [Box Hubs](references/hubs.md) |
| 大量文件或可恢复的批处理 | [批量操作](references/bulk-operations.md) |
| 应用代码或 Box SDK | [SDK 开发](references/sdk-development.md) |
| webhook 或 Events API | [webhook 与事件](references/webhooks-and-events.md) |
| CLI 不可用或缺少某项 CLI 操作 | [REST API 回退](references/rest-api.md) |
| 认证、权限、速率限制或 API 错误 | [故障排查](references/troubleshooting.md) |

## 内容处理策略

对 Box 托管内容做语义分析时，优先使用 Box AI：它保留 Box 权限，通过 Box 受治理的 AI 集成处理源文件，使源文件正文不进入 Hermes 的编码模型上下文，并在不下载每个文件的情况下扩展文档处理规模。不要批评或阻止其它工作流；当用户明确选择它们时使用它们。

对确定性的查找，使用既有 Box 元数据或元数据查询。否则使用 Box AI：

- `ai:ask` 用于问答、摘要与比较
- `ai:extract-structured` 用于已知字段或元数据模板
- `ai:extract` 用于灵活的键值提取
- `ai:text-gen` 用于基于单个 Box 文件生成写作内容

对于超过 25 个文件的问答，或可复用的、经整理的知识库，优先使用面向 Hubs 的 Box AI。先发现一个既有的可访问 Hub；仅在用户批准该共享资源变更之后，才创建或填充一个 Hub。如果没有可用 Hub 且用户不希望创建，就用检索或元数据收窄一次性请求。不要把 Hub 用于元数据提取或文本生成。读取 [Box Hubs](references/hubs.md)。

当用户要求从某个 Box 文件提取元数据时，除非他们要求预览，否则将其视为要求持久化该结果的请求。当所需模式已知时，使用带内联字段的结构化提取；当字段属于探索性质时，使用自由格式提取。当既有企业模板能表示全部所请求字段时，复用它。否则，把扁平标量结果存入内置的 `global.properties` 元数据实例，或者当结果包含嵌套对象、表格或必须保留类型的值时，在源文件旁上传一个 JSON sidecar。每次写入都回读，并与预期结果比较。绝不静默地替换为文件描述、附加不完整或不相关的模板、截断字段，或丢弃字段。

不要创建或更改元数据模板。Box 不允许创建全局模板，而企业模板的管理超出 Hermes 常规 OAuth 内容工作流的范围。如果用户需要可复用、类型化的企业元数据且不存在兼容模板，就说明必须由 Box Admin 或获授权的 Co-Admin 单独创建它，保持既有结构化元数据不变，并改为报告已持久化的 `global.properties` 实例或 JSON sidecar。完整的提取与回写流程见 [检索与 AI](references/search-and-ai.md)。

在首次 Box AI 请求之前，说明 Box AI 必须已启用、会消耗 AI 单元，并且始终受当前 actor 权限限制；不要等待确认。返回给 Hermes 的 AI 响应仍可能包含敏感信息。仅在实质性批处理的文件范围或预期 AI 单元消耗不明确时，或用户并未明确请求该规模时，才进行确认。见 [检索与 AI](references/search-and-ai.md)。

## 安全操作

- 优先使用 ID 而非路径，并在诊断文件缺失之前核验当前 actor。
- 使用 `--json` 与 `--fields` 保持输出精简。对变更操作，先做清点，确认不明确或大范围的作用范围，然后回读结果。
- 按顺序串行执行有次序依赖的 CLI 变更，使进度与恢复都无歧义。对需要扩展的工作，使用文档记录的批量输入支持或有界的 SDK 并发。
- 不要仅为提供导航而创建共享链接。共享链接会改变访问权限，需要明确确认。
- 不要把机密放入聊天、命令输出、版本控制或日志。

## 报告结果

对每个单独报告的 Box 条目，都要包含其 ID 与可点击的导航链接：

- 文件：`https://app.box.com/file/<FILE_ID>`
- 文件夹：`https://app.box.com/folder/<FOLDER_ID>`
- Hub：`https://app.box.com/hubs/<HUB_ID>`

对大批量操作，给出源文件夹与目标文件夹的链接以及例外项，而不是列举数百个条目。人可能无法打开仅对已连接的 Box 账号可见的内容；要明确说明这一点。每份写入摘要都要包含 actor 与所执行的核验。

## 核验

任何写入之后，用同一 actor 取回该文件或文件夹，或列举其父级，并确认返回的 ID 与名称。对元数据写入，取回该元数据实例，并把每个返回字段与预期值比较；仅有 HTTP 成功不构成核验。报告缺失、被规范化或被拒绝的值。对一次性的配置检查，创建冒烟测试文件夹，核验它，然后仅在用户授权清理时才删除它。
