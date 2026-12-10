# TUI 部件（TUI Widgets）——Ink TUI 停靠区中的实时面板

为 Hermes TUI（`hermes --tui`）编写部件应用：停靠在状态栏上方、可一眼浏览的环境
面板，或独占键盘的模态覆盖层。部件是 TUI 在启动时加载的纯 ESM 文件——无需构建
步骤，也不修改仓库。本技能不涵盖桌面应用或 Web 仪表盘的部件。

## 使用场景（When to Use）

- 用户要求在 TUI 中提供实时面板（行情滚动条、时钟、倒计时、状态卡片、由 API
  提供数据的读数）。
- 用户想要绑定到某个斜杠命令的自定义模态工具（选择器、计算器、查看器）。

## 前提条件（Prerequisites）

- 必须正在使用 TUI（`hermes --tui`）。部件不会在经典 CLI 或消息平台中渲染。
- 依赖网络的部件需要其 API 所需的任何凭据；获取失败必须落入错误阶段，绝不能
  导致崩溃。

## 运行方法（How to Run）

1. 用 `write_file` 创建 `~/.hermes/tui-widgets/<name>.mjs`（完整可用的部件见
   `templates/clock.mjs`）。
2. 如果 TUI 正在运行，它会在约一秒内热加载该文件（部件目录受到监视）；
   `/widgets-reload` 会强制重新扫描。
3. 部件的 id 会自动成为其斜杠命令（`/<id>`），其 `help` 会出现在 `/` 补全弹窗
   中。不存在其他注册方式。
4. 自动打开（无需命令）：在 `register(sdk)` 末尾调用
   `sdk.openWidget(app, app.init(''))`——文件加载后部件会自行停靠。仅在用户
   要求时这样做；注意每次 `/widgets-reload` 都会重新停靠。

## 快速参考（Quick Reference）

部件文件默认导出 `register(sdk)`：

```js
export default function register(sdk) {
  const { Box, Text, defineWidgetApp, h } = sdk

  defineWidgetApp({
    id: 'clock',                    // slash command name
    help: 'live clock in the dock', // `/` completion metadata
    mode: 'ambient',                // 'ambient' docks; 'modal' takes input
    init: arg => ({ label: arg.trim() || 'UTC' }),   // null = print usage
    reduce: (state, { ch, key }) => (key.escape || ch === 'q' ? null : state),
    render: ({ state, t }) => h(sdk.Dialog, { width: 24 }, h(Text, { color: t.color.label }, state.label))
  })
}
```

`sdk` 内容：`defineWidgetApp`、`openWidget`、`updateWidget`、`isCtrl`、
`React`、`h`（createElement——.mjs 中不能使用 JSX）、组件 `Box`、`Text`、
`Dialog`、`Overlay`、`WidgetGrid`、`GridAreas`，以及加载器 `Shimmer`、
`ShimmerRows`、`useShimmerPhase`——加载阶段请使用 `ShimmerRows`，而不是
光秃秃的“loading…”一行。

展开 / 折叠：`sdk.Accordion`——与会话面板的工具 / 技能分区使用的同一原语。
`h(Accordion, { t, title: 'details', count: 3, defaultOpen: false }, body)` 在
**点击**时切换（适用于不接收按键的环境部件）；模态应用可以改为传入 `open` +
`onToggle`，由 reducer 状态驱动。

稳定尺寸（卡片在跳动时**绝不能**改变大小）：

- 给 `Dialog` 一个显式 `width`；图表已经会精确返回你请求的 `width`（历史数据
  预热时，短序列会在左侧填充）。
- 动态数字要补齐：`String(v).padStart(6)`——`51 ms` → `112 ms` 不能改变行长度。
- 每个阶段保持行数恒定；替换内容，而不是结构。

图表（纯字符串构建器——用主题色调为结果着色）：

- `sdk.sparkline(series, width?)` → `▂▃▅▇█▆` 单行趋势
- `sdk.sparkRows(series, width, rows)` → 多行柱状图（顶行在前）——任务控制面板的
  外观；更高的单元获得更高分辨率
- `sdk.gauge(ratio, width)` → `█████░░░` 用于 0..1 值的填充条
- `sdk.hbars(values, width)` → 水平条形图，每个值一个条，使用八分之一块字符作
  末端，按最大值缩放

在组件状态中保留滚动序列（每次跳动推入一个值，上限约 120 个样本）；仪表盘面板
渲染 `sparkRows`，单行显示用 `sparkline`。

契约要点：

- `mode: 'ambient'`——不捕获输入，由命令切换；`render` 返回卡片（通常是
  `Dialog`），绝不能返回 `Overlay`。通过 `zone` 放置——每个区域都会**预留**
  真实空间（任何内容都不会绘制到转录内容之上）：
  - 停靠区（界面行）：`dock-top`（顶部状态栏下方）、`dock-bottom`（默认——
    底部状态栏上方）。
  - 边栏（转录内容旁边的侧列；文本会围绕它们重排）：`top-left`、`top-right`、
    `bottom-left`、`bottom-right`——角落名称决定边栏所在侧及其顶部 / 底部锚点。
    把应用的 `width` 设为卡片宽度（与你的 Dialog 宽度一致；默认 44）——边栏
    会精确预留那么多列。
  把用户的说法映射到最接近的区域：“右上” → `top-right`，“状态栏上方 / 旁边”
  → 停靠区。边栏适合窄卡片（约 30–46 列）；全宽或矮而宽的内容应放在停靠区。
- `mode: 'modal'`（默认）——独占所有按键；`reduce` 返回下一个状态、同一个
  引用（用于吞掉按键）或 `null`（用于关闭）；`render` 将内容包在 `Overlay`
  中以便放置。
- 异步数据：从 `init` 发起获取，结果用 `sdk.updateWidget(app, fn)` 落地——
  部件已关闭时它是空操作，因此迟到的回复绝不会将其复活。
- 动画：在组件内通过 `React.useState` + `React.useEffect` 持有计时器（见
  模板）；间隔保持在 ≥ 250ms。
- 颜色：**始终**使用主题色调（`t.color.primary/label/muted/ok/error/…`），
  绝不硬编码十六进制颜色——部件必须能在 `/skin` 以及浅色 / 深色模式下正常工作。

## 操作步骤（Procedure）

1. 选择 `id`、`mode` 和状态结构；保持状态可序列化。
2. 从模板写入文件；通过 `init` + `updateWidget` 接入数据。
3. 用 `/<id>` 启动（写入后热加载）；再次运行 `/<id>` 可关闭环境部件。
4. 迭代：编辑文件——保存后热重载（最后写入者胜出，新定义会遮蔽旧定义）。
   重新启动 `/<id>` 以重新挂载。

## 陷阱（Pitfalls）

- `.mjs` 中没有 JSX，也不能使用裸导入——一切都来自 `sdk` 参数；`h(...)` 用于
  构建元素。
- 发布模态部件时必须提供关闭路径（`Esc`/`q` 返回 `null`）。
- 环境部件必须保持小巧（≤ 约 6 行）——停靠区位于转录内容与状态栏之间。
- 抛出异常的 `register()` 会被记录并跳过；如果部件始终不出现，请检查
  `~/.hermes/logs/tui_gateway_crash.log`。

## 验证（Verification）

运行 `/widgets-reload`——转录行必须在 `loaded:` 下列出该文件。然后运行 `/<id>`：
环境部件会停靠在右侧、状态栏上方，同时输入框继续接受输入；再次运行 `/<id>` 会
将其移除。
