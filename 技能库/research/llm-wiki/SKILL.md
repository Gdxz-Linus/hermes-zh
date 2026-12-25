---
name: llm-wiki
description: "用于构建、查询与维护互联互通的本地 Markdown 知识库时。"
version: 2.2.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [wiki, knowledge-base, research, notes, markdown, rag-alternative]
    category: research
    related_skills: [obsidian, arxiv]
---

# Karpathy 的 LLM Wiki

把知识库构建并维护成一个持久、持续累积的整体，形式为互联互通的 markdown 文件。本技能基于 [Andrej Karpathy 的 LLM Wiki 模式](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)。

传统 RAG 在每次查询时都从头重新发现知识；本模式与之不同，它把知识编译一次并持续保持最新。交叉引用已经就位，矛盾已经被标记，综合结论反映了已录入的全部内容。

**分工：** 人负责筛选资料并确定分析方向。智能体负责摘要、建立交叉引用、归档，并维护一致性。

## 本技能的触发时机

当用户出现以下需求时使用本技能：
- 要求创建、搭建或启动一个知识库
- 要求把一份资料录入、添加或处理进其知识库
- 提问，且在配置的路径上存在既有的知识库
- 要求对其知识库执行检查、审计或健康状态核查
- 在研究语境中提及自己的知识库或「笔记」
- 要求类型化关系、多跳问题，或要求合并其知识库中的重复实体
  （可选启用的图谱模式，见「核心操作」第 4 节）

## 知识库位置

**位置：** 通过环境变量 `WIKI_PATH` 设定（例如写在 `${HERMES_HOME:-~/.hermes}/.env` 中）。

未设置时默认为 `~/wiki`。

```bash
WIKI="${WIKI_PATH:-$HOME/wiki}"
```

知识库就是一个存放 markdown 文件的目录，可在 Obsidian、VS Code 或任何编辑器中打开。不需要数据库，也不需要专用工具。

## 架构：三个层级

```
wiki/
├── SCHEMA.md           # Conventions, structure rules, domain config
├── index.md            # Sectioned content catalog with one-line summaries
├── log.md              # Chronological action log (append-only, rotated yearly)
├── raw/                # Layer 1: Immutable source material
│   ├── articles/       # Web articles, clippings
│   ├── papers/         # PDFs, arxiv papers
│   ├── transcripts/    # Meeting notes, interviews
│   └── assets/         # Images, diagrams referenced by sources
├── entities/           # Layer 2: Entity pages (people, orgs, products, models)
├── concepts/           # Layer 2: Concept/topic pages
├── comparisons/        # Layer 2: Side-by-side analyses
└── queries/            # Layer 2: Filed query results worth keeping
```

**第 1 层——原始资料：** 不可修改。智能体读取这些文件，但从不修改。
**第 2 层——知识库本身：** 由智能体维护的 markdown 文件，由智能体创建、更新并建立交叉引用。
**第 3 层——结构规约：** `SCHEMA.md` 定义结构、约定与标签体系。

## 接续既有知识库（关键：每个会话都必须执行）

当用户已有知识库时，**务必在做任何事之前先完成定位自查**：

① **读 `SCHEMA.md`**——理解领域、约定与标签体系。
② **读 `index.md`**——了解已有哪些页面以及它们的摘要。
③ **浏览最近的 `log.md`**——读最后 20-30 条记录，了解近期活动。

```bash
WIKI="${WIKI_PATH:-$HOME/wiki}"
# Orientation reads at session start
read_file "$WIKI/SCHEMA.md"
read_file "$WIKI/index.md"
read_file "$WIKI/log.md" offset=<last 30 lines>
```

只有在完成定位之后，才执行录入、查询或检查。这样可避免：
- 为已经存在的实体创建重复页面
- 漏掉对既有内容的交叉引用
- 与结构规约中的约定相冲突
- 重复已完成并已记录的工作

对大型知识库（100 个以上页面），在新建任何内容之前还需针对当前主题先跑一次 `search_files`。

## 初始化新知识库

当用户要求创建或启动一个知识库时：

1. 确定知识库路径（取自环境变量 `$WIKI_PATH`，或询问用户；默认 `~/wiki`）
2. 创建上面的目录结构
3. 询问用户该知识库覆盖哪个领域——问得要具体
4. 按领域定制写入 `SCHEMA.md`（见下方模板）
5. 写入带分节表头的初始 `index.md`
6. 写入带创建记录的初始 `log.md`
7. 确认知识库已就绪，并给出建议录入的首批资料

### SCHEMA.md 模板

按用户的领域调整。结构规约约束智能体的行为并保证一致性：

```markdown
# Wiki Schema

## Domain
[What this wiki covers — e.g., "AI/ML research", "personal health", "startup intelligence"]

## Conventions
- File names: lowercase, hyphens, no spaces (e.g., `transformer-architecture.md`)
- Every wiki page starts with YAML frontmatter (see below)
- Use `[[wikilinks]]` to link between pages (minimum 2 outbound links per page)
- When updating a page, always bump the `updated` date
- Every new page must be added to `index.md` under the correct section
- Every action must be appended to `log.md`
- **Provenance markers:** On pages that synthesize 3+ sources, append `^[raw/articles/source-file.md]`
  at the end of paragraphs whose claims come from a specific source. This lets a reader trace each
  claim back without re-reading the whole raw file. Optional on single-source pages where the
  `sources:` frontmatter is enough.

## Frontmatter
  ```yaml
  ---
  title: Page Title
  created: YYYY-MM-DD
  updated: YYYY-MM-DD
  type: entity | concept | comparison | query | summary
  tags: [from taxonomy below]
  sources: [raw/articles/source-name.md]
  # Optional quality signals:
  confidence: high | medium | low        # how well-supported the claims are
  contested: true                        # set when the page has unresolved contradictions
  contradictions: [other-page-slug]      # pages this one conflicts with
  ---
  ```

`confidence` and `contested` are optional but recommended for opinion-heavy or fast-moving
topics. Lint surfaces `contested: true` and `confidence: low` pages for review so weak claims
don't silently harden into accepted wiki fact.

### raw/ Frontmatter

Raw sources ALSO get a small frontmatter block so re-ingests can detect drift:

```yaml
---
source_url: https://example.com/article   # original URL, if applicable
ingested: YYYY-MM-DD
sha256: <hex digest of the raw content below the frontmatter>
---
```

The `sha256:` lets a future re-ingest of the same URL skip processing when content is unchanged,
and flag drift when it has changed. Compute over the body only (everything after the closing
`---`), not the frontmatter itself.

## Tag Taxonomy
[Define 10-20 top-level tags for the domain. Add new tags here BEFORE using them.]

Example for AI/ML:
- Models: model, architecture, benchmark, training
- People/Orgs: person, company, lab, open-source
- Techniques: optimization, fine-tuning, inference, alignment, data
- Meta: comparison, timeline, controversy, prediction

Rule: every tag on a page must appear in this taxonomy. If a new tag is needed,
add it here first, then use it. This prevents tag sprawl.

## Page Thresholds
- **Create a page** when an entity/concept appears in 2+ sources OR is central to one source
- **Add to existing page** when a source mentions something already covered
- **DON'T create a page** for passing mentions, minor details, or things outside the domain
- **Split a page** when it exceeds ~200 lines — break into sub-topics with cross-links
- **Archive a page** when its content is fully superseded — move to `_archive/`, remove from index

## Entity Pages
One page per notable entity. Include:
- Overview / what it is
- Key facts and dates
- Relationships to other entities ([[wikilinks]])
- Source references

## Concept Pages
One page per concept or topic. Include:
- Definition / explanation
- Current state of knowledge
- Open questions or debates
- Related concepts ([[wikilinks]])

## Comparison Pages
Side-by-side analyses. Include:
- What is being compared and why
- Dimensions of comparison (table format preferred)
- Verdict or synthesis
- Sources

## Update Policy
When new information conflicts with existing content:
1. Check the dates — newer sources generally supersede older ones
2. If genuinely contradictory, note both positions with dates and sources
3. Mark the contradiction in frontmatter: `contradictions: [page-name]`
4. Flag for user review in the lint report
```

### index.md 模板

索引按类型分节。每条占一行：wikilink 加摘要。

```markdown
# Wiki Index

> Content catalog. Every wiki page listed under its type with a one-line summary.
> Read this first to find relevant pages for any query.
> Last updated: YYYY-MM-DD | Total pages: N

## Entities
<!-- Alphabetical within section -->

## Concepts

## Comparisons

## Queries
```

**扩容规则：** 任一节的条目超过 50 条时，按首字母或子领域把它拆成子节。索引总条目超过
200 条时，创建一个 `_meta/topic-map.md`，按主题对页面分组以便更快导航。

### log.md 模板

```markdown
# Wiki Log

> Chronological record of all wiki actions. Append-only.
> Format: `## [YYYY-MM-DD] action | subject`
> Actions: ingest, update, query, lint, create, archive, delete
> When this file exceeds 500 entries, rotate: rename to log-YYYY.md, start fresh.

## [YYYY-MM-DD] create | Wiki initialized
- Domain: [domain]
- Structure created with SCHEMA.md, index.md, log.md
```

## 核心操作

### 1. 资料录入

当用户提供一份资料（URL、文件或粘贴的文本）时，把它整合进知识库：

① **留存原始资料：**
   - URL → 用 `web_extract` 取得 markdown，存入 `raw/articles/`
   - PDF → 用 `web_extract`（可处理 PDF），存入 `raw/papers/`
   - 粘贴的文本 → 存入合适的 `raw/` 子目录
   - 给文件起有描述性的名字：`raw/articles/karpathy-llm-wiki-2026.md`
   - **补上原始资料的 frontmatter**（`source_url`、`ingested`，以及正文的 `sha256`）。对同一 URL 再次录入时：重新计算 sha256 并与已存值比对——相同则跳过，不同则标记来源漂移并更新。这项开销足够小，可以在每次录入时执行，从而发现来源被静默改动。

② **与用户讨论要点**——哪些内容有意思、对该领域有什么要紧。（在自动化或定时任务语境中跳过这一步，直接继续。）

③ **检查已有什么**——检索 index.md，并用 `search_files` 查找被提及的实体或概念是否已有页面。这正是知识库不断生长与堆成一堆重复页面的差别所在。

④ **写入或更新知识库页面：**
   - **新实体／新概念：** 只有满足 SCHEMA.md 中的页面门槛（被 2 处以上来源提及，或对单一来源是核心）时才建页
   - **已有页面：** 补充新信息、更新事实、推进 `updated` 日期。新信息与既有内容冲突时，按更新策略处理。
   - **交叉引用：** 每个新建或更新的页面都必须通过 `[[wikilinks]]` 链接到至少 2 个其他页面。核实既有页面是否已回链。
   - **标签：** 只使用 SCHEMA.md 中标签体系里的标签
   - **出处：** 在综合 3 处以上来源的页面上，为论断可追溯到具体来源的段落追加
     `^[raw/articles/source.md]` 标记。
   - **置信度：** 对观点成分重、变化快或仅来自单一来源的论断，在 frontmatter 中设
     `confidence: medium` 或 `low`。除非论断得到多处来源的充分支持，不要标 `high`。

⑤ **更新导航：**
   - 把新页面按字母顺序加入 `index.md` 的正确分节
   - 更新 index 表头中的「Total pages」计数与「Last updated」日期
   - 追加到 `log.md`：`## [YYYY-MM-DD] ingest | Source Title`
   - 在日志条目中列出创建或更新过的每个文件

⑥ **汇报变更**——向用户列出创建或更新过的每个文件。

一份资料可能触发 5-15 个知识库页面的更新。这属于正常且期望的结果，正是累积效应。

### 2. 查询

当用户就知识库所属领域提问时：

① **读 `index.md`** 找出相关页面。
② **对 100 个以上页面的知识库**，还要对所有 `.md` 文件执行 `search_files` 检索关键词——
   仅靠索引可能漏掉相关内容。
③ **用 `read_file` 读取相关页面**。
④ **基于已编译的知识综合出答案**。引用你所依据的知识库页面：「基于 [[page-a]] 和
   [[page-b]]……」
⑤ **把有价值的答案回填**——如果答案是实质性的对比、深度分析或新的综合，在 `queries/`
   或 `comparisons/` 中建一个页面。不要回填琐碎的查询——只回填重新推导会很费力的答案。
⑥ **更新 log.md**，记录这次查询以及是否已回填。

### 3. 检查

当用户要求对知识库执行检查、健康核查或审计时：

① **孤立页面：** 找出没有任何其他页面 `[[wikilinks]]` 入链的页面。
```python
# Use execute_code for this — programmatic scan across all wiki pages
import os, re
from collections import defaultdict
wiki = "<WIKI_PATH>"
# Scan all .md files in entities/, concepts/, comparisons/, queries/
# Extract all [[wikilinks]] — build inbound link map
# Pages with zero inbound links are orphans
```

② **失效的 wikilink：** 找出指向不存在页面的 `[[links]]`。

③ **索引完整性：** 每个知识库页面都应出现在 `index.md` 中。把文件系统与索引条目做比对。

④ **frontmatter 校验：** 每个知识库页面都必须具备全部必需字段（title、created、updated、
   type、tags、sources）。标签必须在标签体系之内。

⑤ **陈旧内容：** `updated` 日期比提及相同实体的最新来源早 90 天以上的页面。

⑥ **矛盾：** 同一主题上论断互相冲突的页面。查找共享标签／实体却陈述不同事实的页面。把所有带 `contested: true` 或 `contradictions:` frontmatter 的页面列出供用户复核。

⑦ **质量信号：** 列出 `confidence: low` 的页面，以及只引用单一来源却没有设置置信度字段的页面——这些页面既适合补充旁证，也适合降级为 `confidence: medium`。

⑧ **来源漂移：** 对 `raw/` 中每个带 `sha256:` frontmatter 的文件重新计算哈希并标记不匹配者。不匹配说明原始文件被改过（不应发生——`raw/` 是不可修改的），或者录入的 URL 后来发生了变化。这不算硬错误，但值得报告。

⑨ **页面规模：** 标记超过 200 行的页面——它们是待拆分的候选。

⑩ **标签审计：** 列出所有在用的标签，标记任何不在 SCHEMA.md 标签体系中的标签。

⑪ **日志轮转：** log.md 超过 500 条时执行轮转。

⑫ **汇报发现**，附上具体文件路径与建议动作，按严重程度分组（失效链接 > 孤立页面 >
   来源漂移 > 有争议页面 > 陈旧内容 > 体例问题）。

⑬ **追加到 log.md：** `## [YYYY-MM-DD] lint | N issues found`

### 4. 类型化图谱（可选启用）

只在用户要求图谱形态的工作时使用：类型化关系（「谁收购了谁」）、多跳问题、合并重复实体，或事件时间线。先读 `references/typed-graph.md`。它增加一个可选的 `relations:` frontmatter
字段，并在 `SCHEMA.md` 中增加一节 `## Relations`（仅在用户同意后才写入）；它从不改变普通的录入流程，而且每次实体合并都会先向用户提议、再执行。没有该结构规约章节的知识库不处于图谱模式。

## 知识库日常操作

### 检索

```bash
# Find pages by content
search_files "transformer" path="$WIKI" file_glob="*.md"

# Find pages by filename
search_files "*.md" target="files" path="$WIKI"

# Find pages by tag
search_files "tags:.*alignment" path="$WIKI" file_glob="*.md"

# Recent activity
read_file "$WIKI/log.md" offset=<last 20 lines>
```

### 批量录入

一次录入多份资料时，把更新合并批处理：
1. 先读完所有资料
2. 识别所有资料中的全部实体与概念
3. 一次性检查它们各自对应的既有页面（一趟检索，而不是 N 趟）
4. 一趟完成页面的创建与更新（避免重复更新）
5. 最后一次性更新 index.md
6. 写一条覆盖整批的日志条目

### 归档

当内容被完全取代，或领域范围发生变化时：
1. 若 `_archive/` 目录不存在则创建
2. 把页面按原路径移入 `_archive/`（例如 `_archive/entities/old-page.md`）
3. 从 `index.md` 中移除
4. 更新所有链接到它的页面——把 wikilink 换成纯文本加「(archived)」
5. 记录归档动作

### Obsidian 集成

知识库目录开箱即可作为一个 Obsidian 库使用：
- `[[wikilinks]]` 渲染为可点击的链接
- Graph View 把知识网络可视化
- YAML frontmatter 驱动 Dataview 查询
- `raw/assets/` 目录存放以 `![[image.png]]` 引用的图片

为取得最佳效果：
- 把 Obsidian 的附件目录设为 `raw/assets/`
- 在 Obsidian 设置中启用「Wikilinks」（通常默认开启）
- 安装 Dataview 插件，以支持 `TABLE tags FROM "entities" WHERE contains(tags, "company")`
  这类查询

如果同时使用 Obsidian 技能，把 `OBSIDIAN_VAULT_PATH` 设为与知识库路径相同的目录。

### Obsidian Headless（服务器与无图形界面的机器）

在没有显示器的机器上，用 `obsidian-headless` 代替桌面应用。它通过 Obsidian Sync 同步库而不需要图形界面——适合运行在服务器上、向知识库写入，而由另一台设备上的 Obsidian 桌面端读取这个库的智能体。

**安装配置：**
```bash
# Requires Node.js 22+
npm install -g obsidian-headless

# Login (requires Obsidian account with Sync subscription)
ob login --email <email> --password '<password>'

# Create a remote vault for the wiki
ob sync-create-remote --name "LLM Wiki"

# Connect the wiki directory to the vault
cd ~/wiki
ob sync-setup --vault "<vault-id>"

# Initial sync
ob sync

# Continuous sync (foreground — use systemd for background)
ob sync --continuous
```

**通过 systemd 持续后台同步：**
```ini
# ~/.config/systemd/user/obsidian-wiki-sync.service
[Unit]
Description=Obsidian LLM Wiki Sync
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=/path/to/ob sync --continuous
WorkingDirectory=%h/wiki
Restart=on-failure
RestartSec=10

[Install]
WantedBy=default.target
```

```bash
systemctl --user daemon-reload
systemctl --user enable --now obsidian-wiki-sync
# Enable linger so sync survives logout:
sudo loginctl enable-linger $USER
```

这样智能体就能在服务器上写入 `~/wiki`，而你在笔记本或手机上用 Obsidian 浏览同一个库——
改动在几秒内出现。

## 易错点

- **绝不修改 `raw/` 中的文件**——资料不可修改。更正写在知识库页面里。
- **始终先完成定位**——在新会话中执行任何操作之前，先读 SCHEMA、index 与近期日志。跳过这一步会造成重复页面和漏掉的交叉引用。
- **始终更新 index.md 与 log.md**——跳过会让知识库退化。它们是导航的骨架。
- **不要为顺带提及创建页面**——遵循 SCHEMA.md 中的页面门槛。一个名字只在脚注中出现一次，不足以建一个实体页面。
- **不要创建没有交叉引用的页面**——孤立页面等于不可见。每个页面必须链接到至少 2 个其他页面。
- **frontmatter 是必需的**——它支撑检索、过滤与陈旧检测。
- **标签必须来自标签体系**——自由标签会退化为噪声。先把新标签加进 SCHEMA.md，再使用。
- **保持页面可快速浏览**——一个知识库页面应能在 30 秒内读完。超过 200 行的页面要拆分。把细致的分析移到专门的深度页面。
- **批量更新之前先询问**——如果一次录入会触及 10 个以上既有页面，先与用户确认范围。
- **轮转日志**——log.md 超过 500 条时，把它重命名为 `log-YYYY.md` 并重新开始。智能体应在检查时核对日志规模。
- **显式处理矛盾**——不要静默覆盖。记录双方论断与日期，在 frontmatter 中标记，并提请用户复核。

## 相关工具

[llm-wiki-compiler](https://github.com/atomicmemory/llm-wiki-compiler) 是一个 Node.js CLI，受同样的 Karpathy 思路启发，把资料编译成概念知识库。它兼容 Obsidian，因此想要定时或
CLI 驱动的编译流水线的用户，可以让它指向本技能所维护的同一个库。取舍是：它自行决定页面生成（取代智能体对是否建页的判断），并且针对小规模语料调优。需要智能体在环的判断与整理时使用本技能；需要对一个资料目录做批量编译时使用 llmwiki。
