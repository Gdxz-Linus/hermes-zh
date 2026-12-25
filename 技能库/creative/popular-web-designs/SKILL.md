---
name: popular-web-designs
description: 当需要以 HTML/CSS 形式使用 54 套真实设计系统（Stripe、Linear、Vercel）时使用。
version: 1.0.0
author: Hermes Agent + Teknium (design systems sourced from VoltAgent/awesome-design-md)
license: MIT
tags: [design, css, html, ui, web-development, design-systems, templates]
platforms: [linux, macos, windows]
triggers:
  - build a page that looks like
  - make it look like stripe
  - design like linear
  - vercel style
  - create a UI
  - web design
  - landing page
  - dashboard design
  - website styled like
---

# 流行网页设计

54 套真实设计系统，可直接用于生成 HTML/CSS。每个模板都完整呈现
一个站点的视觉语言：调色板、排版层级、组件样式、间距系统、
阴影、响应式行为，以及带精确 CSS 值的实用智能体提示词。

## 相关设计技能

- **`claude-design`** — 用于设计*流程与审美*（界定需求简报、产出多个变体、
  验证本地 HTML 产物、避免 AI 设计套话）。
  当用户需要一个经过周密设计、风格参照某已知品牌的页面时，将其与本技能配合使用：
  `claude-design` 驱动工作流，本技能提供
  视觉词汇。
- **`design-md`**（可选：`hermes skills install official/creative/design-md`）—
  当交付物是正式的 DESIGN.md 令牌规范文件、而非渲染产物时使用。

## 使用方法

1. 从下方目录中选择一个设计
2. 加载它：`skill_view(name="popular-web-designs", file_path="templates/<site>.md")`
3. 在生成 HTML 时使用设计令牌与组件规范
4. 与 `generative-widgets` 技能配合，通过 cloudflared 隧道提供结果访问

每个模板顶部都包含一个 **Hermes 实现说明** 块，其中提供：
- CDN 字体替代方案与 Google Fonts `<link>` 标签（可直接粘贴）
- 主字体与等宽字体的 CSS font-family 字体栈
- 关于使用 `write_file` 创建 HTML、使用 `browser_exec`（`capture_screenshot()`）进行验证的提醒

## HTML 生成模式

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Page Title</title>
  <!-- Paste the Google Fonts <link> from the template's Hermes notes -->
  <link href="https://fonts.googleapis.com/css2?family=..." rel="stylesheet">
  <style>
    /* Apply the template's color palette as CSS custom properties */
    :root {
      --color-bg: #ffffff;
      --color-text: #171717;
      --color-accent: #533afd;
      /* ... more from template Section 2 */
    }
    /* Apply typography from template Section 3 */
    body {
      font-family: 'Inter', system-ui, sans-serif;
      color: var(--color-text);
      background: var(--color-bg);
    }
    /* Apply component styles from template Section 4 */
    /* Apply layout from template Section 5 */
    /* Apply shadows from template Section 6 */
  </style>
</head>
<body>
  <!-- Build using component specs from the template -->
</body>
</html>
```

用 `write_file` 写入文件，用 `generative-widgets` 工作流（cloudflared 隧道）提供服务，
并用 `browser_exec` 验证结果：打开页面、调用 `capture_screenshot()`，检查图像以确认视觉准确性。

## 字体替代对照

多数站点使用无法通过 CDN 获取的专有字体。每个模板都映射到一个
能保持该设计特征的 Google Fonts 替代字体。常见映射如下：

| 专有字体 | CDN 替代字体 | 特征 |
|---|---|---|
| Geist / Geist Sans | Geist（Google Fonts 提供） | 几何风格，字距压缩 |
| Geist Mono | Geist Mono（Google Fonts 提供） | 干净的等宽字体，支持连字 |
| sohne-var (Stripe) | Source Sans 3 | 轻字重的优雅感 |
| Berkeley Mono | JetBrains Mono | 技术型等宽字体 |
| Airbnb Cereal VF | DM Sans | 圆润、友好的几何风格 |
| Circular (Spotify) | DM Sans | 几何风格，温暖 |
| figmaSans | Inter | 干净的人文主义风格 |
| Pin Sans (Pinterest) | DM Sans | 友好，圆润 |
| NVIDIA-EMEA | Inter（或系统 Arial） | 工业感，干净 |
| CoinbaseDisplay/Sans | DM Sans | 几何风格，可信赖 |
| UberMove | DM Sans | 粗体，紧凑 |
| HashiCorp Sans | Inter | 企业感，中性 |
| waldenburgNormal (Sanity) | Space Grotesk | 几何风格，略窄 |
| IBM Plex Sans/Mono | IBM Plex Sans/Mono | Google Fonts 提供 |
| Rubik (Sentry) | Rubik | Google Fonts 提供 |

当模板的 CDN 字体与原字体一致（Inter、IBM Plex、Rubik、Geist）时，不会
产生替代损失。当使用了替代字体（以 DM Sans 替代 Circular、以 Source Sans 3
替代 sohne-var）时，应严格遵循模板给出的字重、字号与字距数值 ——
这些比具体的字体面貌承载更多的视觉识别特征。

## 设计目录

### AI 与机器学习

| 模板 | 站点 | 风格 |
|---|---|---|
| `claude.md` | Anthropic Claude | 温暖的赤陶色强调，干净的编辑式布局 |
| `cohere.md` | Cohere | 鲜明的渐变，数据丰富的仪表盘美学 |
| `elevenlabs.md` | ElevenLabs | 深色电影感界面，音频波形美学 |
| `minimax.md` | Minimax | 大胆的深色界面，配霓虹强调色 |
| `mistral.ai.md` | Mistral AI | 法式工程极简主义，紫色调 |
| `ollama.md` | Ollama | 终端优先，单色的简洁 |
| `opencode.ai.md` | OpenCode AI | 以开发者为中心的深色主题，全等宽 |
| `replicate.md` | Replicate | 干净的白色画布，代码优先 |
| `runwayml.md` | RunwayML | 电影感深色界面，媒体丰富的布局 |
| `together.ai.md` | Together AI | 技术感，蓝图风格设计 |
| `voltagent.md` | VoltAgent | 虚空黑画布，祖母绿强调色，终端原生 |
| `x.ai.md` | xAI | 冷峻单色，未来极简主义，全等宽 |

### 开发者工具与平台

| 模板 | 站点 | 风格 |
|---|---|---|
| `cursor.md` | Cursor | 光滑的深色界面，渐变强调色 |
| `expo.md` | Expo | 深色主题，紧凑字距，以代码为中心 |
| `linear.app.md` | Linear | 极简深色模式，精确，紫色强调色 |
| `lovable.md` | Lovable | 俏皮的渐变，友好的开发者美学 |
| `mintlify.md` | Mintlify | 干净，绿色强调，为阅读优化 |
| `posthog.md` | PostHog | 俏皮的品牌形象，对开发者友好的深色界面 |
| `raycast.md` | Raycast | 光滑的深色外壳，鲜明的渐变强调色 |
| `resend.md` | Resend | 极简深色主题，等宽强调 |
| `sentry.md` | Sentry | 深色仪表盘，数据密集，粉紫色强调 |
| `supabase.md` | Supabase | 深色祖母绿主题，代码优先的开发者工具 |
| `superhuman.md` | Superhuman | 高端深色界面，键盘优先，紫色光晕 |
| `vercel.md` | Vercel | 黑白精确，Geist 字体系统 |
| `warp.md` | Warp | 类 IDE 的深色界面，基于块的命令 UI |
| `zapier.md` | Zapier | 温暖的橙色，友好的插画驱动 |

### 基础设施与云

| 模板 | 站点 | 风格 |
|---|---|---|
| `clickhouse.md` | ClickHouse | 黄色强调，技术文档风格 |
| `composio.md` | Composio | 现代深色配彩色集成图标 |
| `hashicorp.md` | HashiCorp | 企业级的干净，黑白 |
| `mongodb.md` | MongoDB | 绿叶品牌，聚焦开发者文档 |
| `sanity.md` | Sanity | 红色强调，内容优先的编辑式布局 |
| `stripe.md` | Stripe | 标志性紫色渐变，字重 300 的优雅 |

### 设计与生产力

| 模板 | 站点 | 风格 |
|---|---|---|
| `airtable.md` | Airtable | 多彩，友好，结构化数据美学 |
| `cal.md` | Cal.com | 干净的中性界面，面向开发者的简洁 |
| `clay.md` | Clay | 有机形状，柔和渐变，艺术指导式布局 |
| `figma.md` | Figma | 鲜明的多色，俏皮而专业 |
| `framer.md` | Framer | 大胆的黑与蓝，动效优先，设计先行 |
| `intercom.md` | Intercom | 友好的蓝色调，对话式 UI 模式 |
| `miro.md` | Miro | 明亮的黄色强调，无限画布美学 |
| `notion.md` | Notion | 温暖的极简主义，衬线标题，柔和表面 |
| `pinterest.md` | Pinterest | 红色强调，瀑布流网格，图片优先布局 |
| `webflow.md` | Webflow | 蓝色强调，精致的营销站点美学 |

### 金融科技与加密货币

| 模板 | 站点 | 风格 |
|---|---|---|
| `coinbase.md` | Coinbase | 干净的蓝色标识，聚焦信任，机构感 |
| `kraken.md` | Kraken | 紫色强调的深色界面，数据密集的仪表盘 |
| `revolut.md` | Revolut | 光滑的深色界面，渐变卡片，金融科技精确 |
| `wise.md` | Wise | 明亮的绿色强调，友好清晰 |

### 企业与消费级产品

| 模板 | 站点 | 风格 |
|---|---|---|
| `airbnb.md` | Airbnb | 温暖的珊瑚色强调，摄影驱动，圆润 UI |
| `apple.md` | Apple | 高端留白，SF Pro，电影感影像 |
| `bmw.md` | BMW | 深色高端表面，精确的工程美学 |
| `ibm.md` | IBM | Carbon 设计系统，结构化的蓝色调 |
| `nvidia.md` | NVIDIA | 绿黑能量感，技术力量美学 |
| `spacex.md` | SpaceX | 冷峻黑白，全出血影像，未来感 |
| `spotify.md` | Spotify | 深色上的鲜明绿色，粗体字，专辑封面驱动 |
| `uber.md` | Uber | 大胆黑白，紧凑字体，都市能量 |

## 选择设计

让设计与内容相匹配：

- **开发者工具 / 仪表盘：** Linear、Vercel、Supabase、Raycast、Sentry
- **文档 / 内容站点：** Mintlify、Notion、Sanity、MongoDB
- **营销 / 落地页：** Stripe、Framer、Apple、SpaceX
- **深色模式 UI：** Linear、Cursor、ElevenLabs、Warp、Superhuman
- **浅色 / 简洁 UI：** Vercel、Stripe、Notion、Cal.com、Replicate
- **俏皮 / 友好：** PostHog、Figma、Lovable、Zapier、Miro
- **高端 / 奢华：** Apple、BMW、Stripe、Superhuman、Revolut
- **数据密集 / 仪表盘：** Sentry、Kraken、Cohere、ClickHouse
- **等宽 / 终端美学：** Ollama、OpenCode、x.ai、VoltAgent
