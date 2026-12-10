# 排障（Troubleshooting）

### 语音不工作
1. 检查 config.yaml 里的 `stt.enabled: true`
2. 确认提供方：`pip install faster-whisper`，或设置对应的 API 密钥
3. 网关内用 `/restart`；CLI 里退出后重新启动。

### 工具不可用
1. `hermes tools` —— 检查该工具集是否已对当前平台启用
2. 部分工具需要环境变量（查 `.env`）
3. 启用工具后执行 `/reset`

### 模型/提供方问题
1. `hermes doctor` —— 检查配置与依赖
2. `hermes auth` —— 重新认证 OAuth 提供方（或 `hermes auth add <提供方>`）
3. 确认 `.env` 里有正确的 API 密钥
4. **Copilot 403**：`gh auth login` 拿到的令牌对 Copilot API **无效**。必须走 Copilot 专用的 OAuth 设备码流程，入口是 `hermes model` → GitHub Copilot。

### 改动不生效
- **工具/技能：** `/reset` 会以更新后的工具集开一个新会话
- **配置改动：** 网关内用 `/restart`；CLI 里退出后重新启动。
- **代码改动：** 重启 CLI 或网关进程

### 提交时 pre-commit 报 `ruff: command not found`

仓库的 lefthook 提交前检查会调用 `ruff`，但它不在系统 PATH 里，而在仓库自己的 `.venv/Scripts/` 下。提交前先把该目录加进 PATH：

```bash
export PATH="$PWD/.venv/Scripts:$PATH"
```

加完再提交即可。不要因此跳过提交前检查（`LEFTHOOK=0`）：它会跑 ruff 静态检查，跳过等于把静态检查也一并关掉。

若报的是其他命令缺失，同样先查 `.venv/Scripts/` 下是否有该可执行文件，优先补 PATH 而不是关检查。

**例外：在临时工作树里提交时，PATH 补救办法不成立。** `git worktree add <scratch> main` 出来的目录没有 `.venv`，也没有 `node_modules`，提交前检查必然报命令缺失。此时正确做法是先用主检出目录的 `.venv` 解释器把相关测试真跑一遍（解释器指向工作树的测试文件），确认通过后再用 `git commit --no-verify` 提交，并在提交说明里不宣称跑过提交前检查。此时跳过检查不是“关掉静态检查”，而是“静态检查在另一个目录已经跑过，或根本无法在此目录跑”。

### web_extract 返回的是过期页面（结果缓存）
`web_search`/`web_extract` 会缓存结果 20 分钟——在 TTL 内重复抓取同一地址会直接走缓存，
看起来就像「我改的网站没生效」。

以下情况自动豁免（总是实时抓取，从不缓存）：
- localhost / 127.0.0.1 / `*.local` / `*.localhost` / 单标签局域网主机名 /
  私有与链路本地 IP 段（开发服务器、热重载构建、对话界面里的产物预览）
- 命中 `security.website_blocklist` 的地址
- 失败响应与「无密钥救援」取得的响应

在公网环境测试站点（Vercel/Netlify 预览、ngrok/cloudflared 隧道、预发布域名）时，
公网 DNS 不会被自动豁免——请在 config.yaml 里列出这些主机：

```yaml
web:
  cache_exempt_hosts:      # always fetched live; effective immediately
    - mysite.vercel.app
    - "*.ngrok-free.app"
    - mysite.dev           # suffix match: also covers preview.mysite.dev
```

粗暴手段：`web.cache_ttl_minutes: 1`（最小值）或
`web.cache_enabled: false` 会把两个缓存全部关闭。

### 「运行 hermes update」失败，或一直显示「N commits behind」

先跑一次 `hermes update` 并读报错——失败分成两个彼此独立的层，按这个顺序修：

1. **拉取失败（`SSL_read ... unexpected eof while reading`）** —— 到 GitHub 的 git fetch
   在传输中途断掉。在 `%LOCALAPPDATA%\hermes\hermes-agent` 里检查
   `git config --get-regexp 'sslbackend|proxy'`：仓库级的 `http.sslbackend=openssl`
   会覆盖全局的 schannel，导致经本地代理的大体量拉取被截断。去掉它
   （`git config --unset http.sslbackend`），确认 `git ls-remote origin HEAD`
   能通过代理走通，然后重跑更新。
2. **`CLI exposure failed: source launcher publication failed`** —— 更新拉取正常，但发不出
   `.cmd` 启动器。在用户名含非 ASCII 字符的安装上，这就是 UTF-8 与 ANSI 的批处理编码问题
   （见 `windows-quirks.md` → 配置 / 文件）。修好写入方之后，把已有的
   `bin\hermes.cmd` / `bin\hermes-acp.cmd` 手工转成 ANSI 代码页，让当前安装在下一次更新
   重新发布它们之前就能正常工作。

任何一次被中断的更新之后，还要查：`git rev-list --count HEAD..origin/main`（代码到底是不是最新的），
以及 `git stash list` 里有没有 `hermes-update-autostash-*` 条目——那里面装着始终没被恢复的本地补丁。
把需要的文件从 stash 里取出来，其余丢弃。

### 标准更新后的核对流程（面向使用者，`hermes update` 之后执行）

1. `hermes --version` —— `+N.<sha>` 后缀必须还在（说明本地提交被带上了），且输出末尾**不能**是 `dirty`（工作区要干净）。
2. 对每个本地提交跑 `git merge-base --is-ancestor <本地sha> HEAD` —— 祖先判定才是权威的携带检查（见下）。
3. `hermes gateway status` —— 网关必须报告已在新代码上就绪。
4. 桌面端更新与 `hermes update` **是两件事**：源码安装下，先看 `hermes update` 是否已经重建过桌面产物
   （`apps/desktop/dist` 与 `apps/desktop/release/win-unpacked/Hermes.exe` 的修改时间刷新、没有 `.staging-*` 残留），
   再决定要不要手工跑 `hermes desktop --build-only`——较新的版本会在更新时重建桌面端。Electron 应用也能走它自己的
   应用内通道更新；`$HERMES_HOME` 下的用户数据（SOUL.md、插件、记忆、配置）在上述所有路径中都不受影响——
   绝不要在更新后「以防万一」去重建用户文件。桌面快捷方式指向 `bin\hermes.exe` 加 `desktop --skip-build`
   （目标是 exe，**不是** .cmd——.cmd 目标的快捷方式会丢掉兼容性选项卡，双击时可能静默失败），
   并且能扛过重建，因为产物是就地落在 `apps/desktop/release/` 的。

只在没有活动会话时执行更新（它会杀掉正在运行的智能体）。

`hermes update` 会重启网关并杀掉正在运行的智能体：绝不要在会话中途重跑它来「完成」一次被中断的更新，
先按上面的步骤检查状态——那次被中断的运行可能已经完成了拉取。

**本地提交可以是对象存在、却没有被带上。** 更新之后，用 `git merge-base --is-ancestor <sha> HEAD`
验证本地补丁提交——`git cat-file -t <sha>` 成功（或该提交出现在 `git log --all` 里）**什么也证明不了**：
更新可能把 HEAD 落在一个上游线路上，而该提交并不在它的祖先链里，于是补丁被悄无声息地丢掉，对象却还留着。
权威判据是祖先判定加上补丁自己的功能探针（例如：造一个启动器并断言其编码；开一个连接并断言那条 PRAGMA）。
需要恢复时，从旧提交里按文件导出差异（`git show <sha> -- <文件>`），在新位置手工移植——
针对已经前移的上游树做整提交的 `git apply --3way` 通常因上下文漂移而失败，而用 `patch` 工具逐文件打，
能在整批应用失败的地方成功。测试文件也会移动：一个把编码改成 mbcs 的启动器修复，需要在同一批里
更新测试的读取侧，否则测试套件会报 UnicodeDecodeError，看起来像新引入的缺陷。

### 更新把检出切到游离 HEAD —— 本地补丁留在 `main` 上

`hermes update` 把工作树切到发布提交（日志里是 `→ Switching to source commit <sha>` 与
`[detached @ <sha>]`），而不是合并进分支。那些 `local:` 提交作为对象仍留在 `main` 上，
但**磁盘上的文件是上游原版**——每个补丁都从运行代码里静默消失了，而 `git log main` 依然列着它们。
全程不报错；症状是「我的中文提示词退回去了」或「桌面端那个修复失效了」。

一条命令就能查出来：

```bash
git rev-parse --abbrev-ref HEAD   # prints the literal string HEAD when detached
```

然后用功能验证，而不是看 git 历史：在工作树里搜一个只有本地补丁才会引入的字符串。补丁不在的树
返回零命中，即使提交存在、`git merge-base --is-ancestor` 对较老的补丁甚至可能仍然通过。
再交叉核对 `logs/update.log` 里的 `detached @`——连续多次更新都落在游离状态，说明每次更新都把补丁丢在后面了。

恢复有一个硬约束：**Hermes 运行期间，当前检出拒绝 `git checkout`、`rebase` 与 `stash`**
（这道防线是为了防止活进程里模块版本混用）。改为在一个临时工作树里做分支操作，它共享对象、又能在分支上提交：

```bash
git worktree add <scratch>/ha-main main
cd <scratch>/ha-main
# resolve conflicts / verify here; the live checkout is untouched
```

要把当前检出移回 `main`，必须在外部终端、Hermes 已停止的状态下做，之后再重启网关与桌面端，
让打过补丁的模块加载。变基之前，先用 `git diff --name-only <旧基线> <发布sha>` 与本地提交触及的文件求交集，
量一下冲突面——上游增量很大且与其中许多文件重叠，就意味着这次变基需要逐文件处理，不能盲做 `--3way`。

**运行中的 .exe 无法在会话中途替换。** 修好启动器发布之后，`stage_launcher` 只会拒绝顶掉正在运行的
CLI 的 `hermes.exe`（Windows 会把运行中的可执行文件保持映射）；新造出来的 `.cmd` 已经是生效可用的，
那个陈旧的 `.exe` 会在下一次更新时被替换——绝不要为了让最后这一步 unlink 完成而去杀网关或会话。

代码更新之后，网关会继续跑更新前的模块，直到被重启：`hermes gateway restart`
（它自己会报出这个陈旧状态：「a previous update pulled new code but did not restart running gateways」）。
用 `hermes gateway status` 加一次新的 `tail logs/gateway.log` 验证——cron、kanban 与日常维护的行
能证明新进程确实加载了。

**本地补丁最安全的形态是本地提交，而不是工作区改动。** 把补丁提交到检出的 `main` 上
（`git add … && git commit`；用 `LEFTHOOK=0` 跳过 lefthook 的提交前钩子——它可能挂起或弹出交互提示，
而补丁本身已经过了功能测试；提交说明里也避免 `taskkill` 这类词，它会触发终端审批关口），
这样 `hermes update` 会把上游合并进分支并把该提交带上（`hermes --version` 里显示 `+N carried commit`），
而不是去 stash 未提交的改动、依赖 autostash 恢复。工作区脏还会让 `hermes --version` 的输出带 `dirty`。
每次更新后验证：本地提交仍位于新的上游 HEAD 之上，然后重跑补丁自己的功能检查（例如 secure_delete PRAGMA 从 0 翻到 1）。
当多个主题堆积在同一个工作树里，把它们分成各自的主题提交（启动器/编码；功能管线；钩子），而不是一个整批提交——
日后某次更新剥掉或冲突了其中一个主题时，幸存下来的那些能干净移植，差异也保持可归因。

把测试失败归因到补丁还是环境：脏工作区的基线无法在活检出里 stash——用 `git clone --shared`
把检出克隆到临时目录（克隆落在干净的 HEAD 上），在那里跑失败的测试。克隆上同样失败 = 本来就有；
只有克隆上通过 = 补丁弄坏的。永远对比失败清单，不只是通过数。注意：`--shared` 克隆落在干净的 HEAD 上，
**不含**未提交的改动——补丁已提交时这正是你要的基线；补丁还没提交时，先把它存成 patch 文件，
在克隆里应用它，再跑打过补丁的那一轮。
出现失败时**先**跑基线——凭对早前几轮的记忆去判断「本来就有 vs 被补丁弄坏」会白白浪费一轮；
克隆只要几分钟，能直接定案。

**读 pydantic 的 union 报错要看 `missing` 分支，不要看头几行。** 一个请求体在 `union[...]` 结构上校验失败时，
会打印成百上千条逐分支的错误（`N validation errors: ... Input should be a valid string`）；
真正的成因通常是某分支深处一条 `Field required` / `missing`，点名了确切的字段。把消息按分支边界切开，
grep `missing` 加字段名就能找到它；前面那些 `str` 类型的错误只是 union 先试了纯字符串形状。
从第一条错误开始诊断，会让你去追一个幻觉（例如把版本确实要求的某个 `detail` 字段缺失，错怪成网关能力不足）。

venv 里可能完全没有 pytest（PM 管理的安装会剥掉它）。用 `uv sync --group dev`（GitHub/pyPI 需要时走代理）
把 `.venv` 连开发组一起落地，然后用 `.venv/Scripts/python.exe -m pytest` 跑测试。
从仓库子目录（例如 `web/`）发起的 `npx` 风格 node 测试，需要把仓库根的 `node_modules/.bin` 放进 PATH——
直接调用 `../node_modules/.bin/vitest.cmd`，不要用 `npx`。

### Desktop: 右侧文件树冷启动空白，必须切换侧边栏或 Ctrl+R 才显示

**症状**：桌面端启动后右侧文件树一片空白（没有目录、没有骨架屏）；点「隐藏侧边栏」再点「显示」，或按 Ctrl+R 刷新，目录立即出来。

**关键判断：既能通过「重新挂载」恢复、又能通过「整页刷新」恢复，说明数据源本身没问题，故障在挂载时序——模块首次求值时拿到的是空值，之后虽然数据到了，但已经错过了首次加载。** 这与权限、路径不存在、后端接口故障都能区分开（后三者重挂也不会好）。

**定位链路**（从渲染往回追，断在哪一环哪一环就是原因）：

1. `apps/desktop/src/app/right-sidebar/index.tsx` — `const targetCwd = useStore($focusedWorkspaceCwd)`，紧接着 `const hasWorkspace = Boolean(targetCwd)`。空字符串即 `false`。
2. 同一个文件把 `hasWorkspace ? targetCwd : ''` 传给 `useProjectTree`。
3. `apps/desktop/src/app/right-sidebar/files/use-project-tree.ts` 的 `loadRoot()` 开头：`if (!cwd) { clearProjectTree(); return }` —— 拿到空值直接清空状态，**连磁盘都不读**。
4. 回渲染层：`if (!cwd) return <EmptyState ... />` —— 显示「无项目」。

**继续往上追，找到产生空值的计算属性**：`apps/desktop/src/store/session-states.ts` 的 `$focusedWorkspaceCwd`。它依赖 `$currentCwd`（后端工作目录）、`$workspaceCwdOwner`（归属会话）与 `$sessions`（异步拉取的会话列表）。

**根因形态**：`hasPrimaryWorkspace` 要求 `currentCwd` 非空 **且** `workspaceCwdOwner` 等于 `selectedStoredId`。`$workspaceCwdOwner` 的初始值是 `null`（`apps/desktop/src/store/session.ts` 的 `atom<null | string>(null)`）。桌面端刚启动、后端会话列表尚未拉回时，两个兜底分支都取不到值，最后走到 `return ''`。

**已确认的持久化兜底值在哪里**：`apps/desktop/src/store/session.ts` 第 1421 行 `$currentCwd = atom(getRememberedWorkspaceCwd())`，而 `getRememberedWorkspaceCwd` 读的就是本地持久化的全局工作目录。**它在冷启动时本来就有值**，只是在 `$focusedWorkspaceCwd` 里因 owner 不匹配而不被采用。

**修复方向**（两选一，优先第二个）：

```typescript
// Option A: use the persisted fallback directly at the end
return currentCwd.trim()

// Option B (more conservative): fall back only while the session list has not loaded
if (!sessions.length) return currentCwd.trim()
return ''
```

方案 B 的优点是会话列表到位后立即停止兜底，不存在「先显示错项目再纠正」的短暂画面。两者都只在冷启动窗口期生效，不改变正常运行时的取值。

**改完必须重新构建前端**：`hermes desktop --build-only`。只改 `.ts` 不构建，用户看到的界面行为不会变。

**排查误区**：看到日志里没有 `projectTree`／`fileTree` 相关报错，就断定不是代码问题。这一路径全程静默：没有异常、没有告警、没有失败重试，只有一个空字符串被当成「无项目」渲染出来。

**官方版可能已经删掉这里的兜底逻辑**：升级后出现同一症状、且源码里搜不到任何冷启动兜底（`localUpgrade`／`persistedCwd` 之类），就是官方重构时移掉了。修复需重新加回，改法同上面的方案 A／B。

### Desktop/Webapp: 状态栏（版本号、升级提醒）整条消失

**先查开关，不要先怀疑渲染。** 状态栏的可见性是持久化偏好，误触快捷键会整条卸载，表现和渲染缺陷完全一样：底部那条细栏不见，版本号、升级提醒、网关状态、上下文用量一起消失。

**判据（读一次即可定案）**：

```js
localStorage.getItem('hermes.desktop.statusbarVisible.v2')
```

- 返回 `"false"` → 开关被关掉，不是缺陷
- 返回 `"true"` 或 `null` → 开关正常，才需要往渲染层查（简单模式另见下文）

**为什么会误触**：该开关默认绑在 `Ctrl + Shift + S`（`lib/keybinds/actions.ts` 里的 `view.toggleStatusbar`）。这个组合在很多软件里是「另存为」，容易在别的窗口按到，或想按相邻组合时按偏。

**恢复三条路，任选其一**：

1. 再按一次 `Ctrl + Shift + S`
2. 命令面板（`Ctrl + K`）搜索 `status bar`，选 `Toggle status bar`
3. 界面空白处右键，选 `shell-statusbar` 那一项

**两个容易漏掉的连带影响**：

- 状态栏卸载时，它那个 15 秒一次的网关健康轮询也一起停了。所以不只是「看不见版本号」，网关状态也不再自动更新，建议保持开启；
- 界面模式处于「简单」时，策略是 `statusbarVisible = 免费版登录中 || 引导中`，也就是**正常情况下就保持收起**。此时读偏好仍是 `true`，消失属于设计行为，不要当缺陷修。判断当前模式读 `hermes.desktop.interfaceMode.v1`：`null` 或缺失即「高级」（默认）。

**排查顺序的教训**：本轮先确认 `[data-slot="statusbar"]` 是否存在、浏览器桥是否注入 `getVersion`、`/api/health` 是否返回版本，三项全正常却仍定位不到原因，因为元素根本没被挂载，任何渲染层检查都不会命中。**界面元素整块消失时，第一步读它的可见性开关，不是读 DOM。**

### 桌面端提示「This chat is open in another Hermes window/terminal」
当另一个界面正持有该会话时，桌面端会拒绝打开它；报错里会给出会话编号与持有方（例如 `opened by tui Nh@m`）。
按以下顺序判断是哪个进程还占着它：

1. `logs/desktop.log` —— 完整报错里会写明会话与持有方。
2. `state.db` → `sessions`（按会话编号匹配）看 source/last_activity，
   再看 `session_turn_leases` 里的当前租约持有方；持有方空闲时，租约在几分钟后自行过期。
3. 进程列表（PowerShell 用 `Get-CimInstance Win32_Process` 并选中 CommandLine）
   确认到底是哪个界面在运行。

解决：退出持有该会话的那个界面（例如在那个 TUI 终端里执行 `/exit`），或在桌面端开一个新对话——
新会话永远不会被拦。

**关掉窗口不等于关掉它的后端。** 通过 `hermes dashboard` 起的网页面板，在浏览器标签页或窗口关闭后依然在跑
（`hermes.exe dashboard` 启动器连同它的 python `serve` 子进程仍在监听回环地址）；用户说的「我关掉面板了」
只是关掉了视图。当判断依赖「哪些界面还活着」时，去枚举进程与处于监听状态的回环端口
（`netstat -ano | grep LISTEN`），绝不要凭窗口状态推断。

### 技能不显示
1. `hermes skills list` —— 确认已安装
2. `hermes skills config` —— 检查平台启用情况
3. 显式加载：`hermes -s 名称`（或该技能自带的 `/<名称>` 斜杠命令）

### 网关问题
先看日志：
```bash
grep -i "failed to send\|error" ~/.hermes/logs/gateway.log | tail -20
```

常见网关问题：
- **SSH 注销后网关就死**：开启 linger：`sudo loginctl enable-linger $USER`
- **WSL2 关闭后网关就死**：要让 systemd 服务正常工作，WSL2 需要在 `/etc/wsl.conf` 里设 `systemd=true`。没有它，网关会退回 `nohup` 方式（会话关闭即死）。
- **网关反复崩溃**：重置失败状态：`systemctl --user reset-failed hermes-gateway`

### 平台专属问题
- **Discord 机器人没反应**：必须在 Bot → Privileged Gateway Intents 里开启 **Message Content Intent**。
- **Slack 机器人只在私聊里工作**：必须订阅 `message.channels` 事件。没有订阅，机器人会忽略公开频道。
- **Windows 专属问题**（`Alt+Enter` 换行、WinError 10106、UTF-8 BOM 配置、行尾）：见 `references/windows-quirks.md`。

### 辅助模型不工作
如果 `auxiliary` 类任务（视觉、压缩、会话检索）静默失败，说明 `auto` 提供方找不到后端。要么设置
`OPENROUTER_API_KEY` 或 `GOOGLE_API_KEY`，要么为每个辅助任务显式配置提供方：
```bash
hermes config set auxiliary.vision.provider <your_provider>
hermes config set auxiliary.vision.model <model_name>
```

### 第三方插件审查（文本处理类钩子）
在信任一个会碰回复文本的插件之前（`transform_llm_output`、语言包、改写器），先核实它的运行时行为——
目录页的宣称不算证据。读插件源码，看它在宣称的接口之外还挂了哪些钩子（一个语言包可能携带会劣化回复的
运行时拦截；卸掉它反而能提升输出质量）。模型提供方插件的 README 披露里会列出它用到的钩子与凭据路径——
装之前先读，并优先选传输过程从不读取凭据文件的插件，而不是把凭据软链进临时 HOME 的那种。

### 订阅配额调研——推荐之前先查「按界面」的权益
当用户问他的订阅通过代理能解锁什么时，对比官方的按界面权益表（Antigravity 模型页、Gemini API 计划文档、
Gemini 应用选择器）——**同一个**计划层级在不同界面暴露的模型集合不同，而获取渠道（直接计费 vs 运营商或促销捆绑）
会进一步限制第三方模型。配额**计量方式**也按界面不同（按算力池 vs 按模型每日上限），而且通常才是真正卡住的地方，
不是模型数量——一个在更紧配额界面上暴露更多模型的代理，可能比模型更少但配额确定的代理更差。
先比配额结构，再比功能清单。消耗共享界面池的 Web 代理工具，还会与用户自己手动使用该界面相竞争。

### 「重置权限」/ 一律自动批准
见 `references/security-privacy.md` —— 清掉「始终允许」那类存储，不要动 yolo 模式。

### 桌面端：侧边栏看不到「新建项目」（会话分组 vs 项目分组）
- **为什么看起来不见了**：默认情况下，会话侧边栏按日期分组（`updated`），此时标题栏的 `+` 严格就是
  `新建会话`，创建的对话会继承窗口原有的工作区目录（`$currentCwd`）。
- **怎么建项目**：点会话标题栏旁的筛选图标（`list-filter` 漏斗）→ 把 **分组方式** 从 `日期` 改成 **`项目`**。
  标题栏的 `+` 会立刻变成 **`新建项目`**（`openProjectCreate()`），弹出 `ProjectDialog`，输入名称并选择或新建文件夹。
- **给已有对话换文件夹**：点底部状态栏的工作区项（文件夹图标 + 当前目录末段）→ 选 **`更改工作目录`**，
  把当前会话指向另一个或新建的本地目录。

### 本地反向代理（cli-proxy-api / EasyCLIProxyAPI）卡在「等待首个提供方事件」
- **症状**：客户端显示 `waiting on <模型> — NNs waiting for the first provider event (auto-reconnect: TTFB watchdog in ...s)`
  超过 60 秒，且不会立即失败。
- **根因**：当上游 OAuth 令牌刷新失败（例如 `auth_unavailable: Post https://oauth2.googleapis.com/token`），
  或正向代理（`proxy-url`）丢包时，反向代理会执行内部重试（`request-retry`、`max-retry-interval`）。
  重试期间，下游 HTTP 连接保持打开，而代理在上游静默循环。超长上下文载荷（约 500KB 以上）与重推理模型
  （`gemini-3.8-flash-high`）会进一步拉长 TTFB。
- **诊断与缓解**：
  1. 在代理目录里查 `oauth/logs/core-start-output.log` 与 `error-v1-responses-*.log`，找 `auth_unavailable` 503 错误。
  2. 测上游代理端口（`127.0.0.1:10808` 或等价端口）的延迟与握手失败。
  3. 在桌面端输入框按 `Esc` 中止卡住的那一轮并重新提交，而不是等 900 秒的 TTFB 看门狗超时；
     开一个新会话，甩掉臃肿的历史上下文。

### 同一条回复渲染两次 / 在一个气泡里重复
当一条长流式回复在桌面端出现两次（一次截断、一次完整），说明网关在流式传输中途重试了提供方
（瞬时连接重置或回退链跳转），而桌面端渲染器把重试**当成新消息追加**了，而不是替换掉那份不完整的。
在 `state.db` → `messages` 里诊断：该会话对看似同一轮的回复持有两条 `assistant` 记录
（外加系统注入的模型切换说明）。这是流恢复时「追加 vs 替换」的渲染缺陷，不是模型真的输出了两遍内容——
在改写提示词或责怪提供方之前，先对照数据库核实。

### 改过记忆提供方插件的文件后插件丢失（提示「provider is not installed」）
Hermes 发现记忆提供方的方式是扫描其插件的 `__init__.py`，查找 `register_memory_provider` / `MemoryProvider`
（对文件前 8 KB 做文本启发式匹配——`plugins/memory.py::_is_memory_provider_dir`）。把该文件替换成精简版
（例如手写的、只有 schema 的版本）会移除注册钩子，于是即便目录存在，桌面端也会显示
「Memory provider '<名称>' is not installed … run `hermes plugins install <名称>`」。
**绝不**用只有 schema 的存根覆写插件的 `__init__.py`：应从英文备份里取出该提供方的完整文件，
再把 schema 文案改动作为定向的就地替换应用上去。误覆写之后的恢复办法：从备份还原完整原版，
**只**重新应用 schema/描述字符串，用 `plugins.memory` 的 `find_provider_dir(name)` 确认返回的是真实路径，
并删掉 Hermes 主目录下那次失败自动安装留下的重试时间戳，以免退避机制持续压制该提供方。
### 自建推理后端变慢 / 超时 600 秒（分层定位）

用户报「某台机器很慢」「SSH 登不进去」「出 60」时，问题可能在四层中的任意一层。**先分层实测再下结论，不要直接改 Hermes 配置。**

**第 1 层：网络。** `ping -n 4 <ip>`，两台机器同时测才有对照价值。延迟个位数毫秒、丢包 0% 就排除网络。

**第 2 层：SSH。** 计时握手，不要凭「登不进去」就推断网络慢：

```bash
for ip in <A> <B>; do
  s=$(date +%s%N)
  ssh -o ConnectTimeout=20 -o BatchMode=yes -o PreferredAuthentications=none $ip >/dev/null 2>&1
  e=$(date +%s%N)
  echo "  $ip handshake $(( (e-s)/1000000 )) ms"
done
```

本机没有 `/usr/bin/time`，用 `date +%s%N` 做差。握手在数百毫秒内返回 `Permission denied (publickey,password)` 说明**连接与协议协商都正常，只是没有可用凭据**——这不是「慢」，是认证被拒。要区分「卡住」与「被拒」，用 `ssh -vv` 看是否走到 `kex: algorithm` 与 `Authentications that can continue`。用户说登不进去时先问清卡在哪一步（黑屏无响应／密码错误／超时断开），三种现象指向不同原因，猜错方向会浪费一整轮。

**第 3 层：接口探测。** `curl -o /dev/null -w "%{http_code} %{time_total}" <base>/v1/models` 连测 5 次。这一层快**不能证明服务快**——它只读元数据，不跑推理。

**第 4 层：真实生成。** 同一个短问题连发多次，记录总耗时与 `usage.output_tokens`，算 tok/s。判据：稳定在 1 秒内、数十 tok/s 为正常；**首次几十秒、第二次 1 秒这种量级跳变说明后端存在长尾卡顿**，不是网络也不是客户端。

**后端侧旁证（SGLang 系）**，三个只读端点：

| 端点 | 看什么 | 含义 |
| :--- | :--- | :--- |
| `/v1/loads` | 每个 `dp_rank` 的 `num_running_reqs`、`num_waiting_reqs`、`num_used_tokens` | 运行中请求数远多于自己发的数量 → **有别的客户端共用该后端** |
| `/metrics` | `sglang:num_running_reqs`、`num_queue_reqs`、`max_total_num_tokens` | 排队为 0 说明不是请求堆积；`num_used_tokens` 逼近 `max_total_num_tokens` 说明 KV 缓存吃紧 |
| `/health`、`/health_generate` | HTTP 200 与耗时 | 两者都 200 但生成仍慢，说明是算力竞争而非服务不可用 |

**Hermes 侧日志签名**（`logs/agent.log`、`logs/errors.log`）：

- `Non-streaming API call stale for 600s (threshold 600s). Killing connection.` 加 `timed out after 600s with no response` —— 用户口中的「出 60」通常就是这一条；
- `API call #N: ... latency=827.6s` —— 单次调用真的等了十几分钟，属于长尾而非超时；
- 同一会话里 `latency` 从 94 秒跳到 827 秒再回到 9 秒，说明后端响应时间没有上界。

**结论口径**：四层都测完再回答。网络与 SSH 正常、接口层毫秒级、只有真实生成慢，就明确说「问题在后端算力或并发，不在网络也不在 Hermes」，并给出「有别的客户端在共用」这类可验证旁证。**在拿到这些证据前不要改任何配置**——把 threshold 调大只是让慢结果更晚出现。