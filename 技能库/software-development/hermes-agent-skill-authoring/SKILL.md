---
name: hermes-agent-skill-authoring
description: "用于在 hermes-agent 仓库内编写 SKILL.md 时：frontmatter 与结构。"
version: 2.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [skills, authoring, hermes-agent, conventions, skill-md]
    related_skills: [requesting-code-review]
---

# 编写 Hermes-Agent 技能（仓库内）

## 概述

SKILL.md 可以存在于两处：

1. **用户本地：** `~/.hermes/skills/<maybe-category>/<name>/SKILL.md` — 个人级，不共享。经由 `skill_manage(action='create')` 创建。
2. **仓库内（本技能即针对此情形）：** hermes-agent 仓库内的 `skills/<category>/<name>/SKILL.md` 或 `optional-skills/<category>/<name>/SKILL.md` — 提交入库，随包发布。使用 `write_file` + `git add`。`skill_manage(action='create')` 不会写入这棵树。

仓库内技能必须满足本仓库的**硬线编写标准**（见 AGENTS.md 中的 “Skill authoring standards (HARDLINE)”——该节是权威依据；本技能是操作层面的逐步指南）。审查者会拒绝违反这些标准的 PR，因此一开始就达标比事后再返工更省事。

## 使用时机

- 用户要求你“在这个分支 / 仓库 / 提交里”添加一个技能
- 你正在提交一段应随 hermes-agent 一同发布的可复用工作流
- 你正在编辑 `skills/` 或 `optional-skills/` 下已有技能（小改动用 `patch`，重写用 `write_file`；对仓库内技能，`skill_manage` 仍可用于 patch，但不可用于 `create`）
- 不适用于：`~/.hermes/skills/` 下的个人技能（直接用 `skill_manage` 即可）

## 先决定层级：内置（Bundled）还是可选（Optional）

- **内置（`skills/<category>/`）** — 日常高频行为、对多种用户类型广泛有用、占用低。硬性门槛：你能面不改色地说出“会有用户每月在 5 个以上会话中加载它”。
- **可选（`optional-skills/<category>/`）** — 小众、垂直领域专用（区块链、游戏、金融、单一应用）、周期性作业/任务型技能，或任何偏重的东西。通过 `hermes skills install official/<category>/<skill>` 安装。

**拿不准时，选可选层。** 之后提升层级很容易；降级则是徒增折腾。“凡是需要的人都会觉得有用”是可选层的论据，而非内置层的。

按工具本身是什么来选分类，而不是它感觉像什么（AI 智能体 CLI 归入 `autonomous-ai-agents/`，即便它“感觉像效率工具”）。用 `search_files(pattern='*', target='files', path='skills')` 确认已有分类，不要随意发明新的顶层分类。

**不写路由器 / 索引 / 枢纽型技能。** 核心内容只是一张指向同级技能的路由表的技能，既多引入一次跳转，又重复了同级技能自身的 `When to Use` 触发条件。如果去掉“改用某某技能”这类指引后该技能就是空的，那就不要写它——技能目录与各同级的触发条件已经承担了这项工作。

## 必需的 Frontmatter

校验器的权威依据：`tools/skill_manager_tool.py::_validate_frontmatter`。校验器的硬性要求：

- 以 `---` 作为最前面的字节起始（不得有前导空行）。
- 在正文之前以 `\n---\n` 收尾。
- 能解析为 YAML 映射。
- 存在 `name` 字段。
- 存在 `description` 字段（校验器上限 1024 字符——但请看下文仓库硬线，那要严格得多）。
- 收尾 `---` 之后有非空正文。

仓库标准形态（所有字段都应有，即便校验器并不强制）：

```yaml
---
name: my-skill-name               # lowercase, hyphens, ≤64 chars (MAX_NAME_LENGTH)
description: Concise capability statement, under sixty chars.
version: 0.1.0                    # semver; new skills start at 0.1.0
author: Real Name (github-handle), Hermes Agent
license: MIT
platforms: [linux, macos, windows]   # audit, don't guess — see Platform Gating
metadata:
  hermes:
    tags: [Short, Descriptive, Tags]
    related_skills: [other-in-repo-skill]
---
```

### `description` 规则（硬线——校验器的 1024 并非标准）

- **≤ 60 字符。** 一句话。以句号结尾。
- 陈述能力，而非实现，且不要重复技能名或其分类名（索引会在技能上方打印分类）。
- 不使用营销词汇（“powerful”、“comprehensive”、“seamless”、“advanced”）。
- 60 是系统提示词技能索引显示的宽度；`skill_manage` 会拒绝超过该长度的新建或变更的 description，索引则会按词边界截断过长的历史 description。
- 若 description 中含有 `:`，请用双引号包裹，否则 YAML 会把它解析为映射，导致文档生成器崩溃。引号不计入 60 字符。

好：`Track named companies for material news with cited digests.`
差：`Use when a user asks to monitor named competitors or companies for product launches, pricing changes, funding, ...`（240 字符——审查时会被拒绝）

### `author` 规则

- **先**署人，再署 “Hermes Agent” 作为次要协作者：`Ben Barclay (benbarclay), Hermes Agent`。
- 对贡献型技能，绝不可只写 `author: Hermes Agent`——要归功于人而非工具，即使（尤其是）文本是由智能体起草的。
- 维护者自撰技能：`Teknium (teknium1), Hermes Agent`。

### `related_skills` 规则

- 每个条目都必须解析到与你的 PR 相同树状态下的、已存在的**仓库内**技能。不要引用仅处于计划中、位于其他 PR，或只存在于 `~/.hermes/skills/` 的技能。
- 逐个核验条目：`search_files(pattern='<name>', target='files', path='skills')`（并检查 `optional-skills/`）。

## 平台门控：审计，不要凭想当然

`platforms:` 按宿主操作系统门控加载。依据技能的正文与脚本实际调用了什么来设定：

| 技能仅使用…… | `platforms:` |
|---|---|
| Hermes 工具 + 标准库 Python + 跨平台 CLI | `[linux, macos, windows]` |
| bash 管道、`grep`/`awk`/`sed` 链条、heredoc | `[linux, macos]` |
| `osascript`、`defaults`、`pmset` | `[macos]` |
| `apt`/`systemctl`/`/proc` | `[linux]` |

<!-- no-tmp: ok — 这是技能作者必须避免的反模式命名 -->
在 `scripts/` 中应搜索的仅 POSIX 信号：`fcntl`、`termios`、`pty`、`os.fork`、`os.killpg`、`signal.SIGKILL`、`os.kill(pid, 0)` 存活性检查、硬编码的 `/tmp` `/proc` `/etc`。默认姿态：先修跨平台（`tempfile.gettempdir()`、`pathlib.Path`、`psutil.pid_exists`）；仅当该依赖确实绑定于特定平台时，才把门控收窄，并在 `## Pitfalls` 中说明理由。

## 篇幅上限

- 完整 SKILL.md：强制 ≤ 100,000 字符（`MAX_SKILL_CONTENT_CHARS`），但目标是**简单技能约 100 行，复杂技能约 200 行**。同级技能多在 8-14k 字符。
- 体积大或仅特定分支需要的材料放进 `references/*.md`、`templates/` 或 `scripts/` —— 由 SKILL.md 指向它们，而不是内联。
- 不要指望模型每次调用都内联写出解析器或非平凡逻辑——在 `scripts/` 里放一个辅助脚本，并按路径引用它。

## 正文结构（现代章节顺序）

```
# <Skill> Skill
2-3 sentence intro: what it does, what it doesn't do, dependency stance.

## When to Use          — bulleted triggers (+ "Don't use for:" counter-triggers)
## Prerequisites        — exact env vars, installs, API key sourcing
## How to Run           — canonical invocation through the `terminal` tool
## Quick Reference      — flat command list, no narration
## Procedure            — numbered steps, each with a checkable completion criterion
## Pitfalls             — known limits, things that look broken but aren't
## Verification         — how to prove the skill worked
```

并非每个章节都适用于每个技能（纯流程型任务技能可能没有 Quick Reference），但 When to Use + 可执行的正文 + Pitfalls + Verification 是最低要求。删掉营销式开场、无实际作用的 “Setup Check”，以及已经写在 Prerequisites 里的环境变量的重复解释。

### 引用 Hermes 工具，而不是裸 shell

当技能需要某项能力时，用反引号写出对应的 Hermes 工具名：`terminal`、`read_file`、`write_file`、`patch`、`search_files`、`web_search`、`web_extract`、`browser_exec`、`vision_analyze`、`delegate_task`、`cronjob`。不要写出智能体已经包装好的 shell 工具（`grep` → `search_files`，`cat` → `read_file`，`sed`/`awk` → `patch`，`find`/`ls` → `search_files target='files'`）。CLI 包装型技能应把调用写成 `terminal(command="{tool} ...", timeout=...)` 的形式——裸 shell 散文（“运行 `foo --version`”）属于会被审查阻断的不合规项。若技能依赖某个 MCP 服务器，请写出其名称，并在 Prerequisites 中说明配置方法。

### 绝不使用机器本地路径

写仓库相对路径（`skills/...`、`tools/skill_manager_tool.py`）。把 `/home/<you>/...` 这类路径写进已提交的技能，会破坏其他每个用户的使用，并立即成为审查红旗。

## 写作质量原则

技能的存在是为了让智能体的流程更可预测——使智能体可靠地遵循同一套有用的纪律。

1. **为流程的可预测性做优化。** 如果一行文字不改变行为，就删掉它。
2. **选择合适的上下文负载。** description 每回合都要付出代价；细节应放在正文或链接的参考文档中。
3. **以完成判据结束每一步。** 可检查，且在重要时应尽量穷尽：“每个被改动的文件都已交代清楚”胜过“总结改动”。
4. **把规则与它所管辖的概念放在一起。**
5. **使用强引导词**（“tight loop”、“root cause”、“regression test”），而非冗长的重复解释。
6. **删除重复与无实际作用的内容。** “要小心”和“遵循最佳实践”不会改变模型行为——替换为可检查的判据，或直接删除。

## 测试与文档（仓库内技能必需）

1. **测试**放在 `tests/skills/test_<skill>_skill.py` —— 仅用标准库 + pytest + `unittest.mock`，不联网。通过 `scripts/run_tests.sh tests/skills/test_<skill>_skill.py -q` 运行。（通用的 `tests/tools/test_skill_manager_tool.py` 通过，对你自己的技能毫无证明力。）
2. **文档重生成：** 运行 `python apps/docs/scripts/generate-skill-docs.py`，然后执行范围纪律——该生成器会重写每一个自动生成页面。对不属于你的内容执行 `git checkout --`；最终差异必须只显示你的 SKILL.md、你那一页 per-skill 文档页、一行目录条目，以及 `apps/docs/src/lib/navigation-data.ts` 中一行插入（用 `search_files(pattern='<your-slug>', path='apps/docs/src/lib/navigation-data.ts')` 核验——恰好一处命中，否则该页面就是孤儿）。
3. **`.env.example`**（仅当技能需要新的环境变量）：一个清晰界定的注释块；文件其余部分一概不动。

## 工作流

1. **调研同级技能**：用 `search_files(target='files')` 查看目标分类，并阅读 2-3 个同级 SKILL.md 以匹配语气与结构。优先扩展现有技能，而不是创建窄口径的同级新技能。
2. **决定层级与分类**（见上文）。拿不准时选可选层——且宁可推送前先问，而不要默认处理。
3. **起草**：用 `write_file` 写到 `skills/<category>/<name>/SKILL.md`（或 `optional-skills/...`）。
4. **本地校验**：
   ```python
   import re, pathlib
   from ruamel.yaml import YAML
   content = pathlib.Path("skills/<category>/<name>/SKILL.md").read_text()
   assert content.startswith("---")
   m = re.search(r'\n---\s*\n', content[3:])
   fm = YAML(typ="safe").load(content[3:m.start()+3])
   assert "name" in fm and "description" in fm
   assert len(fm["description"]) <= 60, f"description {len(fm['description'])} chars — hardline is 60"
   assert fm["description"].endswith(".")
   assert "platforms" in fm
   assert len(content) <= 100_000
   ```
   同时核验每个 `related_skills` 条目都存在于仓库内。
5. **加测试 + 重生成文档**（见上一节）。
6. **Git 添加 + 提交**到当前活动分支；开一个 PR。
7. **注意：** 当前会话的技能加载器是带缓存的——`skill_view` / `skills_list` 在新会话之前不会看到新技能。这是预期行为，不是缺陷。

## 编辑仓库内已有技能

- **小修补：** `skill_manage(action='patch', ...)` 对仓库内技能可用，`patch` 也可用。
- **大改写：** 用 `write_file` 写入整个 SKILL.md。
- **支撑文件：** 用 `write_file` 写到技能目录下的 `references/`、`templates/` 或 `scripts/`。
- **始终提交**——仓库内技能是源码，不是运行时状态。frontmatter 变更后要重跑文档生成器。

## 常见陷阱

1. **对仓库内技能使用 `skill_manage(action='create')`。** 它会写到 `~/.hermes/skills/`，而非仓库树。应使用 `write_file`。
2. **把校验器的限制当成标准。** 校验器允许 1024 字符的 description；审查则拒绝任何超过 60 字符的。校验器不检查 `platforms:`、author 格式、测试或文档——审查会检查。
3. **贡献型技能写成 `author: Hermes Agent`。** 要先归功于人。
4. **`---` 之前有前导空白。** 任何前导空行或 BOM 都会导致校验失败。
5. **description 过于笼统，或触发词被埋在第 57 个字符之后。**
6. **`related_skills` 指向仓库内不存在的技能**（用户本地的、计划中的，或处于另一个 PR 中的）。
7. **重复造同级技能。** 先调研该分类；优先扩展而不是另起同级。
8. **跳过文档生成器，或推送它带来的无关漂移。** 两个方向都是错的：不重生成 = 技能成了没有文档页的孤儿；盲目重生成 = 差异膨胀，充满其他技能的漂移。
9. **期望当前会话能看到新技能。** 加载器在会话开始时初始化。
10. **让技能堆积沉淀。** 添加一条规则时，删掉它所取代的旧表述。

## 验证清单

- [ ] 层级是刻意决定的（内置门槛：每月 5 个以上会话；否则 `optional-skills/`）
- [ ] 文件位于 `skills/<category>/<name>/SKILL.md` 或 `optional-skills/<category>/<name>/SKILL.md`
- [ ] Frontmatter 以 `---` 从第 0 字节开始，并以 `\n---\n` 收尾
- [ ] `name`、`description`、`version`、`author`、`license`、`platforms`、`metadata.hermes.{tags, related_skills}` 全部存在
- [ ] description ≤ 60 字符、一句话、以句号结尾、无营销词汇
- [ ] `author` 先署人类贡献者
- [ ] `platforms:` 已对照实际正文/脚本审计，而非从同级技能照抄
- [ ] 每个 `related_skills` 条目都能在仓库内解析
- [ ] 正文遵循现代章节顺序；命令通过 Hermes 工具的形式表达
- [ ] 文件中任何地方都没有机器本地路径
- [ ] 每个有序步骤都有可检查的完成判据
- [ ] 测试位于 `tests/skills/test_<skill>_skill.py`，在 `scripts/run_tests.sh` 下通过
- [ ] 文档已按范围纪律重生成；侧边栏中该 slug 恰好一条条目
- [ ] 已在目标分支上 `git add` + 提交；PR 已开
