---
name: grounded-citations
description: "用于在回答与文档中为每项外部论断标注可核验的来源引用时。"
version: 1.3.0
author: Hermes Agent + Teknium
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Research, Citations, Grounding, Sources, Web, Reports]
    category: research
    related_skills: [arxiv, pdf, reddit-reading, rss-feeds, youtube-content]
---

# 有据引用（Grounded Citations）

凡取自外部来源的论断，均获得行内编号引用与一个 `Sources:` 列表，形式与
Perplexity 一致。由台账脚本持有 `url → [n]` 映射，因此编号与 URL 均来自检索，
而非来自记忆——模型只输出它拿到的小整数。

对高风险工作，同一台账兼作事实核验链：逐字引文附于每个来源（若未逐字出现在
抓取的页面文本中则被拒绝），来自模型知识的论断标记为 `[unverified]`，
`verify --evidence` 会判定任何所引来源未携带证据的草稿不通过。

本技能覆盖聊天中的回答、书面文档（markdown、PDF、docx、幻灯片）以及研究报告。
不覆盖学术 BibTeX 流水线——会议论文请使用 `arxiv` 技能，本技能为其提供输入
（见 `references/citation-formats.md`）。

## 使用时机

只要回答或产物依据的是你检索得到的信息，而非你已有的知识，即应使用：

- 研究、对比、新闻综述、「X 的当前状况如何」
- 任何写入磁盘、引述、转述或报告外部事实的交付物——报告、简报、文档、演示材料、
  维基页面
- 用户会想核查你工作的事实查证
- 多源综合，且冲突来源必须分别归属

当检索只是另一项任务的附带动作时，跳过行内引用——编码过程中的语法/版本快速查询、
闲谈、创作性写作。仅当用户有理由需要该链接时才提及 URL。

## 前置条件

除标准工具集外无其他要求。`scripts/sources.py` 仅使用 Python 3 标准库；其辅助模块
位于同级目录：`scripts/citation_ledger.py`（台账存储与校验）、
`scripts/citation_reports.py`（报告范围与发布）以及
`scripts/citation_provenance.py`（阅读状态、来源出处、争议论断、脱敏）。
检索来自已配置的任一工具：`web_search`、`web_extract`、`browser_exec` 或
`terminal`（curl、CLI）。

台账位置：`$HERMES_HOME/cache/citations/ledger.json`（按 profile 区分）。
按任务可用 `--ledger <path>` 或 `HERMES_CITATION_LEDGER` 覆盖。写入磁盘的报告
以 `--report <dir>` 获得自己的台账（私存于 `<dir>/.citations/`），因此并发报告
不会共享或互相重置编号。

## 运行方式

```bash
S=~/.hermes/skills/research/grounded-citations/scripts/sources.py

python "$S" reset                                  # start a clean ledger
python "$S" add https://example.com/a --title "A"  # prints: [1]
python "$S" add https://example.com/b --title "B"  # prints: [2]
python "$S" list                                   # ledger table
python "$S" render                                 # Sources: block
python "$S" verify draft.md                        # catch bad citations
```

`add` 是幂等的，并按 URL 归一化：同一页面在同一台账内始终返回同一编号，因此编号
在多轮检索/提取之间保持稳定。

## 速查表

| 动作 | 命令 |
|---|---|
| 为新任务建立空台账 | `sources.py reset` |
| 登记一个来源，取得其编号 | `sources.py add <url> [--title T]` |
| 一次登记多个来源 | `sources.py add <url1> <url2> ...` |
| 从 JSON 工具输出登记 | `sources.py ingest results.json` |
| 为来源附加逐字证据 | `sources.py quote <id> --text "exact wording" --from page.txt` |
| 查看台账 | `sources.py list [--json]` |
| 渲染 Sources 块 | `sources.py render [--style markdown\|plain\|footnotes\|bibtex\|evidence] [--only 1,3]` |
| 仅渲染草稿所引用的来源 | `sources.py render --cited-in draft.md` |
| 就地改写草稿的 Sources 块 | `sources.py render --replace-in draft.md` |
| 检查草稿的引用 | `sources.py verify draft.md [--strict] [--min-coverage 0.6] [--evidence]` |
| 报告范围的台账 / 并行写入者的分片 | `sources.py --report DIR [--worker NAME] <cmd>` |
| 合并写入者分片，改写其草稿 | `sources.py --report DIR merge --rewrite NAME=draft.md` |
| 记录实际读取情况 | `sources.py read <id> --state discovered\|partial\|retrieved\|unavailable` |
| 以面向读者的名称登记本地文件 | `sources.py input <path> --alias "Q3 deck" --state retrieved` |
| 证据类别 / 共同来源（须给理由） | `sources.py classify <ids> --class vendor --reason R` · `origin <copies> --same-as <id> --reason R` |
| 争议论断关联到每一方说法 | `sources.py claim "text" --accounts 2,5 --reason R` · `resolve C1 --by 5 --reason R` |
| 局限性附录 / 已用输入页 | `sources.py limitations [--cited-in d.md]` · `receipt [--cited-in d.md]` |
| 生成单一可共享文档 | `sources.py --report DIR publish draft.md --out report.md [--limitations] [--receipt]` |

## 流程

① **重置台账**：在将产出有据回答或文档的任务开始时执行。若继续的工作其编号已在
草稿中，则跳过重置——复用台账可保持编号稳定。

② **在检索时登记每个来源。** 每次 `web_search` / `web_extract` /
`browser_exec` / 抓取之后，把 URL 传给 `sources.py add`（或将原始 JSON 通过管道
交给 `sources.py ingest`）。须在撰写正文*之前*完成。事后凭记忆登记，正是本技能
旨在防止的失效模式。

③ **写作即引用。** 把方括号编号紧接在该来源所支撑的句子之后：

```
Ice floats because it is less dense than liquid water.[1][2]
```

- 方括号前不留空格；每个编号使用各自的方括号。
- 每句最多 3 个编号。逐句引用，而非在末尾一次性堆列。
- 只使用台账返回的编号。绝不杜撰编号或 URL。
- 来自你自身知识的论断不加引用。
- 来源冲突时：并列呈现两种说法，各自附编号。
- 按来源所述原样引述精确数字、日期与名称；明确标注缺口（「未找到关于 X 的来源」），
  而不得含糊抹平。

④ **追加 Sources 块**：用 `sources.py render --cited-in <draft>`，使 id → URL 映射
由台账机械生成，而非重新键入。非 markdown 目标应选择匹配的 `--style`，并按
`references/citation-formats.md` 处理位置（docx 用脚注，PDF/LaTeX 用尾注，
演示文稿用一张 Sources 幻灯片，wiki 输出用逐页来源列表）。

⑤ **交付前校验**——`sources.py verify <draft>` 在出现未知编号、Sources 块与台账
不一致，或（带 `--min-coverage` 时）正文引用过稀时以非零码退出。修正后重跑。

⑥ **聊天回答**按同样步骤执行，草稿即在回复中：登记来源、行内引用、以渲染出的
`Sources:` 列表结尾。对简短回答，可用 `sources.py render --only <ids>` 渲染该块，
而不必写入文件。

## 多平台扫查

「人们如何看待 X」/「跨网络调研 X」并不是一次 `web_search`。应跨来源类型扇出，
并行收集，然后综合，并将每项论断归属到其来源平台：

| 来源类型 | 路径 | 补充内容 |
|---|---|---|
| 开放网络 | `web_search` → `web_extract` | 官方文档、文章、公告 |
| 社区讨论 | `reddit-reading`（`search`、`thread`） | 真实用户体验、抱怨、变通做法 |
| 博客 / 发布说明 / 变更日志 | `rss-feeds`（`read`、`discover`） | 带日期的一手帖子、版本历史 |
| 视频 | `youtube-content` | 讲解、演示、演讲 |
| 代码 | `terminal` 配合 `gh search repos` / `gh search issues` | 实现、未修复缺陷 |
| X/Twitter | `xurl`（需 API 访问权限） | 公告、开发者讨论 |

`reddit-reading` 与 `rss-feeds` 技能是可选的。若不存在，使用前先安装：
`hermes skills install official/social-media/reddit-reading` 或
`hermes skills install official/research/rss-feeds`。

每条路径的每个 URL 到达时即登入台账（第 ② 步）。把观点与实测分开：一个 Reddit
帖子是用户*报告*某事的证据，而非该事为真的证据；应将其与一手来源配对，或标注为
情绪反馈。报告各平台的覆盖缺口（「Reddit 搜索未返回比三月更新的内容」），而不得
悄悄收缩到恰好有结果的部分。

## 事实核验模式

对读者必须能够核查整条链路的工作——医疗、法律、金融、安全、有争议的论断，或用户
要求事实核验时——把引用升级为证据：

① **为每个来源附加逐字引文。** 提取页面之后，把其文本保存到文件，并附上承载各项
论断的句子：

```bash
python "$S" quote 1 --text "Ice is about 9% less dense than liquid water." --from page1.txt
```

引文若未逐字出现在证据文本中即被拒绝（对空白、大小写与 markdown 标记不敏感——
提取文本中的行内链接如 `_[ERAP1](https://…)_` 会匹配读者看到的纯文本），因此转述
或记错的数字无法伪装成证据。从抓取的文本中复制粘贴，绝不重新键入。按读者看到的
句子来引用——匹配器会替你看穿提取器的标记，因此你不必在引文中复现链接语法或转义
星号。

② **用 `[unverified]` 标记来自模型知识的论断。** 无法取得来源的关键论断，用明确
标记代替引用：

```
The refactor likely predates the 2.0 release.[unverified]
```

`verify --min-coverage` 把 `[unverified]` 句子计为已覆盖——目标是每项论断都有声明
的来源出处，而非每句都有引用。若关键论断可查，就查；`[unverified]` 留给确实无法
查证者，且以 `[unverified]` 标记为主的核验交付物应在其摘要中说明这一点。

③ **对有争议的事实对照第二个独立来源交叉核对。** 两个来源不一致时，引用两种说法
及各自的编号与引文，并说明你权重哪一方及理由。单一来源是报道；两个独立来源才是
佐证。

④ **用证据门校验并渲染证据块：**

```bash
python "$S" verify report.md --evidence --min-coverage 0.5
python "$S" render --style evidence --replace-in report.md
```

`--evidence` 在任何所引来源没有附加引文时判草稿不通过。`evidence` 渲染样式把每个
来源的引文印在其 URL 之下，因此交付物呈现 论断 → 来源 → 确切支撑文本，无需任何
凭信之处。用 `--replace-in <draft>` 就地改写既有 Sources 块（幂等——附加更多引文
后重跑安全）；`--cited-in` 则输出到 stdout。两者都输出标题 `## Sources`
（`--style plain` 输出 `Sources:`）。

## 报告：阅读状态、来源局限、输入回执

对写入磁盘的报告，在 `--report <dir>` 下工作，并在推进过程中记录来源出处；
`references/report-provenance.md` 载有完整流程。

- **阅读状态来自工具输出。** 对 `web_search` 与 `web_extract` 的原始 JSON 执行
  `ingest`：片段为 `discovered`，截断的页面为 `partial`，完整页面为
  `retrieved`，失败或被拒绝的抓取为 `unavailable`。`browser_exec` 及其他路径
  使用 `read` 或 `add --state`。引用从不提升该标记，`verify` 会对从未完整读取却被
  引用的来源发出警告。
- **独立性需要理由。** 对每个所引来源执行 `classify`，并用 `origin` 对重印内容
  分组；同一份新闻稿的三个副本属于同一来源。
- **争议保持可见。** `claim` 关联某争议数字的所有说法；在 `resolve` 指明胜出说法
  及理由之前，它保持未解决状态。
- **共享一份文档。** `publish` 校验引用，追加可选的 `limitations` 附录与
  `receipt` 页，并写出单一文件。本地输入仅以 `--alias` 出现；绝对路径与疑似密钥的
  查询值在副本中处处脱敏，正文亦然，而仅被列出的文件只计数、不具名。检查失败时
  `--out` 保持不变。

**`--min-coverage` 统计什么。** 覆盖率为
`sentences with declared provenance / prose sentences`。散文句是 Sources 块之后
长度 4 个词以上的非空行片段，标题（`#`）、表格行（`|`）与围栏代码块被弃除；
块引用标记被剥离。来源出处由 `[n]` 引用或 `[unverified]` 标记声明，因此同时带两者
的句子只计一次。先不带阈值运行 `verify`，读取 `info: stats:` 行看清计数，再选定
数值。

## 陷阱

- **写完后再登记。** 台账必须由工具输出填充，而非从草稿重建——那会重新引入编号
  机制本已消除的杜撰 URL 风险。
- **任务中途重编号。** 绝不手工编辑草稿中的编号。编号是台账身份标识；若草稿引用
  `[4]`，`[4]` 就必须仍是那个来源。仅可在任务之间运行 `reset`。
- **把 URL 重新键入 Sources 块。** 始终使用 `render`。手写的 URL 是未核验的论断。
- **把搜索片段当作已读页面来引用。** `web_search` 的描述只支撑它字面所述的内容。
  当论断需要正文时引用提取后的页面——先用 `web_extract`。
- **过度引用。** 一句 3 个编号是上限；每个分句都加引用会让文本难读，并掩盖哪个
  来源承担主要支撑。
- **在代码/配置产物中引用台账。** 来源注释属于散文交付物与文档头部，不放在生成的
  代码内部。
- **并行子代理。** 给每位写入者 `--report DIR --worker <name>`，使其为自身分片
  编号，然后在父任务中运行一次 `merge --rewrite <name>=<draft>`：共享 URL 合并为
  一个报告编号，每份草稿被改写为这些编号恰好一次（后续合并即使经过编辑也不再改动
  它，因此此后请继续使用报告编号）。绝不要让多位写入者指向同一个 `--ledger` 再手工
  合并不带限定的编号。
- **用片段而非页面作为引文来源。** 证据引文必须来自提取后的页面文本，而非搜索结果
  描述——先 `web_extract`，保存文本，再对那个文件执行 `quote --from`。
- **把转述写进 `quote --text`。** 逐字校验会拒绝它；解决办法是找到实际句子，而不是
  反复改写直到有东西匹配。
- **把 `[unverified]` 当逃生通道。** 它标记的是确实无法取得来源的少数论断；若多数
  句子都带它，该任务需要的是更多检索，而不是更多标记。
- **手工编辑 Sources 块。** 使用 `render --replace-in <draft>`；自行切片文件可能
  留下过期或重复的块，随后被 `verify` 标出。

## 验证

```bash
python "$S" verify report.md --strict --min-coverage 0.5
```

通过意味着：草稿中每个 `[n]` 都存在于台账，Sources 块恰好列出被引编号及台账中的
URL，且带来源句子的被引比例达到阈值。即使退出码为 0 也应阅读警告——已登记却未被
引用的来源通常意味着某项论断在编辑中失去了归属。
