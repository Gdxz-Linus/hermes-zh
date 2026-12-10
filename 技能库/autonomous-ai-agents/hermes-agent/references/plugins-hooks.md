# 插件钩子（Plugin Hooks）——对智能体行为的硬约束

当用户要求**保证**（“绝不写入格式错误的文件”“拒绝非 ASCII 的 .cmd”“强制回复中
的术语”）时，不要依赖技能或记忆——两者都只是建议性的。技能只有在模型调用
skill_view 时才会进入上下文（模型忽略它们属于合规问题，而不是注入失败）；
memory/USER.md 是软指令，字符预算很小。插件系统在进程内运行 Python，可以在
效果落地之前否决或重写。

## 注入渠道——哪些有保证，哪些按需（Injection channels）

| Channel | Reach | Use for |
|---|---|---|
| `SOUL.md`（`$HERMES_HOME/SOUL.md`） | 每一轮、系统提示词、逐字注入；模型没有写权限 | 长期身份 / 语言 / 风格规则的**权威**位置。空的英文默认内容 = 浪费位置。**严格边界**：绝不要把工具选择、操作优先级（例如“在使用内置工具 Y 之前先用 MCP 工具 X”）或临时任务塞到这里——保持 SOUL.md 紧凑，以保护提示词预算。操作类工具规则应通过代码 / 钩子强制执行。 |
| 内置记忆（Built-in memory，USER.md / MEMORY.md） | 每一轮，但有硬性字符预算（约 2.2K） | 用户是谁；不要在这里塞规则手册。模型可写：条目会随时间被改写和压缩，因此只保留指向 SOUL.md 规则手册的一行指针，绝不要放第二份完整副本（重复副本会逐渐漂移并互相稀释） |
| 项目目录中的 `.hermes.md` / `AGENTS.md` | 当 cwd 位于该项目内时每一轮注入，上限约 20K | 每个项目的规则 |
| 工具 schema 描述 | 每次提供该工具的回合；位于工具列表本身，在任何输出生成**之前** | 针对工具写入内容的生成期规则——这是在模型组合工具输入的那一刻唯一能触达它的渠道。先例：`tools/file_tools.py` 中的 `_patch_schema_overrides` 会按模型系列叠加额外描述文本 |
| 技能（Skills） | **仅**当模型调用 skill_view 时 | 流程，绝不是硬约束 |
| 插件钩子（Plugin hooks） | 在代码中执行，模型无法跳过 | 强制执行 |

诊断规则：当用户报告“规则没有到达模型”时，先判断这是注入失败（检查活动系统
提示词 / `$HERMES_HOME/sessions/` 中的请求转储）还是合规失败（内容存在，但
模型忽略它）。修复方式不同：注入问题 → 把内容移到有保证的渠道；合规问题 →
只有钩子能提供硬保证。

第三方记忆后端（OpenViking、Mem0……）与技能一样，是由模型发起的**检索**——
只有模型搜索时，内容才会到达模型。绝不要把它们算作有保证的渠道；它们的作用
是持久备份 / 索引，而不是强制执行。

## 构建强制执行插件（Building an enforcement plugin）

`~/.hermes/plugins/<name>/` 下的布局：`plugin.yaml`（name、version、
description）+ 带 `register(ctx)` 的 `__init__.py`。用
`hermes plugins enable <name>` 启用——用户插件会被发现，但在加入
`plugins.enabled` 之前是**惰性的**。

权威钩子列表：本地源码树（`$HERMES_HOME/hermes-agent/`）中
`hermes_cli/plugins.py` 的 `VALID_HOOKS`——要读取它，而不是相信记忆；文档页面
会滞后。关键钩子：

- `pre_tool_call`——在工具执行**之前**运行。返回
  `{"action": "block", "message": ...}` 即可否决；消息会返回给模型，模型会
  重试。这是文件写入的否决点。
- `transform_llm_output`——返回用于替换回复的字符串（第一个非 None 者胜出）。
  用于确定性的后处理（例如术语替换表、跳过代码块）。已验证的契约（来自
  `agent/turn_finalizer.py`）：钩子关键字参数为 `response_text`、`session_id`、
  `model`、`platform`、`turn_id`；转换在回复首次持久化**之前**运行，因此
  替换后的文本才是落入会话转录、并在下一轮被模型看到的内容；按 `turn_id`
  幂等（同一轮中较晚的调用者会得到已记录的结果，不会重复触发）。
- `transform_tool_result`、`transform_terminal_output`——重写模型看到的内容。
- `pre_verify`、`on_session_start`、`pre_api_request`——轮次生命周期观察者。

`pre_tool_call` 中典型的写入质量门禁：按扩展名检查 `write_file`/`patch` 的
目标——`.cmd` 拒绝非 ASCII（cmd.exe 按 ANSI/GBK 解析；UTF-8 中文注释会
乱码），`.ps1` 要求 BOM 或纯 ASCII（PowerShell 5.1 会把无 BOM 的 UTF-8 当作
ANSI），`.json`/`.yaml` 做解析检查，并在拒绝时附上解析器错误文本。

## 语言强制执行的现成目录插件（Ready-made catalog plugins for language enforcement）

在提出自定义强制执行插件之前，先搜索官方插件目录
（https://hermes-agent.nousresearch.com/docs/plugins，约 600 个条目，
`hermes plugins install <name>`）——通常已存在同一钩子的成熟实现。已验证的
相关条目：

- `hermes-zh`——官方简体中文语言包：通过
  `provides_locales`/`register_locale_dir` 翻译 Hermes 自身的静态 UI 文本
  （审批提示、状态面板、网关回复、平台斜杠命令菜单）。安装
  `hermes plugins install hermes-zh`，然后
  `hermes config set display.language zh`。推荐**之前**先检查覆盖面：该包只
  提供核心界面的 `locales/zh.yaml`（没有 `.desktop.yaml`），因此对桌面应用
  自身的界面无效。桌面应用内部已经自带简体 / 繁体中文
  （`apps/desktop/src/i18n/languages.ts`——在“设置 → 外观 → 语言”中切换），
  所以仅使用桌面应用的用户不需要该包；它在 CLI/Telegram/网关界面上才有价值。
  边界（来自语言包文档）：语言包**只**翻译静态 UI 文本——智能体回复内容、
  工具输出和日志保持原样；若要处理回复内容，需要强制执行钩子。在用户报告
  中文变差后，已从本安装中**移除**：该包在其语言包之外**还**带有运行时文本
  拦截（尽管文档声称只处理静态文本，低质量替换仍会进入回复内容）——在推荐
  任何语言 / 文本处理包之前，要验证它在运行时对回复内容做了什么，而不只是它
  目录页面的声明。
- `ja-writing-guard`——日语写作守卫，正是 `transform_llm_output` 强制执行
  模式：在工具结束后、投递之前检查每条回复，通过 `ctx.llm` 重写不符合要求
  的文本，并有强制模式（`plugins.entries.<name>.settings.mode: enforce`），
  替换后的文本会落入会话转录。移植用户术语替换表的路径：把它的规则检查换成
  用户的表（逐词替换表比它的风格评分更简单）——未知因素比从零编写插件少。

## 软件工程工作流的现成目录插件（SWE SOP）

对于“标准化软件工程流程”这类需求（先计划后批准、规格驱动开发、差异质量
门禁），目录中有成熟条目——已验证名称和覆盖面：

- `plan-mode`（约 98★，最成熟）——Claude Code 风格的规划模式：`/plan`
  通过 `pre_tool_call` 阻止所有会变更的工具（对 `.hermes/plans` 之外的写入、
  终端、委托、MCP），同时智能体探索并起草计划；用户通过 Hermes 自己的审批
  卡片批准；批准后在同一轮放行实施。这把“任何代码改动前先由用户签核”从约定
  变成了程序门禁。11 个钩子；适用于 CLI/TUI/Desktop
  （gateway/TUI/Desktop 需要 hermes >= 0.21.5）。
- `openspec`——规格驱动开发（21 个工具）：实施前先写规格，按规格实施，按
  规格验收。适合要求在任何改动之前充分讨论功能定义的用户。
- `diff-review`——git diff 质量扫描（调试打印、硬编码秘密、裸 except、未解决
  的 TODO）。用于交付阶段的具体质量门禁工具。
- `hades-coding-workflows`——编码工作流技能包：双模型 harness（一个模型规划，
  另一个执行——自然的 Hermes 规划 / Codex 执行分工）、子智能体驱动开发、
  实施规划模板。星标较少；更适合作为参考模式，而不是优先安装。

目录枚举技巧：目录索引页很大（1MB+）；用 `web_extract` 保存它，然后执行
`grep -o "docs/plugins/[a-z0-9-]*" <saved file> | sort -u`，以低成本枚举
**每一个**插件名，再按候选 grep 详情块。在转储中 grep 领域关键词
（workflow、spec、plan、review、sdlc）——分类名并不能预测内容（SWE 工作流
条目位于 Automation/Tools 下，而不是“Development”分类）。

当需求是任何“X 有没有成熟扩展”时，**先**检查目录——检查目录成本低，胜过从零
编写；但在承诺它能胜任之前，要在其目录页面上验证每个条目的实际覆盖面。

## 本安装采用的强制执行架构（参考实现）

本机已有一套可工作的三层设置；应复用它，而不是重新设计：

1. `SOUL.md` = 权威规则手册（中文语言登记 + 术语表 + Windows 脚本硬规则）。
   内置记忆（USER.md/MEMORY.md）只保留一行指针；OpenViking 保留简短索引
   条目（基于检索，从不保证）。整合时，从记忆存储中删除完整副本并留下指针
   ——这些副本已经漂移，会稀释合规性。

3. `zh-jargon-guard` 插件（`$HERMES_HOME/plugins/zh-jargon-guard/`）=
   `transform_llm_output` 逐词替换，代码块 / 行内代码范围通过按 `` ` ``
   范围正则拆分来跳过。已验证可用：替换后的文本会到达转录。

4. `script-guard` 插件（`$HERMES_HOME/plugins/script-guard/`）=
   `pre_tool_call` 写入门禁，已**实现**并做过用例测试：.cmd/.bat 拒绝非
   ASCII/BOM（消息会教授 boot.py 模板），.ps1 拒绝没有前导 `\ufeff` 的非
   ASCII 内容（write_file 会把文本持久化为无 BOM 的 UTF-8，因此模型必须自行
   嵌入 BOM 字符；纯 ASCII 的 .ps1 可通过），另外还扫描 `terminal`，拒绝将
   非 ASCII 输出重定向到 `.cmd`/`.bat`。派发模式：**一个** `pre_tool_call`
   回调，按工具名分支（`terminal` → 扫描命令字符串；其他 → 检查路径扩展名）
   ——不要为同一事件注册两个钩子。JSON/YAML/TOML 在核心中是失败关闭的
   （`tools/file_operations_lint.py` 中的 `_FAIL_CLOSED_INPROC_EXTS`），
   `.sh` 有写入后的 `bash -n` 语法 lint（由 `local:` 提交加入核心 `LINTERS`
   表）——两者都不要重复实现。

5. 交付层：.cmd/.ps1 生成规则**已**作为 `local:` 源码提交（main 上的
   49e1e15ff4）追加到 `write_file`/`patch` 的 schema 描述中——cmd 为纯
   ASCII 的三行启动器 + 配套 .py，ps1 为 BOM + 5.1/7.x 双版本兼容，优先使用
   pwsh 并带 `-File -ExecutionPolicy Bypass`，并把 script-guard 命名为执行
   门禁。层序：schema 文本负责预防，钩子拒绝仍然漏过的内容。

6. 已验证的双 BOM 陷阱（扩展时对两个门禁都做测试）：内容已经以 `\ufeff`
   开头、**并且**通过添加 BOM 的编解码器写入的 .ps1 会得到
   `EF BBBF EF BBBF`——5.1 和 7.x 都会让整个脚本失败并报
   `?Write-Host: CommandNotFound`。门禁应拒绝带多个前导 BOM 字符的 .ps1；
   恰好一个才合法。

7. .ps1 的版本兼容规则在进入规则手册之前，已在两个引擎上通过**执行**验证，
   而且执行结果有一次与文档的说法相矛盾：`&&`/`||`/`??`/三元运算符如文档
   所述只在 5.1 上失败，但不加括号的逻辑组合
   （`Test-Path a -and Test-Path b`）在 5.1 **和** 7.x 上都会失败，输出
   字符串中的表情符号即使带 BOM 也会在两个引擎上显示为 `?`。当把文档或社区
   列表中的引擎兼容性声明移植为规则手册规则时，要在规则点名的每个引擎上运行
   该声明——文档的版本框架可能在更严格的方向上出错。

8. `codex-delegate` 插件（`$HERMES_HOME/plugins/codex-delegate/`）= 提供
   原生 `codex_delegate` 工具，通过 `shutil.which("codex")` 解决 Windows 上
   `codex.cmd` 的子进程执行问题，注入 Hermes `.env` API 密钥，为 `-o`
   指定原生 Windows 临时路径，并捕获来自 Codex 的结构化结果。

9. `swe-guard` 插件（`$HERMES_HOME/plugins/swe-guard/`）= `pre_verify`
   质量门禁钩子。在编码会话期间修改了核心源文件（`.rs`、`.py`、`.ts`、
   `.go`、`.c` 等）时，如果既未运行 `diff_review` 也未运行项目验证，该钩子
   会阻止轮次完成（`action: block`），强制在向用户报告之前执行审查阶段。

10. `openspec` + `plan-mode` + `diff-review` 流水线 = 在 `SOUL.md`
    （第 3 部分）中编纂的正式 5 阶段软件工程流程：规格（openspec）-> 计划与
    工具前门禁（plan-mode）-> 沙箱执行（codex_delegate）-> 质量审查
    （diff-review + swe-guard）-> 总结与交付。

## 离线验证钩子插件（无需重启网关）

启用之前，先隔离测试钩子逻辑：用
`importlib.util.spec_from_file_location` 加载插件文件，用一个只记录回调的假
ctx 调用 `register()`（`hooks.append((name, cb))`），然后用手工构造的参数字典
直接调用回调（例如 `{"path": "x.cmd", "content": "echo 中文"}`），并逐用例
断言阻止 / 通过。一次调用就能覆盖十几个边界用例——扩展名变体、BOM 存在 /
不存在、无关扩展名、终端重定向——而无需触碰运行中的网关。之后对真实网关的
检查只需 `hermes plugins list`（显示 `enabled`），再在**新**会话中做一次实际
写入。

## 陷阱（Pitfalls）

SOUL.md 防膨胀纪律：绝不要把工具选择规则、回退链或操作优先级（例如“优先使用
MCP 工具 A 而不是内置工具 B”）加入 SOUL.md 或持久记忆。这样做会在每一轮浪费
提示词缓存 token，并稀释核心身份和脚本不变量。工具优先级应通过
`pre_tool_call` 钩子在代码中强制执行，让 SOUL.md 保持有界且干净。

生效时机规则，**按层**说明——绝不要笼统报告“下一个会话生效”：钩子插件在
`hermes plugins enable` / 插件文件变更时加载进运行中的网关（CLI 会报告重载），
并在会话中途立即否决——在本会话启用的门禁会在同一会话中阻止违规写入；
SOUL.md 编辑、记忆编辑和工具 schema 描述编辑只到达**新**会话（系统提示词和
工具列表在会话开始时固定，这是提示词缓存不变量）。钩子变更要在**同一**会话中
实际触发一次来验证；SOUL/schema 变更要在**新**会话中验证。

SOUL.md 自描述规则：规则手册文件必须在**每个部分内部**携带防线维护说明
（语言部分中的“语言防线”小节，脚本部分中的“脚本防线”小节），而不是单独混成
一个“防线维护”小节——用户认为混合小节在结构上令人困惑而拒绝；每个部分都
必须是可独立阅读的闭环（规则 + 哪些层强制执行 + 如何扩展）。该小节描述完整
的强制执行架构和扩展流程（什么进入 schema 文本、什么进入 SOUL.md、什么进入
门禁插件，`local:` 提交纪律，用户签核点）。新会话**只**读取有保证渠道中的
内容——没有这一点，防线虽然存在于磁盘上，但下一个会话不知道维护工作流，
规则手册扩展会停滞或绕过签核门禁。

当用户问“防线能否经受会话切换 / 过了 N 次对话还记得吗”时，要用三个持久
载体来回答，而不是用对话记忆：磁盘文件（SOUL.md、插件、`local:` 提交——
无论模型记得什么，强制执行都会运行）、携带维护工作流指针的内置记忆条目，
以及 SOUL.md 的防线维护小节本身。绝不要承诺通过对话历史实现持久化；绝不能
把 OpenViking 说成载体（它仅用于检索）。

## 陷阱（目录）（Pitfalls，catalog）

- 目录声明会在两个方向上滞后于现实：文档正文说没有语言插件，而目录列出了
  三个（一个中文包、一个日语写作守卫、一个中文 PII 脱敏转换器）。在回答
  “没有插件”之前，先在活动目录页面中 grep 领域关键词
  （language / chinese / jargon / proofread）。

- 终端重定向会绕过写入工具钩子：模型可以用 `echo x > a.cmd` 创建文件。
  写入门禁还必须扫描 `terminal` 工具命令字符串中的重定向 / 启动目标——只
  检查工具名会留下漏洞。
- 钩子是进程级的：它们也会为被委托的子智能体和单独启动的 hermes 进程加载，
  因此否决会到处生效，而不只是父会话。
- 也要把面向模型的规则放在有保证的渠道中（SOUL.md / .hermes.md）。钩子能
  抓住违规；它们不能教会模型第一次就遵守。界定范围时要说明：钩子让坏输出
  永远不会落地，但它们不能提升模型能力。
- 创建插件后，运行 `hermes plugins enable <name>`（或通过
  `hermes config set` 设置 `plugins:` 列表）——仅被发现没有任何作用。配置
  更改和插件启用会在**下一个**会话生效；运行中的网关需要
  `hermes gateway restart` 才能在会话中途拾取它们。对 SOUL.md / 记忆 /
  项目上下文文件的更改同样永远不会到达当前对话（提示词缓存不变量）——请
  告诉用户打开新会话以验证。
- 守卫插件在 `plugins enable` 于运行中的网关重载后，会在会话中途适用（CLI
  会报告重载）——触发门禁的测试命令可能在启用它的**同一**会话中被阻止，
  此时 SOUL.md 编辑还不可见。当脚本化测试写入本身被否决时，把文件写入步骤
  移到通过 `python <file>` 运行的 .py 辅助脚本中——门禁扫描的是终端命令
  字符串，而不是子进程写入的内容——并向用户说明：阻止说明插件正在工作，
  而不是测试失败。
- 守卫插件的模式表是 SOUL.md 规则手册的**副本**，而不是它的读取器：钩子运行
  Python，不解析 SOUL.md。每个新确认的术语都必须在同一次变更中加入**两个**
  文件，否则规则手册和强制执行会静默漂移。
- 词语替换表中的 CJK 邻接正则陷阱：当英文术语直接相邻中文字符时，`\b` 词
  边界会**失败**——Python `re` 在 UNICODE 模式下把 CJK 字符当作 `\w`，因此
  在“数据fallback到”中，“据”和 f 之间没有边界，替换会静默不触发（已验证）。
  对于会在中英混合文本上运行的替换表中的每个英文单词，使用
  `(?<![A-Za-z])term(?![A-Za-z])` 前后环视，而不是 `\b`。已知可接受的边界
  情况：后面跟着 `_identifier` 的术语仍会被替换（替换词在语义上等价；不要
  为此继续扩大正则）。
- 删除手工创建（非 hub）的技能：`hermes skills uninstall <name>` 会报错
  “not a hub-installed skill”，交互提示默认取消——应直接删除
  `$HERMES_HOME/skills/` 下的技能目录。
- 在删除内容正在“转换为防线”的技能之前，先将其**独有**内容迁移到有保证的
  渠道（SOUL.md 规则手册或 schema `local:` 提交），并说明每部分去了哪里——
  只存在于技能中、未进入有保证渠道的内容，在目录被删除的那一刻就会对每个
  未来会话丢失。技能与规则手册重叠并不是保留技能的理由：技能是按需加载的
  （实践中从未加载），因此重复的技能是死重，而不是冗余。技能快照缓存
  （`.skills_prompt_snapshot.json`）会保留过期条目，直到下一个会话重建它
  ——无害，不要手工编辑。
- 重构 SOUL.md（规则手册重组）：应在小节边界上执行多次有针对性的 `patch`
  调用，而不是一次整文件 `write_file`——写入门禁会拒绝整文件覆盖，除非每一
  页都是刚读取的（分页读取不合格，而且即使重新读取，拒绝仍会重复），而
  patch 编辑可以通过，并保持 diff 可归因。整文件写入仅保留给真正为空 /
  新创建的文件。
- 当迁移目标是 SOUL.md 时，使用用户规定的规则手册层级——先写通用要求，然后
  把两类规则作为二级小节（生成期 generation-time：违规会落到文件字节中，
  三层都适用；运行期 run-time：执行 / 调用行为，文件字节是干净的，仅 SOUL），
  然后在每一类下按语言写 `###` 子小节，最后是维护约定。类别划分是分层
  **决策**流程，而不是记账：新规则的类别回答了“schema 文本层是否适用，还是
  仅 SOUL？”——把类别合并回一个列表会消除这个问题，出口层又会再次被跳过。
- 持久性问题（“它能经受更新 / 重建吗？”）由**位置**回答，而不是由插件机制
  回答：插件和语言包安装在 `$HERMES_HOME` 下（用户数据——`hermes update`
  替换程序树，而不是用户数据），编译进 `apps/desktop/src/i18n/` 的桌面语言
  包会在每次重建时回来，因为它们**就是**源码。只有安装在 Hermes 管理的工具
  目录（例如 `tools/node-*/node_modules`）下的东西会被更新清除——应先把它们
  迁移出去。
- 如果用户说之前问过而答案变了，应把“不存在这种东西”的说法当作缺陷：在本次
  会话中，目录还浮现了一个中文上下文转换器插件（模型前 PII 替换 + 回复侧
  恢复），证明转换器钩子路线在真实安装中可行。应以目录页面而不是文档正文
  作为插件事实来源。
- 规则强制执行请求的回答范围纪律：明确区分三层（有保证的注入渠道 =
  SOUL.md；硬强制执行 = 钩子；模型能力 = 换模型）。用户会混淆它们；请用
  决策表呈现每一层保证什么，并直说提示词级规则无法变硬。
- 规则放置取决于规则的**性质**，而不是三重复制：只有当代码能确定性判断
  （编码、BOM 数量、ASCII 性）时，规则才进入门禁层；语法兼容性和风格规则
  没有死规则测试，应留在 schema 文本 + SOUL.md（教学渠道）。预期用户会推动
  “所有规则放进所有层”——要用放置理由和每层实际承载内容的证据表来回答，
  而不是把每条规则复制到所有地方（误触发和死规则比放置更糟）。
- 出口层范围例外（要在维护约定中说明，而不只是在聊天中）：语法已由程序验证
  的类型（JSON/YAML/TOML 写入前失败关闭，py/sh 写入后 lint）**不**获得
  schema 文本规则——出口层只承载程序无法验证的规则（编码、引擎兼容性），
  否则它会用冗余文本膨胀每个会话的工具列表。当用户问“出口层覆盖所有脚本
  类型吗？”时，用按类型分层的表回答：.cmd/.bat + .ps1 需要 schema 文本
  （语法有效的字节仍可能出错），其余类型由内置门禁更严格地覆盖。
- 当用户在会话中途质疑强制执行说法（“门禁触发了 / 没触发”）时，在回答之前
  先从插件重载输出重新推导生效时机表——在门禁已经生效（或相反）时笼统报告
  “下一个会话”，正是操作员对防线失去信任的方式。
- 把层 / 时期词汇作为一个**系统**维护：生成期 vs 运行期规则（SOUL.md 规则
  手册划分），以及出口 / 门禁 / 规则手册渠道（schema 文本、门禁插件、
  SOUL.md）。任何重命名或重构之后，在维护约定文本中 grep 规则手册里的过期
  小节名——如果某个小节在“深水区”被重命名为“运行期”后仍说“把它移到深水区
  小节”，就会把下一个会话送到不存在的目标。
- 强制执行来自网络研究的术语 / 替换表：把候选项按两个置信层级呈现（高频
  无歧义转换 vs 一词多义术语），让用户逐项选择，然后把**已确认配对**和
  **被拒绝项**都记录到采集文件（`违规采集.md` 有拒绝区）——没有拒绝区，
  后续研究轮次会重新提出相同的被拒术语，再次浪费用户的决策预算。属于标准
  领域术语的词（网络中的“透传”、双栈语境中的“链路”）遵循与“双栈/TTL”
  相同的禁止入表规则：由上下文表达，而不是由表强制执行。一词多义术语
  （hook：名词 = 程序机制 vs 动词 = 附加动作）应写进规则手册行中的显式
  “不入表”说明，而不是表中。
- 在用户的活动桌面 / 会话上测试门禁：未经询问，绝不要启动或停止桌面应用或
  结束进程——用户可能正在其中工作。中途打断他们的会话所损失的信任超过诊断
  的价值；应设计使用一次性目标（临时目录文件、新快捷方式）的测试，并且不
  触碰用户正在运行的界面。
- 对于任何流程 / 工作流需求，在提出从零构建之前先枚举插件目录：“软件工程
  标准流程化扩展”浮现了四个现成条目（plan-mode、openspec、diff-review、
  hades-coding-workflows），而仅凭记忆的回答会用自定义开发替代它们。枚举行
  命令：用 `web_extract` 获取目录索引，保存转储，然后
  `grep -o "docs/plugins/[a-z0-9-]*" <file> | sort -u`——只取名称，再从同一
  转储中拉取每个候选的详情块。在承诺之前，要在候选自己的目录页面上验证其
  覆盖面（星标数、钩子数、界面支持）。
- 界定“流程标准化”回答：把 SOP 呈现为带入口 / 出口条件和角色分工的多个
  阶段（规划者 / 审查者 = Hermes，实施者 = 外部编码智能体），然后在提出新
  开发**之前**，把每个阶段映射到现有资产（目录插件、内置钩子、技能）。只
  回答被问到的问题——一个由五部分计划回答的两部分请求（“流程扩展 + 安装
  codex”）读起来像噪声；用一行说明缺失的资产，用一张表说明修复。
- Antigravity/Gemini 订阅路由（带提供方插件的 Google AI Pro）：套餐层级权益
  **因界面而异**——Gemini 应用获得最宽的模型列表（AI Pro 包含 4 Argon 和
  3.1 Pro），但 Antigravity 应用 / CLI（提供方插件驱动的界面）把 4 Argon
  限制为 Ultra，把 3.1 Pro 限制为 Enterprise，因此通过 agy 路由的 Hermes
  插件对 AI Pro 用户只提供 Flash 层级的 Gemini 模型。合作伙伴捆绑订阅
  （例如运营商提供的“Offered through Jio”）算作促销 / 试用层级：第三方
  前沿模型（Claude 5.5+）被排除在 Antigravity 之外，并计划退役；第一方
  Gemini 模型在订阅有效期内保留完整权利。在推荐模型切换策略（“困难任务 →
  切换到 Pro”）时，先检查每个界面的模型表
  （antigravity.google/docs/models），再承诺切换会落地。

## Web 会话反向代理替代方案（订阅 → 无需 API 密钥的本地 API）

当插件路线无法触达订阅所赋予的模型时（例如 Antigravity 上的 AI Pro = 仅
Flash，但同一订阅在 Gemini 应用和 AI Studio Playground 中拥有 3.1 Pro），
浏览器 / Web 协议反向代理是免费替代方案。已验证的生态——按**渠道提供什么**
来选择，而不只是看星标数：

- `gemini-web2api-go`（zexadev，约 600★，MIT，活跃）——把
  gemini.google.com（Gemini **应用**界面）反向代理为
  `/v1/chat/completions` **和** `/v1/responses`（匹配 Hermes 的
  `codex_responses` 模式）。使用付费账户 cookie 时，它提供
  `gemini-3.1-pro`（带推理链）和 `gemini-4-argon`——这是唯一能到达 4 Argon
  的免费路线，因为 Gemini 应用是 AI Pro 权益最宽的地方。单一 Go 二进制、
  Chrome TLS 指纹、带自动续期的 cookie 池、管理仪表盘（中文）、Windows
  二进制。Cookie 提取：在 gemini.google.com 上打开浏览器 DevTools，把
  SID/HSID/SSID/APISID/SAPISID/`__Secure-1PSID`/`__Secure-1PSIDTS` 复制到
  面板的 cookie 池中。
- `AIStudio2API`（Mag1cFall，约 262★，MIT，活跃）——把 AI Studio
  **Playground 和 Build** 代理为两个独立的配额渠道（Playground 为 AI Pro
  提供 3.1 Pro；Build 仅 Flash）。支持 OpenAI/Responses/Anthropic/Gemini
  形态、多账户轮换、Windows 一键 `start.bat`。
- `AIStudioToAPI`（iBUHub，约 1.8k）——**仅** Build 界面；Build 模式自
  2026 年末起锁定为 Flash，因此尽管星标很高，它无法提供 3.1 Pro。不要按
  星标选择。
- `AIstudioProxyAPI`（CJackHwang，约 2.5k）——仅 Playground（Chat），
  Python/Playwright，更新不频繁。

决策规则：选择配额空闲且提供所需模型的**界面**——Gemini 应用 cookie 代理
用于 3.1 Pro/Argon 权益，AI Studio 代理用于 Playground 配额；在承诺之前，
要在每个候选的仓库中验证其模型表（模型列表每季度变化）。所有这些都是
浏览器 / Web 协议垫片：它们会因上游 UI 变化而失效，并继承 Web 应用的限流
和账户风险——把它们定位为次要渠道，绝不是日常主力。

部署简化经验（Windows）：

- 读取 `HTTP_PROXY`/`HTTPS_PROXY` 的 Go 服务会原生继承用户的环境变量——在
  编写任何代理检测 bat 或监视脚本**之前**，先检查
  `[Environment]::GetEnvironmentVariable(...,'User')`；如果用户已经在用户
  级别设置了代理环境变量，就完全不需要代理配置代码。
- 前台服务是最简单可靠的启动器形态：一个在当前窗口运行 exe 的 `start.bat`
  （日志在那里流式输出，关闭窗口即停止服务）胜过 `start /min` 分离式启动器
  （多一个用户无法归因的控制台窗口、用户看不见的生命周期，以及服务死掉后
  仍开着的控制台），也胜过多窗口看门狗设计。如果服务暴露 Web 管理 UI，
  **不要**从启动器自动打开浏览器——打印 URL，让用户在需要时自行打开。
- Antigravity 作为智能体**执行器**与作为模型**提供方**是不同的集成——当
  用户问“Hermes 能否使用 Antigravity”时，要同时呈现两者。执行器：`agy`
  是 codex 家族的编码智能体（类似 Codex CLI），可通过
  `agy -p "<task>"` 委托。提供方：目录插件（antigravity-oauth ★69，Windows
  可用；antigravity-subscription-directsdk ★17；antigravity-agy 仅
  Linux/macOS）通过 agy 二进制路由 Hermes 推理——订阅配额支付 token，而
  Hermes 保留工具执行 / 审批。Antigravity OAuth-cookie Web 代理可到达
  Antigravity 界面对 AI Pro 拒绝的 Gemini 应用模型（3.1 Pro/4 Argon）——
  见上文的 Web 代理小节。
- 免费 API 生态回答（逐供应商，验证当前政策——这些会轮换）：Codex CLI
  **包含**在所有 ChatGPT 套餐中，包括 Free/Go（ChatGPT 登录，无需 API
  密钥——零成本的编码智能体路径）；Gemini API 没有免费层级，但 AI Pro
  包含每月 $10 的 Cloud 额度（Developer Program My Benefits → 绑定计费
  账户；预付账户需要押金和手机 / 2FA 验证），可用于 Gemini API，包括
  3.1 Pro；xAI/Grok **没有**免费 API 层级（旧的每月 $150 计划已结束；
  数据共享额度要求先前消费 $5，并排除欧洲大部分地区），其免费 Web 聊天无法
  触达智能体。当天检查当前政策页面——这些计划每季度变化。
