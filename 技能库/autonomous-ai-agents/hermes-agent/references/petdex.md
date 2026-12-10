# Petdex——动画宠物吉祥物（Animated Pet Mascots）

从公开的 [petdex](https://github.com/crafter-station/petdex) 图库浏览、安装并选择
动画“宠物”吉祥物。已安装的宠物会在 Hermes CLI、TUI 和桌面应用中响应智能体活动
（空闲、运行工具、审阅、错误、完成）。本技能驱动 `hermes pets` CLI 和
`display.pet` 配置——它不生成精灵图。

## 使用场景（When to Use）

- 用户想要桌面 / 终端吉祥物，或询问“pets” / petdex。
- 用户想更改、预览或禁用当前宠物。
- 诊断宠物为何不显示（终端图形支持、配置）。

## 前提条件（Prerequisites）

- 能访问 `petdex.dev` 以获取图库 / 清单（只读，无需认证）。
- 用于精灵解码的 Pillow（Hermes 的核心依赖）——已安装。
- 要获得完整的终端渲染效果：需要支持图形的终端（kitty、Ghostty、WezTerm、
  iTerm2 或 sixel）。否则会自动使用真彩色 Unicode 半块回退方案。

## 运行方法（How to Run）

使用 `terminal` 工具运行 `hermes pets <subcommand>`。

## 快速参考（Quick Reference）

| Goal | Command |
| --- | --- |
| 浏览图库 | `hermes pets list`（添加子串过滤：`hermes pets list cat`） |
| 列出已安装的宠物 | `hermes pets list --installed` |
| 安装宠物 | `hermes pets install <slug>`（加 `--select` 使其成为当前宠物） |
| 设置当前宠物 | `hermes pets select <slug>`（省略 slug 会打开选择器） |
| 在所有界面调整宠物大小 | `hermes pets scale <factor>`（例如 `0.5`，限制在 0.1–3.0） |
| 在终端中预览 / 播放动画 | `hermes pets show [slug] [--cycle] [--state run]` |
| 禁用宠物 | `hermes pets off` |
| 移除宠物 | `hermes pets remove <slug>` |
| 诊断设置 | `hermes pets doctor` |

## 操作步骤（Procedure）

1. 查找宠物：`hermes pets list <query>`，记下其 `slug`。
2. 安装并激活：`hermes pets install <slug> --select`。
3. 预览：`hermes pets show`（按 Ctrl+C 停止）。
4. 确认设置：`hermes pets doctor`——显示解析后的宠物、配置的渲染模式、检测到的
   终端图形协议以及实际生效模式。

宠物安装到 `<HERMES_HOME>/pets/<slug>/`（感知配置档）。选择宠物会把
`display.pet.slug` + `display.pet.enabled` 写入 `config.yaml`。

## 配置（Configuration）

在 `config.yaml` 的 `display.pet` 下：

- `enabled`（bool）——总开关。
- `slug`（str）——当前宠物；空 = 第一个已安装的宠物。
- `render_mode`——`auto`（检测）| `kitty` | `iterm` | `sixel` | `unicode` | `off`。
- `scale`（float）——原生 192×208 帧的屏幕显示尺寸（默认 0.33，限制在
  0.1–3.0）。一个旋钮即可调整所有界面的大小；可通过
  `hermes pets scale <factor>`、`/pet scale` 斜杠命令或桌面外观滑块设置。
- `unicode_cols`（int）——Unicode 回退方案的列宽。

## 陷阱（Pitfalls）

- 只有安装**并**选择宠物后（`enabled: true`），宠物才会显示。
- 在管道 / 重定向中（无 TTY）终端渲染会按设计禁用。
- petdex npm CLI 安装到 `~/.codex/pets`；Hermes 使用自己按配置档隔离的
  `<HERMES_HOME>/pets/`——请通过 `hermes pets` 安装。

## 验证（Verification）

- 当宠物已安装、已选择、已启用，且 Pillow 可导入时，`hermes pets doctor` 会
  报告 `✓ ready`。
