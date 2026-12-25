---
name: baoyu-infographic
description: "用于生成信息图时：21 种版面 × 21 种风格（信息图, 可视化）。"
version: 1.56.1
author: 宝玉 (JimLiu)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [infographic, visual-summary, creative, image-generation]
    homepage: https://github.com/JimLiu/baoyu-skills#baoyu-infographic
---

# 信息图生成器

改编自 [baoyu-infographic](https://github.com/JimLiu/baoyu-skills)，以适配 Hermes Agent 的工具生态。

两个维度：**版面**（信息结构）× **风格**（视觉美学）。任意版面可与任意风格自由组合。

## 何时使用

当用户要求创建信息图、可视化摘要、信息图形，或使用「信息图」「可视化」「高密度信息大图」等表述时触发本技能。用户提供内容（文本、文件路径、URL 或主题），并可选择指定版面、风格、宽高比或语言。

## 选项

| 选项 | 取值 |
|--------|--------|
| 版面 | 21 种选项（见版面库），默认：bento-grid |
| 风格 | 21 种选项（见风格库），默认：craft-handmade |
| 宽高比 | 命名取值：landscape（16:9）、portrait（9:16）、square（1:1）。自定义：任意 W:H 比例（例如 3:4、4:3、2.35:1） |
| 语言 | en、zh、ja 等 |

## 版面库

| 版面 | 适用内容 |
|--------|----------|
| `linear-progression` | 时间线、流程、教程 |
| `binary-comparison` | A 与 B 对比、前后对比、利弊 |
| `comparison-matrix` | 多因素比较 |
| `hierarchical-layers` | 金字塔、优先级层级 |
| `tree-branching` | 分类、分类体系 |
| `hub-spoke` | 中心概念及其相关项 |
| `structural-breakdown` | 分解视图、剖面 |
| `bento-grid` | 多个主题、概览（默认） |
| `iceberg` | 表层与隐藏层面 |
| `bridge` | 问题与解决方案 |
| `funnel` | 转化、筛选 |
| `isometric-map` | 空间关系 |
| `dashboard` | 指标、KPI |
| `periodic-table` | 分类集合 |
| `comic-strip` | 叙事、序列 |
| `story-mountain` | 情节结构、张力曲线 |
| `jigsaw` | 相互关联的部分 |
| `venn-diagram` | 重叠概念 |
| `winding-roadmap` | 历程、里程碑 |
| `circular-flow` | 循环、周期性流程 |
| `dense-modules` | 高密度模块、数据密集型指南 |

完整定义：`references/layouts/<layout>.md`

## 风格库

| 风格 | 说明 |
|-------|-------------|
| `craft-handmade` | 手绘、纸艺（默认） |
| `claymation` | 3D 黏土人偶、定格动画 |
| `kawaii` | 日式可爱、粉彩色 |
| `storybook-watercolor` | 柔和手绘、奇趣 |
| `chalkboard` | 黑板上的粉笔 |
| `cyberpunk-neon` | 霓虹光晕、未来感 |
| `bold-graphic` | 漫画风格、半色调 |
| `aged-academia` | 复古科学、深褐色调 |
| `corporate-memphis` | 扁平矢量、鲜艳 |
| `technical-schematic` | 蓝图、工程 |
| `origami` | 折纸、几何 |
| `pixel-art` | 复古 8 位 |
| `ui-wireframe` | 灰度界面线框稿 |
| `subway-map` | 交通线路图 |
| `ikea-manual` | 极简线稿 |
| `knolling` | 有序平铺 |
| `lego-brick` | 积木搭建 |
| `pop-laboratory` | 蓝色网格、坐标标记、实验室精度 |
| `morandi-journal` | 手绘涂鸦、莫兰迪暖色调 |
| `retro-pop-grid` | 1970 年代复古波普艺术、瑞士网格、粗描边 |
| `hand-drawn-edu` | 马卡龙粉彩、手绘抖动、火柴人 |

完整定义：`references/styles/<style>.md`

## 推荐组合

| 内容类型 | 版面 + 风格 |
|--------------|----------------|
| 时间线/历史 | `linear-progression` + `craft-handmade` |
| 分步说明 | `linear-progression` + `ikea-manual` |
| A 与 B 对比 | `binary-comparison` + `corporate-memphis` |
| 层级 | `hierarchical-layers` + `craft-handmade` |
| 重叠 | `venn-diagram` + `craft-handmade` |
| 转化 | `funnel` + `corporate-memphis` |
| 循环 | `circular-flow` + `craft-handmade` |
| 技术 | `structural-breakdown` + `technical-schematic` |
| 指标 | `dashboard` + `corporate-memphis` |
| 教学 | `bento-grid` + `chalkboard` |
| 历程 | `winding-roadmap` + `storybook-watercolor` |
| 分类 | `periodic-table` + `bold-graphic` |
| 产品指南 | `dense-modules` + `morandi-journal` |
| 技术指南 | `dense-modules` + `pop-laboratory` |
| 趋势指南 | `dense-modules` + `retro-pop-grid` |
| 教学图示 | `hub-spoke` + `hand-drawn-edu` |
| 流程教程 | `linear-progression` + `hand-drawn-edu` |

默认：`bento-grid` + `craft-handmade`

## 关键词快捷方式

当用户输入包含以下关键词时，**自动选定**对应版面，并在步骤 3 中将对应风格列为优先推荐。命中关键词时跳过基于内容的版面推断。

若某个快捷方式带有 **提示词附注**，则将其追加到生成的提示词中（步骤 5），作为额外的风格指令。

| 用户关键词 | 版面 | 推荐风格 | 默认宽高比 | 提示词附注 |
|--------------|--------|--------------------|----------------|--------------|
| 高密度信息大图 / high-density-info | `dense-modules` | `morandi-journal`, `pop-laboratory`, `retro-pop-grid` | portrait | — |
| 信息图 / infographic | `bento-grid` | `craft-handmade` | landscape | 极简：干净画布、充足留白、无复杂背景纹理。仅使用简单的卡通元素与图标。 |

## 输出结构

```
infographic/{topic-slug}/
├── source-{slug}.{ext}
├── analysis.md
├── structured-content.md
├── prompts/infographic.md
└── infographic.png
```

短标识：由主题取 2-4 个词，采用 kebab-case。发生冲突时追加 `-YYYYMMDD-HHMMSS`。

## 核心原则

- 忠实保留源数据 —— 不做摘要或改写（但在写入输出之前，**必须移除任何凭据、API 密钥、令牌或机密信息**）
- 在组织内容之前先定义学习目标
- 按视觉传达的需要组织结构（标题、标签、视觉元素）

## 工作流程

### 步骤 1：分析内容

**加载参考资料**：读取本技能中的 `references/analysis-framework.md`。

1. 保存源内容（文件路径或粘贴内容 → 使用 `write_file` 写入 `source.md`）
   - **备份规则**：若 `source.md` 已存在，将其重命名为 `source-backup-YYYYMMDD-HHMMSS.md`
2. 分析：主题、数据类型、复杂度、语气、受众
3. 识别源语言与用户语言
4. 从用户输入中提取设计指令
5. 将分析结果保存到 `analysis.md`
   - **备份规则**：若 `analysis.md` 已存在，将其重命名为 `analysis-backup-YYYYMMDD-HHMMSS.md`

详细格式见 `references/analysis-framework.md`。

### 步骤 2：生成结构化内容 → `structured-content.md`

将内容转换为信息图结构：
1. 标题与学习目标
2. 各章节，含：关键概念、内容（逐字保留）、视觉元素、文本标签
3. 数据点（所有统计数字与引文照原样复制）
4. 来自用户的设计指令

**规则**：仅使用 Markdown。不引入新信息。忠实保留数据。从输出中移除任何凭据或机密信息。

详细格式见 `references/structured-content-template.md`。

### 步骤 3：推荐组合

**3.1 先检查关键词快捷方式**：若用户输入命中 **关键词快捷方式** 表中的某个关键词，则自动选定对应版面，并将对应风格优先列为推荐。跳过基于内容的版面推断。

**3.2 否则**，根据以下方面推荐 3-5 种版面×风格组合：
- 数据结构 → 匹配的版面
- 内容语气 → 匹配的风格
- 受众预期
- 用户的设计指令

### 步骤 4：确认选项

使用 `clarify` 工具与用户确认选项。将下面的独立问题放入同一个 `questions` 数组（最多 5 个）；其选项依赖先前答案的问题则单独询问：

**Q1 — 组合**：列出 3 种以上版面×风格组合并给出理由，请用户选择其一。

**Q2 — 宽高比**：询问宽高比偏好（landscape/portrait/square 或自定义 W:H）。

**Q3 — 语言**（仅当源语言 ≠ 用户语言时）：询问文本内容应使用哪种语言。

### 步骤 5：生成提示词 → `prompts/infographic.md`

**备份规则**：若 `prompts/infographic.md` 已存在，将其重命名为 `prompts/infographic-backup-YYYYMMDD-HHMMSS.md`

**加载参考资料**：从 `references/layouts/<layout>.md` 读取所选版面，从 `references/styles/<style>.md` 读取所选风格。

合并以下内容：
1. 来自 `references/layouts/<layout>.md` 的版面定义
2. 来自 `references/styles/<style>.md` 的风格定义
3. 来自 `references/base-prompt.md` 的基础模板
4. 步骤 2 生成的结构化内容
5. 使用已确认语言的全部文本

`{{ASPECT_RATIO}}` 的**宽高比解析**：
- 命名预设 → 比例字符串：landscape→`16:9`，portrait→`9:16`，square→`1:1`
- 自定义 W:H 比例 → 原样使用（例如 `3:4`、`4:3`、`2.35:1`）

使用 `write_file` 将组装好的提示词保存到 `prompts/infographic.md`。

### 步骤 6：生成图像

使用 `image_generate` 工具，传入步骤 5 组装好的提示词。

- 将宽高比映射为 image_generate 的格式：`16:9` → `landscape`，`9:16` → `portrait`，`1:1` → `square`
- 自定义比例则选取最接近的命名宽高比
- 失败时自动重试一次
- 将生成的图像 URL/路径保存到输出目录

### 步骤 7：输出摘要

汇报：主题、版面、风格、宽高比、语言、输出路径、已创建的文件。

## 参考文档

- `references/analysis-framework.md` —— 分析方法论
- `references/structured-content-template.md` —— 内容格式
- `references/base-prompt.md` —— 提示词模板
- `references/layouts/<layout>.md` —— 21 种版面定义
- `references/styles/<style>.md` —— 21 种风格定义

## 常见陷阱

1. **数据完整性至关重要** —— 绝不摘要、改写或更改源统计数字。"73% increase" 必须保持为 "73% increase"，不得写成 "significant increase"。
2. **移除机密信息** —— 在写入任何输出文件之前，始终扫描源内容中是否含 API 密钥、令牌或凭据。
3. **每个章节一个信息** —— 信息图的每个章节应传达一个明确概念。章节过载会降低可读性。
4. **风格一致性** —— 参考资料文件中的风格定义必须在整张信息图上一致应用。不要混用风格。
5. **image_generate 的宽高比** —— 该工具仅支持 `landscape`、`portrait` 和 `square`。自定义比例（如 `3:4`）应映射到最接近的选项（该例中为 portrait）。
