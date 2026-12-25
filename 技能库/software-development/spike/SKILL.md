---
name: spike
description: "用于在正式构建前通过一次性实验验证设想时。"
version: 1.0.0
author: Hermes Agent (adapted from gsd-build/get-shit-done)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [spike, prototype, experiment, feasibility, throwaway, exploration, research, planning, mvp, proof-of-concept]
    related_skills: [sketch, subagent-driven-development]
---

# Spike

当用户希望在进行正式构建之前**先摸清一个设想**时使用本技能 —— 验证可行性、
比较多种方案，或暴露那些无论做多少调研都无法回答的未知项。Spike 在设计上就是一次性的。
在它取得应有的结论后即行丢弃。

当用户说出“让我试试这个”“我想看看 X 能不能行”“用 spike 验证一下”“在我决定做 Y 之前”
“快速做个 Z 的原型”“这到底有没有可能？”或“比较 A 和 B”之类的话时，加载本技能。

## 何时不要使用本技能

- 答案可以从文档或阅读代码中得知 —— 只做调研，不要构建
- 这项工作属于生产路径 —— 改用 `plan` 技能
- 设想已经验证完毕 —— 直接进入实现

## 如果用户已安装完整的 GSD 系统

如果 `gsd-spike` 作为同级技能出现（通过 `npx get-shit-done-cc --hermes` 安装），
当用户需要完整的 GSD 工作流时优先使用 **`gsd-spike`**：
持久化的 `.planning/spikes/` 状态、跨会话的 MANIFEST 追踪、Given/When/Then 结论格式，
以及与 GSD 其余部分集成的提交模式。本技能是轻量的独立版本，
面向没有（或不想使用）完整系统的用户。

## 核心方法

无论规模大小，每个 spike 都遵循以下循环：

```
decompose  →  research  →  build  →  verdict
   ↑__________________________________________↓
                  iterate on findings
```

### 1. 分解

把用户的设想拆解为 **2-5 个相互独立的可行性问题**。每个问题就是一个 spike。
用 Given/When/Then 框架以表格呈现：

| # | Spike | 验证内容（Given/When/Then） | 风险 |
|---|-------|----------------------------|------|
| 001 | websocket-streaming | 给定一个 WS 连接，当 LLM 流式输出 token 时，客户端接收分块耗时 < 100ms | 高 |
| 002a | pdf-parse-pdfjs | 给定一个多页 PDF，当用 pdfjs 解析时，可提取出结构化文本 | 中 |
| 002b | pdf-parse-camelot | 给定一个多页 PDF，当用 camelot 解析时，可提取出结构化文本 | 中 |

**Spike 类型：**
- **standard** —— 单一方案回答单一问题
- **comparison** —— 同一问题，不同方案（共用编号，字母后缀 `a`/`b`/`c`）

**好的 spike 问题：** 具体、可观察输出的可行性问题。
**差的 spike 问题：** 过于宽泛、没有可观察输出，或只是“读一下 X 的文档”。

**按风险排序。** 最有可能否决整个设想的 spike 最先执行。
如果困难部分行不通，先做简单部分毫无意义。

**跳过分解** 仅当用户已经确切知道要验证什么并明确说明。此时将其设想作为单个 spike 处理。

### 2. 对齐（针对多 spike 设想）

呈现 spike 表格。询问：“按此顺序全部构建，还是调整？”让用户在写入任何代码之前
删除、重排或重新表述条目。

### 3. 调研（每个 spike，在构建之前）

Spike 并非无需调研 —— 你要调研到足以选出正确方案，然后才构建。每个 spike：

1. **简要说明。** 2-3 句话：本 spike 是什么、为何重要、关键风险。
2. **列出竞争方案**（如果确实存在选择）：

   | 方案 | 工具/库 | 优点 | 缺点 | 状态 |
   |----------|-------------|------|------|--------|
   | ... | ... | ... | ... | maintained / abandoned / beta |

3. **选定一个。** 说明理由。若 2 个以上方案都可信，在 spike 内部快速构建变体。
4. **跳过调研**（适用于无外部依赖的纯逻辑）。

调研步骤使用 Hermes 工具：

- `web_search("python websocket streaming libraries 2025")` —— 寻找候选
- `web_extract(urls=["https://websockets.readthedocs.io/..."])` —— 阅读实际文档（返回 markdown）
- `terminal("pip show websockets | grep Version")` —— 查看项目 venv 中已安装的版本

对于没有文档页面的库，克隆后通过 `read_file` 阅读其 `README.md` / `examples/`。
Context7 MCP（若用户已配置）也是不错的来源 —— `mcp_*_resolve-library-id` 然后 `mcp_*_query-docs`。

### 4. 构建

每个 spike 一个目录。保持独立。

```
spikes/
├── 001-websocket-streaming/
│   ├── README.md
│   └── main.py
├── 002a-pdf-parse-pdfjs/
│   ├── README.md
│   └── parse.js
└── 002b-pdf-parse-camelot/
    ├── README.md
    └── parse.py
```

**优先选择用户可交互的形式。** 当 spike 唯一的输出只是一行“it works”的日志时，它是失败的。
用户希望*感受*到 spike 在工作。默认选项按偏好顺序为：

1. 可运行的 CLI，接受输入并打印可观察的输出
2. 最小化的 HTML 页面，演示该行为
3. 带单个端点的小型 Web 服务器
4. 用可识别断言验证该问题的单元测试

**深度优先于速度。** 绝不在一次顺利路径运行后就宣称“it works”。测试边界情况。
跟进意外的发现。只有当调查过程诚实，结论才值得信任。

**避免**（除非该 spike 明确需要）：复杂的包管理、构建工具/打包器、Docker、env 文件、
配置系统。一切写死 —— 这是一次 spike。

**构建一个 spike** —— 典型的工具序列：

```
terminal("mkdir -p spikes/001-websocket-streaming")
write_file("spikes/001-websocket-streaming/README.md", "# 001: websocket-streaming\n\n...")
write_file("spikes/001-websocket-streaming/main.py", "...")
terminal("cd spikes/001-websocket-streaming && python main.py")
# Observe output, iterate.
```

**并行对比 spike（002a / 002b）—— 委派。** 当两种方案可以并行运行且都需要真正的工程
（而非 10 行的原型）时，用 `delegate_task` 分发：

```
delegate_task(tasks=[
    {"goal": "Build 002a-pdf-parse-pdfjs: ...", "toolsets": ["terminal", "file", "web"]},
    {"goal": "Build 002b-pdf-parse-camelot: ...", "toolsets": ["terminal", "file", "web"]},
])
```

每个子智能体返回各自的结论；由你撰写正面对比。

### 5. 结论

每个 spike 的 `README.md` 以如下内容收尾：

```markdown
## Verdict: VALIDATED | PARTIAL | INVALIDATED

### What worked
- ...

### What didn't
- ...

### Surprises
- ...

### Recommendation for the real build
- ...
```

**VALIDATED** = 核心问题得到肯定回答，并有证据支撑。
**PARTIAL** = 在 X、Y、Z 约束下可行 —— 记录这些约束。
**INVALIDATED** = 不可行，原因如下。这同样是一次成功的 spike。

## 对比型 spike

当两种方案回答同一问题（002a / 002b）时，**连续**构建它们，
然后在末尾做一次正面对比：

```markdown
## Head-to-head: pdfjs vs camelot

| Dimension | pdfjs (002a) | camelot (002b) |
|-----------|--------------|----------------|
| Extraction quality | 9/10 structured | 7/10 table-only |
| Setup complexity | npm install, 1 line | pip + ghostscript |
| Perf on 100-page PDF | 3s | 18s |
| Handles rotated text | no | yes |

**Winner:** pdfjs for our use case. Camelot if we need table-first extraction later.
```

## 前沿模式（挑选下一轮 spike）

若已存在若干 spike，且用户问“接下来该验证什么？”，遍历现有目录并查找：

- **集成风险** —— 两个已验证的 spike 触及同一资源，但此前各自独立测试
- **数据交接** —— 假定 spike A 的输出与 spike B 的输入兼容，但从未验证
- **设想中的缺口** —— 假定具备但未经证实的能力
- **替代方案** —— 针对 PARTIAL 或 INVALIDATED 的 spike 尝试不同角度

用 Given/When/Then 形式提出 2-4 个候选。让用户挑选。

## 输出

- 在仓库根目录创建 `spikes/`（若用户遵循 GSD 约定则为 `.planning/spikes/`）
- 每个 spike 一个目录：`NNN-descriptive-name/`
- 每个 spike 的 `README.md` 记录问题、方案、结果、结论
- 代码保持一次性 —— 若要花 2 天“清理成生产代码”，那本就不是好 spike

## 来源说明

改编自 GSD（Get Shit Done）项目的 `/gsd-spike` 工作流 —— MIT © 2025 Lex Christopherson
([gsd-build/get-shit-done](https://github.com/gsd-build/get-shit-done))。
完整的 GSD 系统提供持久化的 spike 状态、MANIFEST 追踪，以及与更广泛的
规范驱动开发流水线的集成；用 `npx get-shit-done-cc --hermes --global` 安装。
