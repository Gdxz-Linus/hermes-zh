# 桌面应用插件（Desktop App Plugins）——UI 面板、命令与部件

为 Hermes 桌面应用编写插件：状态栏项、布局面板、命令面板命令、快捷键绑定、路由和主题。
插件是一个纯 JavaScript 的 ESM 文件，由应用在运行时加载——无需构建步骤，也不修改仓库。
插件还可以与自己的 Python 后端命名空间通信
（`ctx.rest`/`ctx.socket` → `/api/plugins/<id>`）；通用 Python 插件系统
（`~/.hermes/plugins/`）另见单独文档。

磁盘上有**两个**入口，契约相同且都支持热重载：

- `$HERMES_HOME/desktop-plugins/<id>/plugin.js`——独立的桌面插件。
  默认启用加载。
- `$HERMES_HOME/plugins/<id>/desktop/plugin.js`——统一智能体插件包的**桌面部分**：
  同一个文件夹中带有 Python 插件（`plugin.yaml`）及其 `dashboard/plugin_api.py`
  后端，桌面 UI 则随它们放在旁边，因此一个功能作为一个文件夹安装/卸载。
  Electron 外壳会把这一部分复制到 `desktop-plugins/<id>/`（带
  `.hermes-package.json` 标记）——这是渲染器唯一加载的根目录——因此该面板属于
  应用级，不会随所选配置档切换而消失。这一部分需要**主动启用（OPT-IN）**：
  它会出现在“能力 → 插件”清单中，但在用户切换开启之前保持关闭（与 Python
  部分的 `plugins.enabled` 门控一致）。安装后要告诉用户将其打开——在检查该
  开关之前，不要调试“插件没有出现”的报告。

完整的人类可读参考（每个导出、区域载荷、后端、安全）：
`website/docs/developer-guide/desktop-plugin-sdk.md`。

## 使用场景（When to Use）

- 用户要求新增桌面 UI 元素（面板、状态栏部件、仪表盘、命令），但不修改应用本身。
- 你希望把计算出的数据（通过 gateway RPC）展示在应用内。

## 前提条件（Prerequisites）

- Hermes 桌面应用（由它加载插件；仅有 CLI/gateway 不行）。
- 对 `$HERMES_HOME/desktop-plugins/` 的写权限（通常是
  `~/.hermes/desktop-plugins/`）。

## 运行方法（How to Run）

1. 从本技能目录中的 `templates/plugin.js` 创建
   `$HERMES_HOME/desktop-plugins/<name>/plugin.js`——默认路径是
   `~/.hermes/...`，在命名配置档下则是 `~/.hermes/profiles/<profile>/...`。
   保持 `<name>` 与插件 `id` 相同。
2. 桌面应用会监视该目录：文件写入后几秒内插件就会加载，之后每次保存都会
   原地热重载。无需重新加载步骤。（如果它仍未出现，回退方案：⌘K →
   **Reload desktop plugins**。）
3. 如果加载失败，应用会显示一个指明错误的 toast——修复文件并再次保存。

## 快速参考（Quick Reference）

唯一的导入面是 `@hermes/plugin-sdk`（外加 `react` /
`react/jsx-runtime`，它们解析到应用自带的 React——UI 要用 `jsx()` 调用编写，
而不是 JSX 语法；该文件不会被编译）。

- `host.state.*`——只读响应式原子（reactive atoms）：`activeSessionId`、`busy`、
  `awaitingResponse`、`busyBySession`、`cwd`、`gateway`（套接字状态，不是
  轮次忙碌）、`model`、`profile`、`viewport`，以及能感知分块（tile）的焦点
  会话原子：`focusedSessionId`（运行时 id——`session.*` RPC 的键）、
  `focusedStoredSessionId`（持久 id——用于导航 / 列表匹配）、
  `focusedSessionProfile`（焦点聊天的所属配置档——按机器人/配置档读取时
  优先用它而不是 `profile`；`profile` 是网关套接字的归属，不会随标签页焦点
  移动），以及 `focusedUsage`（焦点会话的实时 `UsageStats` 流，无需 RPC）。
  `busy` 在发送后焦点聊天正在工作时为真（思考中与流式输出）。
  `awaitingResponse` 在第一个助手载荷到达前为真。`busyBySession` 把运行时
  会话 id 映射为 → 轮次进行中，用于监视所有会话的名单。凡是应随用户在分块间
  移动的读数，优先使用焦点原子。在处理函数中用 `.get()` 读取，
  在组件中用 `useValue(atom)`。
- `host.request(method, params)`——网关 JSON-RPC（会话、配置、技能、cron——
  应用使用的一切）。
- `host.onEvent(type, fn)`——实时网关事件（`'*'` 表示全部）。返回一个
  清理函数。
- `host.notify({ kind, message })`, `host.navigate(path)`, `host.logs(...)`,
  `host.status()`, `haptic('tap')`。
- `ctx.register({ id, area, order?, render?, data? })`——贡献 UI。
  关键区域：`'statusBar.right'`/`'statusBar.left'`（信息块）、
  `'panes'`（布局区域——设置 `title` 与
  `data: { placement, dock?, width?, height? }`；面板会自动加入匹配的区域）、
  `PALETTE_AREA`（⌘K 命令）、`KEYBINDS_AREA`（可重新绑定的操作）、
  `THEMES_AREA`（`data` 是完整的 `DesktopTheme`）。
- THEMES：注册一个主题只会把它列入选择器。可在组件中用
  `useTheme().setTheme(name)` 选择它，或在没有组件上下文的回调（网关事件、
  套接字处理函数）中用 `requestTheme(name)`。对于无法解析的名称，
  `requestTheme` 会返回 `false` 并保持外观不变，因此应把它用作可用性检查，
  而不是强迫用户回到默认皮肤。
- 面板放置：`placement: 'left'|'right'|'bottom'|'main'` 是语义角色——
  面板会与该角色的现有面板堆叠（以标签页形式）。若要改为落在特定的**边缘
  （EDGE）**，请添加 `dock: { pane, pos }`——这与把面板拖到某个面板的放置
  芯片上效果相同。`pane` 是任意面板 id（`workspace` 是主线程；另外还有
  `sessions`、`terminal`、`files`、`review`、`logs`），`pos` 为
  `'top'|'bottom'|'left'|'right'|'center'`。例如“对话下方” =
  `dock: { pane: 'workspace', pos: 'bottom' }`——声明一个 `height`
  （例如 `'200px'`），以免它占据半个区域。
- 完整页面（FULL PAGES）：注册 `area: ROUTES_AREA` 并设置
  `data: { path: '/my-page' }` 和 `render`——该页面会像任何内置视图一样
  挂载到工作区（主）面板。再添加一个侧边栏导航行使其可到达：
  `ctx.register({ id: 'nav', area: SIDEBAR_NAV_AREA, data: { path: '/my-page', label: 'My Page', codicon: 'project' } })`
  （渲染在 Artifacts 下方，路由命中时点亮）——和/或添加一个调用
  `host.navigate('/my-page')` 的 `PALETTE_AREA` 命令。
- 转录指令（TRANSCRIPT directives）：注册 `area: TRANSCRIPT_DIRECTIVE_AREA`
  并设置 `data: { name: 'task', render: ({ attrs, streaming }) => jsx(...) }`，
  助手只要在单独一行发出 `::task{id="BB-12"}`，就能在聊天消息中内联渲染
  你的组件。属性是不可信的 `key="value"` 字符串——必须校验。未被认领 /
  格式错误的指令会回退为纯文本；核心自带的 `::preview{file="…"}` 就是参考。
  注册后要**告诉模型**它存在（通过捆绑技能或用户指令）——模型不会自行发现
  该名称。
- `ctx.storage.get/set/remove`——持久化，命名空间限定在你的插件内。
- `ctx.os`——经审核的操作系统入口，归因到你的插件：
  `ctx.os.notify({ title, body?, silent?, icon?, activate?, onActivate?, actions? })`
  发送原生操作系统通知。仅在用户离开 Hermes 时触发（应用内 toast 请用
  `host.notify`）；受“设置 ▸ 通知 ▸ ‘插件通知’”控制，并按插件限流——
  请把它留给真正值得注意的事件。`activate` 接受插件深链接
  （`hermes://index-network/intent/1`）、哈希路径
  （`/index-network/intent/1`）或 `{ path, params }`——与操作系统深链接使用
  同一解析器。操作按钮可以设置自己的 `activate` 或 `onAction`
  回调（仅在渲染器内；只有操作 id 会通过 IPC）。
  当能力不可用时，`ctx.os.openExternal(url)`、`ctx.os.revealPath(path)` 和
  `ctx.os.writeClipboard(text)` 会解析为 `false`（绝不抛出异常）。
- `ctx.i18n.register({ en, ja, ... })`——发布**自己的**语言包，作用域限定在
  你的插件内（绝不要编辑核心 `en.ts`）。值是字面字符串或插值函数；嵌套树
  通过点路径访问。在组件中用 `usePluginI18n(id)` 响应式读取，它返回
  `t('key', ...args)`（切换语言时会重新渲染），也可在处理函数 / 存储中通过
  `ctx.i18n.t` 读取。解析顺序遵循应用当前语言，然后是你的 `en`，最后是
  原始键名。
- 数据：`useQuery`/`useMutation`/`useQueryClient`/`queryClient`（应用唯一的
  React Query 客户端——缓存、去重、`refetchInterval`、像核心一样失效；
  绝不要手写轮询循环），另有用于插件本地状态的 `atom`/`computed`。
- 后端：如果插件带有 Python `plugin_api.py`（位于
  `~/.hermes/plugins/<id>/dashboard/`，清单中 `"api": "plugin_api.py"`），
  可用 `ctx.rest('/path', { method?, body?, timeoutMs? })` 访问它，并用其实时
  对应物 `ctx.socket('/events', onMessage)`——两者在构造上都限定在
  `/api/plugins/<id>` 之下（拒绝路径穿越）。在 **OAuth 远程模式下
  `ctx.socket` 是空操作**，因此始终保留轮询回退。只有插件位于 `config.yaml`
  的 `plugins.enabled` 中时，才会导入 Python 后端（这与应用内启用开关是
  分开的）。若要获取网关范围的数据，请改用 `host.request` /
  `host.onEvent`。
- `Contribute`（挂载作用域）：在组件内渲染
  `jsx(Contribute, { area, id, children })`，以便页面卸载时页面拥有的界面
  元素（例如 `TITLEBAR_AREAS.center` 中的标题栏控件）随之离开——
  `ctx.register` 用于永久贡献。
- 默认导出上的 `defaultEnabled: false` 会发布一个需主动启用的插件：它会
  出现在“设置 → 插件”清单中，在用户打开之前保持关闭。
- 用户在“设置 → 插件”中管理插件（实时启用 / 禁用、显示文件夹）。已禁用的
  插件在多次重启后仍保持禁用——不要对抗它；是用户把你关掉了。
- UI：应用的设计语言可直接导入——`Button`、`Input`、`Textarea`、`Select*`、
  `Switch`、`Checkbox`、`SegmentedControl`、`Tabs*`、`Dialog*`、
  `ConfirmDialog`、`DropdownMenu*`、`ContextMenu*`、`Popover*`、
  `Tip`/`Tooltip*`、`Badge`、`Kbd`/`KbdGroup`、`SearchField`、`ScrollArea`、
  `Separator`、`Skeleton`、`GlyphSpinner`、`EmptyState`、`ErrorState`、
  `CopyButton`、`StatusDot`、`LogView`、`Codicon`、`DecodeText`，以及 `cn`
  和 `icons.*`。优先使用这些组件，而不是手工编写的元素，这样插件看起来
  才像原生界面；使用主题变量设置样式，绝不要硬编码颜色。

## 操作步骤（Procedure）

1. 选择一个简短的 kebab-case `id`；文件夹名必须与之一致。
2. 从 `templates/plugin.js` 开始；保持默认导出的结构
   （`{ id, name, register(ctx) }`）。
3. 对于面板，注册 `area: 'panes'` 并提供 `placement` 提示和返回组件的
   `render`——应用会自动将其放入合适的区域；之后用户可以把它拖到任何位置。
4. 用 `host.request` 获取数据和 / 或用 `host.onEvent` 订阅；
   轮询间隔绝不要快于几秒。
5. 用文件工具写入文件，然后请用户从 ⌘K 运行
   **Reload desktop plugins**。

## 陷阱（Pitfalls）

- **绝不要**硬编码颜色或背景（`#000`、`black`、`rgb(...)`）。面板已经位于
  应用的编辑器背景上——不要动背景，其他一切都使用主题变量：
  `var(--ui-text-secondary)`、`var(--ui-text-quaternary)`、
  `var(--ui-stroke-secondary)`、`var(--ui-accent)`。对于画布绘制，用
  `getComputedStyle(canvas).getPropertyValue('--ui-accent')` 解析一次即可。
- 只引用已导入的内容——忘记导入的组件（例如 `StatusDot`）会在渲染时产生
  ReferenceError。仔细检查 `jsx()` 调用中的每个标识符都出现在导入行中。
- 画布面板**必须**用 `ResizeObserver` 跟踪容器并重新设置画布尺寸
  （width/height 属性，而不仅是 CSS）——面板会不断改变大小（拖动分隔条、
  切换布局）；只在挂载时设置尺寸会留下空白或导致缩放模糊。
- JSX 语法无法解析——文件以未编译形式加载。请使用 `react/jsx-runtime` 中的
  `jsx('div', { children: ... })`。
- 除了 `@hermes/plugin-sdk`、`react` 和 `react/jsx-runtime`，不要导入任何
  其他内容；其他说明符无法解析。
- 处理函数必须以命令式方式读取状态（`$atom.get()`），绝不能从渲染闭包中
  读取——否则快速事件会看到过期值。
- 保持组件小巧；只在渲染该值的叶子组件中订阅（`useValue`）。

## 验证（Verification）

- 运行 **Reload desktop plugins** 后，插件的 UI 会出现。
- 不出现错误 toast（“Plugin <name> failed to load”）；如果出现，消息会指出
  失败原因——修复并重新加载。
- 对于面板：新区域可见，并且像任何核心面板一样可以拖动。
