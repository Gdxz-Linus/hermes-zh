# Windows 专用怪癖（Windows-Specific Quirks）

Hermes 在 Windows 上原生运行（PowerShell、cmd、Windows Terminal、git-bash mintty、
VS Code 集成终端）。大部分功能都能直接工作，但 Win32 与 POSIX 之间的少数差异
曾经让我们踩坑——遇到新的差异时请记录在这里，这样下一个人（或下一个会话）就
不必从头重新发现。

### 输入 / 按键绑定（Input / Keybindings）

**Alt+Enter 不会插入换行**——Windows Terminal（以及 mintty）会在 prompt_toolkit
看到它之前将其截获用于全屏。请改用 **Ctrl+Enter**（CLI 在 Windows 上把它绑定
到换行；原始的 Ctrl+J 也能达到同样效果，且无副作用）。要检查终端如何报告按键，
请在仓库根目录运行 `python scripts/keystroke_diagnostic.py`。

### 配置 / 文件（Config / Files）

**首次运行时出现 HTTP 400 “No models provided”**——`config.yaml` 保存时带了
UTF-8 BOM（记事本会这样做）。请重新保存为不带 BOM 的 UTF-8；
`hermes config edit` 会正确写入。

**包含非 ASCII 内容的批处理文件（.cmd/.bat）无法通过选择编码来修复——应改为让
内容为纯 ASCII。** cmd.exe 会使用从父控制台继承的代码页解析批处理文件（中文
桌面上的 ACP 936，MSYS 启动的链条中为 65001），因此**相同的字节**在一个启动器
中解析正确，在另一个中却会损坏：UTF-8 编码的中文路径在 936 下会失败并提示
“系统找不到指定的路径”，GBK 编码的路径在 65001 下也会以同样方式失败。chcp
无法切换解析行为，也没有单一编码能同时覆盖两者。唯一稳健的形态是文件中不含
任何 >= 0x80 的字节。当 Python 路径本身包含用户名时，要把它从文件中移出：使用
相对于启动器自身目录的 `%~dp0..\tools\...` 定位 Python，并把很长的 base64
引导代码移到配套的 `.py` 文件（Python 按 UTF-8 读取它，与代码页无关）。按字节
验证 .cmd 是纯 ASCII（`all(b < 128 for b in data)`）——这样在任何代码页下的
正确性就是数学上的，而不是经验上的。用 utf-8 读回配套 / 引导内容；只有带引号的
字面路径才需要 mbcs。`.bat` 与 `.cmd` 完全遵循这里的每一条规则——在规则和门禁
中把这两个扩展名视为同一类。

**cmd.exe 的长行限制因行形态而异——重构前先验证。**
一条约 9300 字节、不含 `%VAR%` 的字面批处理行可以正常解析，但同样长度、内容
需要 `%VAR%` 展开的行，或 `cmd /c` 命令行，会触及约 8191 字符的限制并提示
“The input line is too long”——展开会在替换后重新检查长度。另外，echo 形态的
行中带引号内容超过 8191 字符会让 cmd 直接崩溃（rc=0xC0000409，无错误消息）。
这两类都是静默失败；不要因为假设“更短的行更安全”，就把一条原本可用的长启动器
行改写为经由环境变量路由——正是展开导致它失败；把长载荷移入配套脚本文件可以
同时避开这两个限制。

**PowerShell 脚本编码与调用。** Windows PowerShell 5.1 会按系统 ANSI 代码页
读取**不带** BOM 的 .ps1——其中的 UTF-8 中文会变成乱码（路径找不到、输出乱码）。
始终把生成的 .ps1 文件写为带 BOM 的 UTF-8（显式声明，5.1 和 7 都会遵守）。
从程序中调用 PowerShell 时，绝不要拼接 `-Command` 字符串：外层命令行会剥掉
一层引号并在字符串中间拆分脚本。请使用带 `param()` 块的 `-File script.ps1`
（中文参数可无损传递），或在必须动态构建脚本时使用 `-EncodedCommand`
（UTF-16LE base64）。从 bash 工具调用时，双引号包裹的 `-Command` 载荷还会在
PowerShell 看到之前被 bash 自身展开 `$_`/`$var`——应把脚本写入临时 .ps1，并用
`-File` 运行。
在双引号字符串中，反引号是唯一的转义符
`` `$ ``）；包含字面 `$` 或 `&` 的文本应放在单引号中。

**PowerShell 5.1/7 双目标脚本：仅 7 支持的运算符在 5.1 上是语法错误。**
`&&`、`||`、`??`、`??=`、三元运算符 `? :` 和 null 条件运算符 `?.` 都是在
PowerShell 7 中加入的——5.1 在解析时就拒绝它们（已验证：`if (1 && 1)` 在
pwsh 7 上运行，在 powershell.exe 上报错“&& is not a valid statement separator
in this version”）。声称兼容 5.1 和 7 的脚本必须改用
`if ($LASTEXITCODE -eq 0)` 或独立语句进行串联。相关的 5.1 陷阱：使用
`-and`/`-or`/`-not` 时，每个 cmdlet 调用都需要自己的括号——
`if ((Test-Path a) -and (Test-Path b))`；不加括号的形式会把运算符当作裸参数
传入——而且这**不是**仅限 5.1 的差异：它在 pwsh 7 上也会报错，因此绝不要宣称
不加括号的写法对 7 安全。保持脚本**内容**为纯 ASCII（状态标记用 `[OK]`/`[X]`，
而不是 ✓/✗/表情符号）：即使带 BOM，非 ASCII 控制台输出也会在不同代码页下
乱码。绝不要在前面加上 `chcp 65001` 作为“编码修复”——chcp 改变的是控制台
输出代码页，而不是解析器的代码页，因此它治不了任何问题，还会掩盖真正的编码
决策。这对 .cmd 文件同样成立（chcp 无法改变批处理解析代码页）；它出现在生成
的启动器中，说明编码方案已经走错了方向。

**程序调用 PowerShell 时优先使用 pwsh.exe 而非 powershell.exe，并进行严格的
文件检查。** 先探测 PATH，再探测标准安装目录；WinGet/MSIX 安装会把 `pwsh.exe`
暴露为 0 字节的应用执行别名，严格的 `stat().is_file()` 检查会拒绝它——过于
严格的检查会静默把调用方降级到 5.1，并重新暴露脚本原本规避的所有 5.1 专属
差异。调用时，始终在**调用方**的命令行上传入 `-File` 以及
`-ExecutionPolicy Bypass`（默认 Restricted 策略下，脚本内部的 Bypass 会被
忽略）。

**双 BOM 会让整个脚本在 5.1 和 7.x 上都失败。** 如果 .ps1 的内容已经以
`\ufeff` 开头，**并且**通过会添加 BOM 的编解码器写入，落地后会变成
`EF BBBF EF BBBF`；PowerShell 随后会为第一行报告
`?Write-Host: CommandNotFound`（多余的 BOM 字节成了命令 token 的前缀）。
恰好一个 BOM 才是合法的——写入后检查前 3 个字节是否为单个 `EF BBBF`。
写入门禁应拒绝任何带多个前导 BOM 字符的 .ps1（已验证的确定性规则），而不带
BOM 的纯 ASCII 内容仍然合法。

### `execute_code` / 沙箱（Sandbox）

**沙箱子进程出现 WinError 10106**——它无法创建 `AF_INET` 套接字。根本原因
通常是 Hermes 的环境清理器丢弃了 `SYSTEMROOT`/`WINDIR`/`COMSPEC`（Python 的
`socket` 需要 `SYSTEMROOT` 来找到 `mswsock.dll`），而不是 Winsock LSP 损坏。
`tools/code_execution_env.py` 中的 `_WINDOWS_ESSENTIAL_ENV_VARS` 允许列表已
覆盖这一点；如果仍然遇到，请在 `execute_code` 块中打印 `os.environ`，确认
`SYSTEMROOT` 已设置。

### 在 Windows 上测试（Testing on Windows）

先用 PM 准备检出。用它自带的 Python 3.14，在一个全新的路径下构建独立的测试环境：

```powershell
python -m pm.build_env --source . --out .venv --group dev --group test
```

输出目录必须尚不存在。重新生成之前，先停掉它的进程，并且只删掉那个一次性环境。
不要把依赖装进应用载荷里，也不要改动已选定的依赖代次。

通过 Git Bash 运行标准测试脚本：

```bash
scripts/run_tests.sh tests/foo/test_bar.py -v --tb=short
```

### 路径 / 文件系统（Path / Filesystem）

**Windows 上的网络代理探测——Python urllib 会静默读取注册表代理。**
`urllib.request.getproxies()` 返回 WinINET 设置（ProxyEnable/ProxyServer），
因此未显式指定 ProxyHandler 构建的 opener 测试的是**代理**路径，而不是直连。
当直连结论很重要时（例如“不使用代理构建”），强制使用
`build_opener(ProxyHandler({}))` 重新测试——默认 opener 返回 200 是代理结果，
不是直连结果。此网络中 GitHub 直连 HTTPS 被阻断（WinError 10054）；只有系统
代理能访问它。读取代理的行为因工具而异：Python/pip 读取注册表和环境变量，git
读取自己的 `http.proxy` 配置，npm/@electron-get 只读取环境变量或 npmrc——在
得出一个共享网络事实之前，要分别测试每个使用方。

**通过代理下载大文件会在中途停滞——应改用国内镜像，而不是重试。**
`@electron/get` 和 electron-builder 会从 GitHub 拉取大型二进制文件；经系统
代理时，它们会在任意百分比处中断下载并报 `TypeError: terminated`（undici fetch
中止）。经同一路径重试只会重复失败。设置
`ELECTRON_MIRROR=https://npmmirror.com/mirrors/electron/` 和
`ELECTRON_BUILDER_BINARIES_MIRROR=https://npmmirror.com/mirrors/electron-builder-binaries/`
——两者都已验证可直连（无代理），快速且稳定。下载完成的运行时 zip（约 132MB）
会留在 `%LOCALAPPDATA%\electron\Cache\<hash>\`，重试时不会重新下载；要通过
大小验证，而不是只看目录是否存在。electron-builder 还会写入
`apps/desktop/.staging-<pid>-<ts>` 临时目录，最后才把输出落到 `release/`——
构建中途的空 staging 目录不是失败。

**正斜杠几乎在任何地方都可用。** `C:/Users/...` 被每个 Hermes 工具和大多数
Windows API 接受。在代码和日志中优先使用正斜杠——可避免在 bash 中转义反斜杠。

**结束 Windows 进程树。** `taskkill /PID <pid> /T /F` 会遍历整棵树；单进程
终止（`TerminateProcess`、pywinpty 的 `terminate()`）不会传播到后代——仪表盘
的 PTY 关闭最初会让 node TUI 的整个子树（tui_gateway → agent kernels）成为
孤儿，因为 pywinpty 只向附加到 ConPTY 的进程发信号。当生成的进程树必须一起
结束时（PTY 关闭、关停清理），先运行 `taskkill /PID <root> /T /F`，再执行
任何优雅终止回退。你正在修补的地方已经有优雅路径——`web_server.py` 的
lifespan 在关停时调用 `PTY_REGISTRY.close_all()`；如果孤儿仍然存活，问题出在
桥接层的关闭（单进程终止），而不是缺少 lifespan 钩子。

**启动钩子的环境加载时机。** `$HERMES_HOME/.env` 在 `hermes_cli/main.py`
模块导入时（`load_hermes_dotenv()`）读取，而不是在子命令运行时。任何必须影响
**本次**启动环境变量的钩子（代理探测、凭据刷新）都必须插入到该调用之前的
模块级；`cmd_<subcommand>` 中的代码在环境已读取之后才运行——对当前进程来说
太晚了。活性探测要使用真实协议握手（TCP 连接对半坏的监听器也会成功）。

**工具显示的目录名可能已被脱敏，而非字面名称。** 某些终端会把路径输出中
类似日期的数字串遮蔽为 `****`。绝不要把终端输出中被脱敏的名称复制到命令中；
应通过 Python 获取真实名称（`os.listdir` + `ascii(name)`）——被脱敏的路径会
静默解析失败，而失败看起来像引号问题。

**非提权 Explorer 双击与提权 shell：提升的令牌会使你自己的验证失效。**
Windows 上的 Hermes 会话宿主本身可能以提权方式运行——在测试任何面向用户的
操作（双击快捷方式、开始菜单启动）之前，先检查
`([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole('Administrators')`；
如果为真，你的“它能工作”并不能证明用户非提权双击也能工作，后者运行在过滤
令牌下（UAC 已剥离 Administrators 组）。把决定性测试交给用户在**非**管理员
窗口中完成（普通 `cmd`/PowerShell，不要右键“以管理员身份运行”），命令要
匹配其 shell 语法（PowerShell 需要调用运算符：`& "C:\path\exe.exe" args`——
带引号的 exe 路径后面直接跟裸参数在那里会报 ParserError），并让用户把错误
文本粘贴回来。如果双击失败且 Application 事件日志中**没有任何**条目，说明
进程从未被创建（shell 层拒绝），而不是崩溃——不要为此追查崩溃诊断。如果用户
的手动测试显示，在普通 shell 中带 UAC 提示可以正常启动该 exe，那么程序本身
没有问题：失败仅针对 Explorer 双击路径，有效的修复是把提权**写入**快捷方式
（设置 .lnk 的 LinkFlags bit13，“RunAsAdmin”——用 Python 修补偏移 20 处的
4 个字节），使双击经过 UAC 确认；不要在缺乏证据的情况下不断寻找安全软件来
背锅。指向 .cmd 的 .lnk 会隐藏“兼容性”选项卡（没有“以管理员身份运行”复选
框），双击可能静默失败——请把快捷方式重新指向具有相同参数的 .exe；两种目标
形态最终都会解析到同一条启动链，因此优先使用 exe 目标。

### 本地订阅代理服务（Local subscription-proxy services，EasyCLIProxyAPI / AIStudio2API / web2api 系列）

这些工具会把消费者订阅账户（Antigravity、AI Studio、Gemini 应用）转换为本地
OpenAI/Responses 兼容端点。将其接入 Hermes 的方式是配置一个
`providers.<name>` 条目，其中 `api` = 本地 URL，`api_mode` 匹配受支持的端点
——在选择 api_mode **之前**先用 curl 验证端点存在（存在 `/v1/responses` →
`codex_responses` 可用；传输层名称含有“codex”，但说的是标准 OpenAI Responses
线路，因此适用于任何 /v1/responses 端点，而不只是 OpenAI）。通过
`hermes chat -q "..." --provider <name> --model <id>` 用真实补全做端到端测试；
`providers.<name>.models` 允许列表只有与 `discover_models: false` 一起设置才
生效——启用发现（默认）时，选择器会实时探测端点的 /v1/models 并覆盖允许列表。

**模型列表因上游渠道而异——要检查该渠道自己的权益表，而不是套餐。**
同一个订阅通过不同界面暴露不同的模型集（Antigravity CLI、AI Studio
Playground、AI Studio Build、Gemini 应用）：在一个界面上被锁定为更高层级的
模型，在另一个界面上可能已包含；权益也因订阅**获取渠道**而异（直接计费 vs
运营商 / 促销捆绑的促销层级——后者通常排除第三方前沿模型）。在承诺某个模型
可通过代理使用之前，请检查该渠道的官方模型页面和获取渠道条款；不要从一个
界面的选择器推断。

**配额模型因界面而异，并且是真正的约束——模型数量 ≠ 可用容量。**
Web 应用界面使用基于计算量的计量（每 5 小时刷新，直到触及每周上限；成本随
模型层级 / 功能 / 提示词大小变化；没有官方次数），强模型可能在一个窗口内几次
请求后就耗尽，而且该池与用户手动使用该界面**共享**——自动化消费者会与用户
自己的聊天竞争。AI Studio 已改为按模型每日上限（每日重置；用户报告长期方差
很大）。带月度额度的 API 密钥拥有最确定的配额。在通过不同界面暴露相同模型的
代理之间选择时，先比较**配额**结构，而不是功能列表。

**Go/Rust 代理二进制不会读取 Windows 注册表代理——要显式配置。**
双击启动的代理服务继承的环境没有 HTTP(S)_PROXY，会无法解析 DNS / 连接上游
（其日志中出现 `dial tcp: lookup ... no such host`）。修复方法：在其 `.env`
中设置 `PROXY` 环境变量，或使用一个启动器 .bat，从注册表读取
ProxyEnable/ProxyServer 并在执行前导出 HTTP_PROXY/HTTPS_PROXY（启动时读取
注册表的启动器只能一次性“跟随系统代理”；若要在运行期间实时跟随，每约 10 秒
轮询注册表并通过服务自己的管理 API 应用——例如账户级的
`PUT /api/accounts/{id}` 可热切换上游代理而无需重启，已验证；PUT 请求体必须
是完整的账户对象，否则端点会因不可变的 email 字段返回 400
“invalid_account”）。注意同时存在智能体托管的背景进程和用户启动的实例时会
出现重复监视器实例——终止到只剩一个实例（双重写入在功能上无害，但会刷爆服务
日志）。另外：`\b` 正则词边界在 ASCII 字母与 CJK 字符之间不存在（两者在
Python re 中都是 \w）——对于必须匹配紧贴中文文本的英文单词，使用
`(?<![A-Za-z])word(?![A-Za-z])` 而不是 `\bword\b`。双击启动器在服务**已经**
运行时“闪一下就消失”，是新实例绑定端口失败——在诊断 bat 本身之前先检查服务
状态端点；启动器路径中优先使用 `%USERPROFILE%` 而不是
`C:\Users\%USERNAME%`（值相同，但能经受生成 shell 中本地化用户名展开的边界
情况）。

### 工具链快速更新（Rapid toolchain updates，rustup）

`rustup check` 会列出所有已安装工具链的可用更新；`rustup update` 会一次性把
它们应用到 **gnu 和 msvc 两种目标**。更新后，重新运行项目最快的离线构建门禁
（在目标仓库中执行 `cargo check --offline`），确认新编译器接受这些代码——新的
stable 版本可能暴露在上一版本中原本干净的 clippy/check 警告。

### 活动检出中的 git（git in the live checkout）

正在运行的 Hermes 会话无法对自己的活动源码树执行 `git stash`/`checkout`
（智能体的防护会阻止，而且模块版本会在进程中途混杂）。若要对未提交补丁做
基线比较，请通过子进程（execute_code 或普通 python）执行
`git clone --shared <checkout> <scratch>`，然后在克隆中 `git apply --reverse`
补丁文件——克隆会落在干净的 HEAD 基线。比较前后测试运行，以把失败归因于
补丁还是环境。

**Hermes 更新在源码检出上确实会重建桌面应用——而且跨度很大时可能静默跳过
抓取。** 在 git 源码安装中，较新的 `hermes update` 会自动刷新
`apps/desktop/release`（通过 `apps/desktop/dist` 的 mtime 验证）；如果桌面端
检测到“有可用更新”而 CLI 报告“无变化”，通常意味着 CLI 的 git fetch 在传输
中途失败（经代理时 schannel 关闭）并被吞掉——在相信任一界面之前，先强制
`git fetch origin main` 并重新检查 `git rev-list --count HEAD..origin/main`。
跨越数百个提交的更新对本地补丁有很高的冲突风险：运行完整的更新后验证组合
（`hermes --version` 的 +N 格式、对每个本地提交执行
`git merge-base --is-ancestor <patch-sha> HEAD`、`hermes plugins list`、通过
`apps/desktop/dist` 的 mtime 检查桌面重建）。桌面端的“更新”按钮通过
windows-handoff 运行同样的 `hermes update` 流程（停止后端 → 更新 → 重建 →
重启），运行中点击是安全的——它会先自行退出。

**`hermes update` 之后：重新验证本地补丁，不要假设它们幸存。**
更新可能把检出替换为一个上游提交，而它**不是**先前已提交本地补丁的后代
（补丁对象仍然存在，`git cat-file -t <sha>` 能找到它，但
`git merge-base --is-ancestor <sha> HEAD` 为假，未提交的工作树编辑也可能
消失）。每次更新后，逐个机械检查已知本地补丁——在目标文件中 grep 其独特标记
（`mbcs`、`secure_delete`、钩子名称），而不是相信记忆——并从幸存的提交对象
重新应用，进行手动移植与打补丁（旧 diff 的单个 `git apply --3way` 通常会
失败；要在新位置逐文件打补丁）。通过重新运行曾捕获该丢失的功能探测来验证
（例如生成一个启动器并断言其编码），而不只是确认提交对象存在。

**重新应用被剥离的本地补丁是需要用户签核的操作，而不是修复。**
该补丁是用户曾经批准的一次有意更改；把它重新移植到新树中是再次做同一个决定，
因此要带着证据报告丢失（grep 结果为空），并在动文件之前等待批准。功能探测
捕获了丢失，同一类探测必须批准恢复——但两者都不能替代用户的放行。手工编辑
过的已部署产物（例如重写过的 `bin\*.cmd`）**也会**被更新的启动器重铸覆盖；
任何更新之后，都要按预期形态重新检查它们，而不只是检查源码树补丁。

仓库的 `.gitattributes` 会进行规范化。不要让编辑器把已提交的 POSIX 换行文件
自动转换为 CRLF。
