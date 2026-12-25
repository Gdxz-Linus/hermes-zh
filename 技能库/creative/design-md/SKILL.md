---
name: design-md
description: "用于编写、校验与导出 Google DESIGN.md 令牌规范文件时。"
version: 1.1.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [design, design-system, tokens, ui, accessibility, wcag, tailwind, dtcg, google]
    related_skills: [popular-web-designs, claude-design, excalidraw, architecture-diagram]
---

# DESIGN.md 技能

DESIGN.md 是 Google 的开放规范（Apache-2.0，`google-labs-code/design.md`），用于向编码智能体描述一套视觉识别体系。单个文件融合了两部分：

- **YAML front matter**——机器可读的设计令牌（规范性取值）
- **Markdown 正文**——面向人阅读的理由说明，按规范章节组织

令牌给出精确取值。文字说明则告诉智能体这些取值*为何*存在，以及如何应用它们。命令行工具（`npx @google/design.md`）检查结构与 WCAG 对比度，对比不同版本以发现回退，并可导出为 Tailwind 或 W3C DTCG JSON。

## 何时使用本技能

- 用户索取 DESIGN.md 文件、设计令牌或设计系统规范
- 用户希望多个项目或工具之间保持一致的界面与品牌
- 用户粘贴一份已有的 DESIGN.md，要求执行 lint、diff、导出或扩写
- 用户要求把一份风格指南转换为智能体可读取的格式
- 用户希望对其配色执行对比度与 WCAG 无障碍校验

若只涉及视觉灵感或布局示例，改用 `popular-web-designs`。若涉及从零设计一次性 HTML 产物（原型、演示文稿、落地页、组件实验台）时的*流程与品味*，改用 `claude-design`。本技能处理的是*形式化规范文件*本身。

## 文件结构

```md
---
version: alpha
name: Heritage
description: Architectural minimalism meets journalistic gravitas.
colors:
  primary: "#1A1C1E"
  secondary: "#6C7278"
  tertiary: "#B8422E"
  neutral: "#F7F5F2"
typography:
  h1:
    fontFamily: Public Sans
    fontSize: 3rem
    fontWeight: 700
    lineHeight: 1.1
    letterSpacing: "-0.02em"
  body-md:
    fontFamily: Public Sans
    fontSize: 1rem
rounded:
  sm: 4px
  md: 8px
  lg: 16px
spacing:
  sm: 8px
  md: 16px
  lg: 24px
components:
  button-primary:
    backgroundColor: "{colors.tertiary}"
    textColor: "#FFFFFF"
    rounded: "{rounded.sm}"
    padding: 12px
  button-primary-hover:
    backgroundColor: "{colors.primary}"
---

## Overview

Architectural Minimalism meets Journalistic Gravitas...

## Colors

- **Primary (#1A1C1E):** Deep ink for headlines and core text.
- **Tertiary (#B8422E):** "Boston Clay" — the sole driver for interaction.

## Typography

Public Sans for everything except small all-caps labels...

## Components

`button-primary` is the only high-emphasis action on a page...
```

## 令牌类型

| 类型 | 格式 | 示例 |
|------|--------|---------|
| 颜色 | 任意 CSS 颜色（十六进制、`rgb()`、`oklch()`、颜色名） | `"#1A1C1E"`、`"oklch(62% 0.18 250)"` |
| 尺寸 | 数值 + 单位（`px`、`em`、`rem`） | `48px`、`-0.02em` |
| 令牌引用 | `{path.to.token}` | `{colors.primary}` |
| 字体排印 | 包含 `fontFamily`、`fontSize`、`fontWeight`、`lineHeight`、`letterSpacing`、`fontFeature`、`fontVariation` 的对象 | 见上 |

组件属性白名单：`backgroundColor`、`textColor`、`typography`、`rounded`、`padding`、`size`、`height`、`width`。各变体（hover、active、pressed）为**独立的组件条目**，使用相关的键名（`button-primary-hover`），而非嵌套结构。

## 规范章节顺序

章节均为可选，但凡出现的章节应按此顺序排列。linter 会标出顺序错误的章节（`section-order`，警告）与重复标题——按规范实现的消费方会拒绝重复标题，因此返回文件前须同时修正这两类问题。

1. Overview（别名：Brand & Style）
2. Colors
3. Typography
4. Layout（别名：Layout & Spacing）
5. Elevation & Depth（别名：Elevation）
6. Shapes
7. Components
8. Do's and Don'ts

未知章节会被保留，而非报错。未知的令牌名只要取值类型合法即可接受。未知的组件属性会产生警告。

## 工作流：编写新的 DESIGN.md

1. **询问用户**（或推断）品牌调性、强调色与字体排印方向。若用户提供了站点、图片或氛围描述，将其转换为上述令牌形态。
2. **使用 `write_file` 在其项目根目录写入 `DESIGN.md`**。务必包含 `name:` 与 `colors:`；其他章节可选但建议提供。
3. **在 `components:` 章节使用令牌引用**（`{colors.primary}`），而非重复书写十六进制取值。这样可保持配色的单一来源。
4. **执行 lint**（见下文）。返回之前修正任何失效引用或 WCAG 不通过项。
5. **若用户已有现成项目**，同时在该文件旁写出 Tailwind 或 DTCG 导出文件（`tailwind.theme.json`、`tokens.json`）。

## 工作流：lint / diff / export

命令行工具为 `@google/design.md`（Node）。使用 `npx` 即可，无需全局安装。

```bash
# Validate structure + token references + WCAG contrast
npx -y @google/design.md lint DESIGN.md

# Compare two versions, fail on regression (exit 1 = regression)
npx -y @google/design.md diff DESIGN.md DESIGN-v2.md

# Export to Tailwind v3 theme JSON (`tailwind` is a back-compat alias)
npx -y @google/design.md export --format json-tailwind DESIGN.md > tailwind.theme.json

# Export to a Tailwind v4 CSS @theme block (--color-*, --text-*, --radius-*, ...)
npx -y @google/design.md export --format css-tailwind DESIGN.md > theme.css

# Export to W3C DTCG (Design Tokens Format Module) JSON
npx -y @google/design.md export --format dtcg DESIGN.md > tokens.json

# Print the spec itself — useful when injecting into an agent prompt
npx -y @google/design.md spec --rules-only --format json
```

所有命令均接受用 `-` 表示标准输入。`lint` 在出现错误时返回退出码 1（仅有警告时退出码为 0）。`export` 只要导出成功即返回退出码 0，与源文件中的 lint 结果无关——若需以 lint 结果作为门禁，请另行运行 `lint`。输出默认为 JSON；如需结构化报告检查结果，请解析该输出。

在 Windows 上，`design.md` 这个可执行文件名可能与 `.md` 文件关联发生冲突（表现为静默无操作，或文件在编辑器中打开）。请使用不含点号的别名：`npx -y -p @google/design.md designmd lint DESIGN.md`。

### Lint 规则参考（截至 CLI 0.3.0 的 9 条规则）

- `broken-ref`（error）——`{colors.missing}` 指向不存在的令牌
- `contrast-ratio`（warning）——组件 `textColor` 与 `backgroundColor` 的对比度低于 WCAG AA（4.5:1）
- `missing-primary`（warning）——已定义颜色但缺少 `primary` 令牌
- `missing-typography`（warning）——已定义颜色但没有字体排印令牌
- `orphaned-tokens`（warning）——颜色令牌从未被任何组件引用
- `section-order`（warning）——章节顺序偏离规范顺序
- `unknown-key`（warning）——顶层 YAML 键疑似某个模式键的拼写错误（`colours:` → `colors:`）；自定义扩展键不产生提示
- `token-summary`、`missing-sections`（info）——计数与缺失的可选章节

当用户关注无障碍时，须在总结中明确点出——WCAG 检查结果正是使用该命令行工具最关键的依据。

## 常见陷阱

- **不要嵌套组件变体。** `button-primary.hover` 是错的；把 `button-primary-hover` 作为同级键才是对的。
- **十六进制颜色必须是带引号的字符串。** 否则 YAML 会在 `#` 处出错，或把 `#1A1C1E` 这类值异常截断。
- **负值尺寸同样需要引号。** `letterSpacing: -0.02em` 会被解析为 YAML 流，应写作 `letterSpacing: "-0.02em"`。
- **章节顺序很重要，尽管 linter 只给警告。** 若用户给出的文字顺序是随机的，保存前须重排以符合规范列表——按规范实现的消费方期望如此。
- **字体排印子属性的拼写错误会被静默丢弃。** 截至 CLI 0.3.0，像 `fontwight:` 这类拼写错误不会产生任何提示，且该值会从导出结果中消失——请对照模式（`fontFamily`、`fontSize`、`fontWeight`、`lineHeight`、`letterSpacing`、`fontFeature`、`fontVariation`）逐一双重核对子属性名。
- **`version: alpha` 是当前的规范版本**（截至 2026 年 7 月，CLI 0.3.0）。该规范标记为 alpha——须留意破坏性变更。
- **令牌引用按点分路径解析。** `{colors.primary}` 有效；`{primary}` 无效。

## 规范权威来源

- 仓库：https://github.com/google-labs-code/design.md（Apache-2.0）
- 命令行工具：npm 上的 `@google/design.md`
- 生成的 DESIGN.md 文件的许可：随用户项目所用许可；规范本身为 Apache-2.0。
