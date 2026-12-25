# 桌面应用插件——界面面板、命令、控件（Desktop App Plugins）

为 Hermes 桌面应用编写插件：状态栏项、布局面板、命令面板命令、快捷键绑定、路由与主题。插件是一个纯 JavaScript 的 ESM 单文件，由应用在运行时加载——无需构建步骤，无需改动仓库。插件还可与自己的 Python 后端命名空间通信（`ctx.rest`/`ctx.socket` → `/api/plugins/<id>`）；通用 Python 插件系统（`~/.hermes/plugins/`）另有文档说明。

磁盘上有两个入口，契约相同且均支持热重载：

- `$HERMES_HOME/desktop-plugins/<id>/plugin.js` —— 独立桌面插件。默认以启用状态加载。
- `$HERMES_HOME/plugins/<id>/desktop/plugin.js` —— 统一智能体插件包的桌面部分：承载 Python 插件（`plugin.yaml`）的同一文件夹及其 `dashboard/plugin_api.py` 后端，把桌面 UI 与它们并列放置，因此一个功能作为单个文件夹安装或卸载。Electron 外壳会把该部分复制到 `desktop-plugins/<id>/`（附带 `.hermes-package.json` 标记）——这是渲染进程唯一加载的根目录——因此该面板属于应用级，不随所选 profile 变化而出现或消失。该部分为可选启用（OPT-IN）：它会在 Capabilities → Plugins 中列出，但在用户切换开启之前保持关闭（与 Python 部分的 `plugins.enabled` 门控一致）。安装后请告知用户将其打开——在检查该开关之前，不要去排查“插件不出现”的报告。

完整人工参考（每个导出、区域负载、后端、安全）：`apps/docs/content/en/developer-guide/desktop-plugin-sdk.md`。

## 何时使用

- 用户需要新的桌面 UI 元素（面板、状态栏控件、仪表盘、命令），而不修改应用本身。
- 你希望把（通过 gateway RPC）计算出的数据呈现在应用内。

## 前置条件

- Hermes 桌面应用（它负责加载插件；仅 CLI/gateway 不行）。
- 对 `$HERMES_HOME/desktop-plugins/` 的写权限（通常为 `~/.hermes/desktop-plugins/`）。

## 如何运行

1. 从 `templates/plugin.js`（位于本技能目录）创建 `$HERMES_HOME/desktop-plugins/<name>/plugin.js`——默认即 `~/.hermes/...`，或在具名 profile 下为 `~/.hermes/profiles/<profile>/...`。保持 `<name>` 等于插件 `id`。
2. 桌面应用监视该目录：文件落盘后数秒内插件即加载，此后每次保存都会原地热重载。无需重载步骤。（若未出现，回退方式：⌘K → **Reload desktop plugins**。）
3. 若加载失败，应用会弹出指明错误名称的提示——修正该文件并再次保存。

## 快速参考

唯一的导入面是 `@hermes/plugin-sdk`（外加 `react` / `react/jsx-runtime`，它们解析到应用自身的 React——用 `jsx()` 调用书写 UI，而非 JSX 语法；该文件不经编译）。

- `host.state.*` —— 只读的响应式原子：`activeSessionId`、`busy`、`awaitingResponse`、`busyBySession`、`cwd`、`gateway`（socket 状态，不是回合忙碌状态）、`model`、`profile`、`viewport`，另有能感知 tile 的聚焦会话原子：`focusedSessionId`（运行时 id——用于 `session.*` RPC 的键）、`focusedStoredSessionId`（持久 id——用于导航 / 列表匹配）、`focusedSessionProfile`（聚焦对话的所属 profile——与 `profile` 是同一个值，后者指明插件所服务的智能体并跟随焦点；`gatewayProfile` 则是 gateway socket 的宿主，不跟随焦点），以及 `focusedUsage`（聚焦会话的实时流式 `UsageStats`，无需 RPC）。在发送后聚焦对话工作期间（思考与流式输出），`busy` 为 true。`awaitingResponse` 在首个助手负载到达前为 true。`busyBySession` 将运行时会话 id 映射到回合进行中状态，供监视每个会话的名单列表使用。对于应在各 tile 之间跟随用户的任何读数，优先使用聚焦原子。在处理器中用 `.get()` 读取，在组件中用 `useValue(atom)` 读取。
- `host.request(method, params)` —— gateway JSON-RPC（会话、配置、技能、cron——应用所用的一切）。
- `host.onEvent(type, fn)` —— 实时 gateway 事件（`'*'` 表示全部）。返回一个释放函数。
- `host.notify({ kind, message })`、`host.navigate(path)`、`host.logs(...)`、`host.status()`、`haptic('tap')`。
- `ctx.register({ id, area, order?, render?, data? })` —— 贡献 UI。关键区域：`'statusBar.right'`/`'statusBar.left'`（状态芯片）、`'panes'`（布局区——设置 `title` 与 `data: { placement, dock?, width?, height? }`；面板会自动加入匹配的区域）、`PALETTE_AREA`（⌘K 命令）、`KEYBINDS_AREA`（可重新绑定的动作）、`THEMES_AREA`（`data` 为完整的 `DesktopTheme`）。
- 主题：注册一个主题只会将其列入选择器。在组件中用 `useTheme().setTheme(name)` 选择它，或在没有组件的回调中（gateway 事件、socket 处理器）用 `requestTheme(name)` 选择它。`requestTheme` 对无法解析的名称返回 `false` 且不改变外观，因此要用它作为可用性检查，而不是把用户强行拉回默认皮肤。
- 面板放置：`placement: 'left'|'right'|'bottom'|'main'` 是语义角色——面板与同角色的现有面板堆叠（分页）。若要落到某个特定边缘，则添加 `dock: { pane, pos }`——这与把面板拖到某面板的放置芯片上是同一手势。`pane` 为任意面板 id（`workspace` 是主线程；另有 `sessions`、`terminal`、`files`、`review`、`logs`），`pos` 为 `'top'|'bottom'|'left'|'right'|'center'`。例如“在对话下方”即 `dock: { pane: 'workspace', pos: 'bottom' }`——请声明 `height`（如 `'200px'`），以免它占去半个区域。
- 完整页面：注册 `area: ROUTES_AREA` 并附带 `data: { path: '/my-page' }` 与 `render`——该页面像任何内建视图一样挂载在工作区（主）面板中。用侧边栏导航行使之可到达：`ctx.register({ id: 'nav', area: SIDEBAR_NAV_AREA, data: { path: '/my-page', label: 'My Page', codicon: 'project' } })`（渲染在 Artifacts 下方，在该路由时点亮）——和/或注册一个 `PALETTE_AREA` 命令调用 `host.navigate('/my-page')`。
- 转录指令：注册 `area: TRANSCRIPT_DIRECTIVE_AREA`，带 `data: { name: 'task', render: ({ attrs, streaming }) => jsx(...) }`，助手只需在独立一行发出 `::task{id="BB-12"}`，即可在聊天消息中内联渲染你的组件。属性是不可信的 `key="value"` 字符串——请校验它们。未被认领或格式错误的指令回退为纯文本；核心自带的 `::preview{file="…"}` 是参考范例。注册之后，要告知模型它存在（通过随附技能或用户的指令）——模型不会自行发现该名称。
- 工具媒体：统一包的桌面部分可以绘制其自身工具产生的 `MEDIA:` 文件——`area: TOOL_MEDIA_RENDERER_AREA`，`data: { tools: ['my_tool'] /* or 'mcp__myserver__*' */, render: ({ file, toolName, args, result, sessionId, fallback }) => … }`。归属会对照后端的注册表检查（对核心或其他插件工具的认领会遭拒绝）；对不绘制的任何对象返回 `fallback`；`file.resolveUrl()` 在远程后端上有效。无需技能指令——工具继续发出普通的 `MEDIA:` 行。
- `ctx.storage.get/set/remove` —— 以你的插件为命名空间的持久化。
- `ctx.files` —— 唯一的文件入口：插件自身的数据文件夹（`'data'`）以及用户通过 `ctx.files.requestFolder()` 授予的文件夹（应用的选择器；在 Capabilities ▸ Plugins 下列出且可撤销）。调用接受文件夹句柄加相对路径（`list`、`stat`、`readText`、`readDataUrl`、`writeText(…, { exclusive })`、`rename`、`trash`），并解析为 `{ ok, … }` / `{ ok: false, error }`；`..`、绝对路径、越界的符号链接以及 Hermes 自身的数据由主进程拒绝。绝不要在插件中调用 `window.hermesDesktop` 的文件方法。
- `ctx.os` —— 经过整理的 OS 入口，归属到你的插件：`ctx.os.notify({ title, body?, silent?, icon?, activate?, onActivate?, actions? })` 发送原生 OS 通知。仅在用户离开 Hermes 时触发（应用内提示请用 `host.notify`）；受 Settings ▸ Notifications ▸ "Plugin notifications" 门控，并按插件限流——请将其保留给真正值得注意的事件。`activate` 接受插件深链（`hermes://index-network/intent/1`）、哈希路径（`/index-network/intent/1`）或 `{ path, params }`——与 OS 深链使用同一解析器。动作按钮可自行设置 `activate` 或一个 `onAction` 回调（仅渲染进程；跨 IPC 的只有动作 id）。`ctx.os.openExternal(url)`、`ctx.os.revealPath(path)` 与 `ctx.os.writeClipboard(text)` 在能力不可用时解析为 `false`（永不抛出）。
- `ctx.pet.say(text, { id?, tone?: 'info'|'wait'|'error', ttlMs? })` —— 在核心宠物的气泡中显示一行简短纯文本（窗口内与弹出模式均可），并标注你的插件名；返回一个释放函数。上限 120 字符，TTL 默认 6 秒（1–30 秒），相同的 `id` 会替换，有限流，卸载时清除；核心的错误 / 等待状态优先；没有可见宠物时（`ctx.pet.visible`）不显示。`ctx.pet.clear(id?)`。绝不要自行在 DOM 中定位宠物画布或将其叠加。
- `ctx.runAction('view.showBrowser')` —— 通过与其快捷键 / 面板条目相同的处理器运行内建应用动作，因此被重新绑定的快捷键不会破坏它；返回 `{ ok: true }` 或 `{ ok: false, reason: 'unknown'|'denied'|'unavailable', error }`（永不抛出）。仅限视图 / 导航动作；`ctx.listActions()` 会列出它们（`PluginAppActionId` / `PLUGIN_APP_ACTIONS`）。绝不要派发合成的 `KeyboardEvent` 来触发应用快捷键。
- `ctx.i18n.register({ en, ja, ... }, { redesign? })` —— 交付你自己的语言包，作用域限于你的插件（绝不要编辑核心 `en.ts`）。值为字面字符串或插值函数；嵌套树用点路径寻址。在组件中用 `usePluginI18n(id)` 响应式读取，它返回 `t('key', ...args)`（在语言或外壳切换时重新渲染），或在处理器 / 存储中通过 `ctx.i18n.t` 读取。解析顺序遵循应用当前语言，其次你的 `en`，最后是原始键名。如果你的文案提到 bots/profiles/gateways/cron 任务，请传入 `{ redesign: { en: {...only the reworded keys} } }`：改版外壳在那里读取 Agents/Machines/Routines，经典外壳读取你的语言包。
- `ctx.i18n.registerAppLocale('pl', { endonym: 'Polski', rtl?, translations })` —— 语言包：为整个应用新增或扩展一种语言。`translations` 是应用目录的部分内容（嵌套，或像 `pl.desktop.yaml` 那样的扁平点键）；缺失的键回退到随附目录再回退到英文；英文为函数之处若给出字符串，则使用位置占位符 `{0}`/`{1}`。卸载时丢弃。键集合：`locales/_keys.desktop.json`（`pnpm run i18n:keys`）。注册永不改变 `display.language`。`host.i18n.registerAppLocale` 是无 ctx 的孪生接口（返回释放函数）；`host.i18n.languageOptions()` 列出随附 ∪ 已注册 ∪ 后端语言。
- 数据：`useQuery`/`useMutation`/`useQueryClient`/`queryClient`（应用唯一的 React Query 客户端——像核心那样使用缓存、去重、`refetchInterval`、失效；绝不要手写轮询循环），外加用于插件本地状态的 `atom`/`computed`。
- 后端：若插件提供 Python 的 `plugin_api.py`（位于 `~/.hermes/plugins/<id>/dashboard/`，清单为 `"api": "plugin_api.py"`），用 `ctx.rest('/path', { method?, body?, timeoutMs? })` 访问它，其实时孪生为 `ctx.socket('/events', onMessage)`——二者按构造即限定在 `/api/plugins/<id>`（路径穿越会被拒绝）。`ctx.socket` 在 OAuth 远程上是**空操作**，因此务必保留轮询回退。只有在 `config.yaml` 中插件位于 `plugins.enabled` 时才会导入 Python 后端（与应用内的启用开关分开）。对于 gateway 范围的数据，请改用 `host.request` / `host.onEvent`。
- `Contribute`（挂载作用域）：在组件内渲染 `jsx(Contribute, { area, id, children })`，使页面拥有的界面元素（例如 `TITLEBAR_AREAS.center` 中的标题栏控件）随页面卸载而离开——`ctx.register` 用于永久性贡献。
- 默认导出上的 `defaultEnabled: false` 交付一个需主动启用的插件：它在 Settings → Plugins 中列出，在用户将其打开之前保持关闭。
- 用户在 Settings → Plugins 中管理插件（实时启用 / 禁用、打开文件夹）。被禁用的插件在重启后仍保持禁用——不要与之对抗；是用户关掉了你。
- UI：应用的设计语言，可直接导入——`Button`、`Input`、`Textarea`、`Select*`、`Switch`、`Checkbox`、`SegmentedControl`、`Tabs*`、`Dialog*`、`ConfirmDialog`、`DropdownMenu*`、`ContextMenu*`、`Popover*`、`Tip`/`Tooltip*`、`Badge`、`Kbd`/`KbdGroup`、`SearchField`、`ScrollArea`、`Separator`、`Skeleton`、`GlyphSpinner`、`EmptyState`、`ErrorState`、`CopyButton`、`StatusDot`、`LogView`、`Codicon`、`DecodeText`，外加 `cn` 与 `icons.*`。优先使用这些而非手写元素，使插件看起来原生；用主题变量设置样式，绝不用硬编码颜色。

## 两种外壳

应用渲染两种外壳之一：**经典** 与 **改版**（默认；Settings → Appearance → Redesigned interface 可切换）。相同的贡献区域在两者中都可用；变化的是它们显示的位置：

- 侧边栏导航行（`SIDEBAR_NAV_AREA`）在经典中为导航行，在改版的 60px 轨道上为按钮（图标 = 你的 `codicon`，提示 = 你的 `label`；在你的路由及其子路由时点亮）。`SIDEBAR_NAV_PREFS_AREA` 的隐藏 / 排序对两者都生效；在轨道上，Chats、Agents 与 Settings 永不移动。
- 会话行装饰在两者中都会渲染；在改版中它们位于该行唯一按钮的内部（前置项在标题之前，后置项在时间之前）——请保持它们非交互，或在点击时调用 `stopPropagation()`。
- `sidebar.profileGroup.header` 在经典中渲染于 profile 分组顶部，在改版侧边栏中渲染于各智能体标题之下。
- 在经典中，当覆盖页面（设置、Agents、…）打开时标题栏槽位会卸载，这一直如此；在改版中这些是日常去向，因此它们保持挂载，仅被隐藏。
- 可折叠面板在经典中于 640px 以下离开网格，在改版中于 1024px 以下变为 sheet（保持其声明的宽度）。`host.state.viewport.narrow` 在两种外壳中都在 640px 以下为 `true`。
- 插件页面：两种外壳中页面都获得具有确定高度的块级盒——用 `h-full` 而非 `flex-1` 设定根元素尺寸。
- 改版中当前受限：状态栏项（没有状态条；它们仅出现在轨道的 System 弹出层中，且需 Advanced mode），以及针对经典标记编写的主题 CSS。`ctx.runAction('view.toggleStatusbar')` 在那里返回 `{ ok: false, reason: 'unavailable' }`。
- Capabilities → Plugins：一个开关在两种外壳中同时启用某个包的桌面部分与智能体部分；在改版中，单个智能体自身的设置可为该智能体关闭它的那一部分。

## 步骤

1. 选一个简短的 kebab-case `id`；文件夹名必须与之匹配。
2. 从 `templates/plugin.js` 开始；保持默认导出的形状（`{ id, name, register(ctx) }`）。
3. 对于面板，注册 `area: 'panes'` 并给出 `placement` 提示以及返回你的组件的 `render`——应用会自动将其放入合理的区域；此后用户可把它拖到任意位置。
4. 用 `host.request` 获取数据，和/或通过 `host.onEvent` 订阅；轮询频率绝不要快于几秒。
5. 用你的文件工具写入文件，然后请用户从 ⌘K 运行 **Reload desktop plugins**。

## 常见陷阱

- 绝不要硬编码颜色或背景（`#000`、`black`、`rgb(...)`）。面板本就位于应用的编辑器背景之上——不要改动背景，其余一切使用主题变量：`var(--ui-text-secondary)`、`var(--ui-text-quaternary)`、`var(--ui-stroke-secondary)`、`var(--ui-accent)`。画布绘制时，用 `getComputedStyle(canvas).getPropertyValue('--ui-accent')` 一次性解析它们。
- 只引用你已导入的对象——忘记导入的组件（例如 `StatusDot`）在渲染时是 ReferenceError。逐一复核 `jsx()` 调用中的每个标识符都出现在导入行中。
- 画布面板必须用 `ResizeObserver` 跟踪其容器并调整画布尺寸（width/height 属性，而不仅是 CSS）——面板会不断改变尺寸（拖动分隔条、切换布局）；仅在挂载时计算尺寸会留下空白或造成模糊缩放。
- JSX 语法无法解析——该文件在未编译状态下加载。使用来自 `react/jsx-runtime` 的 `jsx('div', { children: ... })`。
- 除 `@hermes/plugin-sdk`、`react` 与 `react/jsx-runtime` 之外不要导入任何东西；其他说明符无法解析。
- 处理器必须命令式地读取状态（`$atom.get()`），绝不要从渲染闭包读取——否则快速事件会看到陈旧的值。
- 保持组件小；只在渲染该值的叶子组件中订阅（`useValue`）。

## 验证

- 在 **Reload desktop plugins** 之后，插件的 UI 出现。
- 未出现错误提示（"Plugin <name> failed to load"）；若出现，该消息会指明失败原因——修正后重新加载。
- 面板：新区域可见，且像任何核心面板一样可拖动。
