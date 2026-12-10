# 主题 / 皮肤（Themes / Skins）——编写 Hermes 配色主题

编写一个 Hermes **皮肤（skin）**——一个 YAML 文件即可同时为 CLI、TUI 和
桌面 GUI 设置主题。皮肤引擎（`hermes_cli/skin_engine.py`）解析当前皮肤，网关
会把它推送到每个界面，因此放入 `~/.hermes/skins/` 的文件相当于主题版的插件：
无需代码，覆盖所有界面。本技能涵盖编写优质皮肤并激活它；它不构建 GUI 主题
编辑器，也不提供内置预设。

## 使用场景（When to Use）

- 用户要求为 Hermes 本身定制外观（“给我做一个 synthwave 主题”“暗黑森林氛围”
  “匹配我的品牌色”）。
- 用户希望 CLI/TUI/桌面共享一个协调的调色板。
- 用户希望实时迭代（“那个珊瑚色太吵了，改成青色”）——编辑当前皮肤的 YAML，
  工具完成后每个界面都会重新绘制。

## 前提条件（Prerequisites）

- 对 Hermes 主目录的写权限——默认 `~/.hermes`，或 `$HERMES_HOME` / 当前配置档
  目录。皮肤位于 `<hermes-home>/skins/`。
- 原生工具：`write_file`（创建 YAML）、`read_file` / `search_files`（检查现有
  皮肤）、`terminal`（通过 `hermes config set` 激活）。

## 运行方法（How to Run）

1. 选择一个全小写、可安全使用连字符的 `name`（例如 `synthwave`）。
2. 复制 `templates/skin.yaml` 并填写调色板（保留每个键——缺失的键会继承
   `default` 皮肤）。
3. 用 `write_file` 写入 `<hermes-home>/skins/<name>.yaml`。
4. 激活它（见“操作步骤”）。确认更改已生效。

## 快速参考——元素 → 键（Quick Reference）

使用十六进制颜色（`#rrggbb`）。主题化是**语义化**的：一个键会为其扮演该角色的
所有元素着色，因此要把元素匹配到对应的键。若要为特定元素重新着色，请设置其
所在行的键（元素专属键未设置时会回退到共享键）。

| Visible element | Key to set | Falls back to |
|---|---|---|
| 应用背景（整个 TUI + GUI） | `background` | 终端默认值 |
| **工具调用标记**（`●`、工具加载动画） | `ui_tool` | `ui_accent` |
| **思考 / 推理文本** | `ui_thinking` | `banner_dim` |
| 强调色——标题、链接、折叠箭头、`Σ` | `ui_accent` / `banner_accent` | — |
| 标题 / 主要文本 | `banner_title` / `ui_primary` | — |
| 正文 / 标签文本、用户消息 | `ui_text` / `banner_text`、`ui_label` | — |
| 弱化 / 次要文本、树形连接线 | `banner_dim` | — |
| 边框、分隔线、边槽 | `ui_border` / `banner_border` | — |
| 提示符颜色 | `prompt` | `banner_text` |
| 成功 / 警告 / 错误 | `ui_ok` / `ui_warn` / `ui_error` | — |
| 状态栏文本 + 用量 | `status_bar_text`、`status_bar_good/warn/bad/critical` | — |
| 差异新增 / 删除（行 + 词） | `diff_added` / `diff_removed` / `diff_added_word` / `diff_removed_word` | 内置 |
| 代码语法（字符串 / 数字 / 关键字 / 注释） | `syntax_string` / `syntax_number` / `syntax_keyword` / `syntax_comment` | accent/text/border/muted |
| 补全菜单 | `completion_menu_bg` / `completion_menu_current_bg` / `…_meta_bg` | — |

注意这种共享关系：`ui_accent` 会为工具标记**以及**标题 / 链接 / 折叠箭头上色，
因此若只想重新着色工具调用（经典的“改掉金色 `●`”），请设置 `ui_tool`。
`branding`（`agent_name`、`prompt_symbol`、`welcome`、`goodbye`、
`help_header`）、`spinner` 和 `tool_prefix` 是可选的装饰；完整模式见
`hermes_cli/skin_engine.py`。

## 操作步骤（Procedure）

1. **设计调色板。** 先选择 `background`，然后选择一个相对它满足 WCAG AA
   （约 4.5:1）的 `ui_accent`，让标签保持清晰可读——GUI 会强制检查对比度，
   但低对比度的强调色看起来仍然发灰。让 `ui_ok`/`ui_warn`/`ui_error` 保持
   可辨识的绿 / 琥珀 / 红色。
2. **写入文件**到 `<hermes-home>/skins/<name>.yaml`。模板中的每个顶层
   `colors` 键都应存在。
3. **自己应用它——绝不要手工编辑 `config.yaml`。** 通过 `terminal` 运行安全
   的写入器：
   ```
   hermes config set display.skin <name>
   ```
   网关的皮肤监视器会注意到更改，并在**约一秒内实时重绘每个界面**——CLI、
   TUI 和桌面——皮肤也会出现在外观 / `Cmd-K` / `/skin` 中。你来应用它；
   **不要**让用户去运行 `/skin`（他们仍可以这样做，但这是你的职责）。写入器
   会生成有效 YAML——手工编辑可能损坏文件并破坏运行中的网关（包括 `/`）。
4. **确认新外观已生效**，并告诉用户如何还原：运行
   `hermes config set display.skin default`（或者他们可以 `/skin default`）。

## 微调当前外观（只改一处）（Tweak the active look）

当用户想调整**当前**外观（“把工具 `●` 改成青色”“背景更暖一些”）时，使用唯一
一条确定性命令——它原地编辑**当前**皮肤的一个键，其他一切（包括背景）都保持
不变：

```
hermes skin set <key> <hex>      # e.g. hermes skin set ui_tool "#00FFFF"
```

它会编辑当前皮肤的文件（内置皮肤会被分叉成一个可编辑副本，并保留其完整
调色板），监视器会实时重绘，其他任何东西都不会移动。不要为了微调而基于
`default` 手写新皮肤——那会丢弃当前调色板并重置背景。
`hermes skin set background "#08201f"` 只更改背景；`hermes skin use <name>` /
`hermes skin list` 用于切换和枚举。

## 陷阱（Pitfalls）

- 当配置档处于活动状态时，**不要硬编码 `~/.hermes`**——先从 `$HERMES_HOME`
  解析真实主目录，再回退到 `~/.hermes`。
- **保持 `#rrggbb` 十六进制格式。** 简写 `#rgb`、`rgb()` 和颜色名并不保证在
  每个界面上都能解析。
- **设置 `background`。** 否则 GUI 只能根据文本亮度猜测基础表面——虽然可用，
  但你会失去对应用背景的控制。
- **名称冲突**：与桌面内置皮肤同名的皮肤（`mono`、`slate`、`cyberpunk`、
  `nous`、`midnight`、`ember`）不会在 GUI 中覆盖该内置皮肤。请选择一个全新
  的名称。
- **绝不要手工编辑 `config.yaml` 来激活。** 使用
  `hermes config set display.skin <name>`——手动编辑中一个多余的缩进就会损坏
  文件，并可能破坏运行中的网关（包括 `/`）。一条命令，始终有效。
- **由你应用，而不是用户。** `hermes config set display.skin <name>` 就足够
  了——网关的监视器会在约一秒内重绘每个界面。不要推给用户说“自己输入
  /skin”；那是旧行为。
- **要更改一种颜色，请编辑当前皮肤——绝不要分叉 `default`。** 为微调而分叉
  `default` 会丢弃当前调色板：没有 `background` 的皮肤会把终端重置为其自身
  默认值（通常是黑色）。原地修补当前皮肤的文件，使 `background` 和其他一切
  得以保留。

## 验证（Verification）

- 用 `read_file` 读取写入的 `<hermes-home>/skins/<name>.yaml`，确认 YAML
  有效且 `name` 与 `colors` 符合预期。
- 运行 `hermes config get display.skin`，确认报告的是 `<name>`。
- 本轮结束时重绘会生效——请用户确认新外观。
