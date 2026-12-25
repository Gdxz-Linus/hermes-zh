---
name: node-inspect-debugger
description: "用于通过 --inspect 与 Chrome DevTools 协议命令行调试 Node.js 程序时。"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [debugging, nodejs, node-inspect, cdp, breakpoints, ui-tui]
    related_skills: [systematic-debugging, python-debugpy]
---

# Node.js Inspect 调试器

## 概述

当 `console.log` 不够用时，从终端以编程方式驱动 Node 内置的 V8 inspector。你能获得真正的断点、步入/步过/步出、调用栈遍历、局部与闭包作用域转储，以及在暂停帧中求任意表达式。

两个工具，选一个：

- **`node inspect`** —— 内置，无需安装，CLI REPL。最适合快速探查。
- **`ndb` / 通过 `chrome-remote-interface` 使用 CDP** —— 可从 Node/Python 脚本化；当你想自动化大量断点、跨多次运行收集状态，或从智能体循环中以非交互方式调试时最合适。

**优先使用 `node inspect`。** 它总是可用，且 REPL 很快。

## 何时使用

- 某个 Node 测试失败，而你需要查看中间状态
- ui-tui 崩溃或行为异常，而你想在渲染前检查 React/Ink 状态
- tui_gateway 子进程（`_SlashWorker`、PTY 桥接 worker）表现异常
- 你需要检查某个闭包中的值，而不打补丁时 `console.log` 触及不到它
- 性能：接入一个正在运行的进程以捕获 CPU 分析或堆快照

**不要用于：** `console.log` 一分钟内就能解决的事情。断点驱动调试更重；当事半功倍时才用它。

## 快速参考：`node inspect` REPL

在首行暂停启动：

```bash
node inspect path/to/script.js
# or with tsx
node --inspect-brk $(which tsx) path/to/script.ts
```

`debug>` 提示符接受：

| 命令 | 动作 |
|---|---|
| `c` 或 `cont` | 继续 |
| `n` 或 `next` | 步过 |
| `s` 或 `step` | 步入 |
| `o` 或 `out` | 步出 |
| `pause` | 暂停正在运行的代码 |
| `sb('file.js', 42)` | 在 file.js 第 42 行设置断点 |
| `sb(42)` | 在当前文件第 42 行设置断点 |
| `sb('functionName')` | 在函数被调用时中断 |
| `cb('file.js', 42)` | 清除断点 |
| `breakpoints` | 列出所有断点 |
| `bt` | 回溯（调用栈） |
| `list(5)` | 显示当前位置周围 5 行源码 |
| `watch('expr')` | 每次暂停时求值 expr |
| `watchers` | 显示被观察的表达式 |
| `repl` | 进入当前作用域的 REPL（Ctrl+C 退出 REPL） |
| `exec expr` | 求值表达式一次 |
| `restart` | 重启脚本 |
| `kill` | 杀掉脚本 |
| `.exit` | 退出调试器 |

**在 `repl` 子模式中：** 输入任意 JS 表达式，包括访问局部变量与闭包变量。`Ctrl+C` 退回到 `debug>`。

## 接入正在运行的进程

当进程已经在运行（例如长期运行的开发服务器或 TUI 网关）：

```bash
# 1. Send SIGUSR1 to enable the inspector on an existing process
kill -SIGUSR1 <pid>
# Node prints: Debugger listening on ws://127.0.0.1:9229/<uuid>

# 2. Attach the debugger CLI
node inspect -p <pid>
# or by URL
node inspect ws://127.0.0.1:9229/<uuid>
```

要在一开始就带 inspector 启动进程：

```bash
node --inspect script.js           # listen on 127.0.0.1:9229, keep running
node --inspect-brk script.js       # listen AND pause on first line
node --inspect=0.0.0.0:9230 script.js   # custom host:port
```

通过 tsx 使用 TypeScript：

```bash
node --inspect-brk --import tsx script.ts
# or older tsx
node --inspect-brk -r tsx/cjs script.ts
```

## 以编程方式使用 CDP（从终端脚本化）

当你想自动化——设置大量断点、捕获作用域状态、脚本化一个复现——使用 `chrome-remote-interface`：

```bash
npm i -g chrome-remote-interface        # or project-local
# Start your target:
node --inspect-brk=9229 target.js &
```

驱动脚本（保存为 `~/.hermes/cache/scratch/cdp-debug.js`）：

```javascript
const CDP = require('chrome-remote-interface');

(async () => {
  const client = await CDP({ port: 9229 });
  const { Debugger, Runtime } = client;

  Debugger.paused(async ({ callFrames, reason }) => {
    const top = callFrames[0];
    console.log(`PAUSED: ${reason} @ ${top.url}:${top.location.lineNumber + 1}`);

    // Walk scopes for locals
    for (const scope of top.scopeChain) {
      if (scope.type === 'local' || scope.type === 'closure') {
        const { result } = await Runtime.getProperties({
          objectId: scope.object.objectId,
          ownProperties: true,
        });
        for (const p of result) {
          console.log(`  ${scope.type}.${p.name} =`, p.value?.value ?? p.value?.description);
        }
      }
    }

    // Evaluate an expression in the paused frame
    const { result } = await Debugger.evaluateOnCallFrame({
      callFrameId: top.callFrameId,
      expression: 'typeof state !== "undefined" ? JSON.stringify(state) : "n/a"',
    });
    console.log('state =', result.value ?? result.description);

    await Debugger.resume();
  });

  await Runtime.enable();
  await Debugger.enable();

  // Set a breakpoint by URL regex + line
  await Debugger.setBreakpointByUrl({
    urlRegex: '.*app\\.tsx$',
    lineNumber: 119,       // 0-indexed
    columnNumber: 0,
  });

  await Runtime.runIfWaitingForDebugger();
})();
```

运行它：

```bash
node ~/.hermes/cache/scratch/cdp-debug.js
```

Hermes 相关说明：`chrome-remote-interface` 并不在 `ui-tui/package.json` 中。如果你不想弄脏项目，把它安装到一个一次性位置：

```bash
mkdir -p ~/.hermes/cache/scratch/cdp-tools && cd ~/.hermes/cache/scratch/cdp-tools && npm i chrome-remote-interface
NODE_PATH=~/.hermes/cache/scratch/cdp-tools/node_modules node ~/.hermes/cache/scratch/cdp-debug.js
```

## 调试 Hermes ui-tui

该 TUI 由 Ink + tsx 构建。两种常见情形：

### 在开发模式下调试单个 Ink 组件

`ui-tui/package.json` 中有 `pnpm run dev`（tsx --watch）。通过直接运行 tsx 来添加 `--inspect-brk`：

```bash
cd <hermes-agent-repo>/ui-tui
pnpm run build   # produce dist/ once so transpile isn't needed on first load
node --inspect-brk dist/entry.js
# In another terminal:
node inspect -p <node pid>
```

然后在 `debug>` 中：

```
sb('dist/app.js', 220)     # or wherever the suspect render is
cont
```

当它暂停时，`repl` → 检查 `props`、状态引用、`useInput` 处理函数的值等。

### 调试运行中的 `hermes --tui`

该 TUI 由 Python CLI 派生 Node 进程。最省事的路径：

```bash
# 1. Launch TUI
hermes --tui &
TUI_PID=$(pgrep -f 'ui-tui/dist/entry' | head -1)

# 2. Enable inspector on that Node PID
kill -SIGUSR1 "$TUI_PID"

# 3. Find the WS URL
curl -s http://127.0.0.1:9229/json/list | jq -r '.[0].webSocketDebuggerUrl'

# 4. Attach
node inspect ws://127.0.0.1:9229/<uuid>
```

与 TUI 交互（在其窗口中输入）会继续推进执行；你的调试器可以在任意 `sb(...)` 处暂停它。

### 调试 `_SlashWorker` / PTY 子进程

那些是 Python，不是 Node —— 对它们使用 `python-debugpy` 技能。只有 Node 部分（Ink UI、tui_gateway 客户端、`ui-tui/` 下由 tsx 运行的测试）才使用本技能。

## 在调试器下运行 Vitest 测试

```bash
cd <hermes-agent-repo>/ui-tui
# Run a single test file paused on entry
node --inspect-brk ./node_modules/vitest/vitest.mjs run --no-file-parallelism src/app/foo.test.tsx
```

在另一个终端：`node inspect -p <pid>`，然后 `sb('src/app/foo.tsx', 42)`、`cont`。

使用 `--no-file-parallelism`（vitest）或 `--runInBand`（jest），使只有一个 worker 存在——调试一个进程池很痛苦。

## 堆快照与 CPU 分析（非交互式）

在上面的 CDP 驱动中，把 Debugger 换成 `HeapProfiler` / `Profiler`：

```javascript
// CPU profile for 5 seconds
await client.Profiler.enable();
await client.Profiler.start();
await new Promise(r => setTimeout(r, 5000));
const { profile } = await client.Profiler.stop();
require('fs').writeFileSync('~/.hermes/cache/scratch/cpu.cpuprofile', JSON.stringify(profile));
// Open ~/.hermes/cache/scratch/cpu.cpuprofile in Chrome DevTools → Performance tab
```

```javascript
// Heap snapshot
await client.HeapProfiler.enable();
const chunks = [];
client.HeapProfiler.addHeapSnapshotChunk(({ chunk }) => chunks.push(chunk));
await client.HeapProfiler.takeHeapSnapshot({ reportProgress: false });
require('fs').writeFileSync('~/.hermes/cache/scratch/heap.heapsnapshot', chunks.join(''));
```

## 常见陷阱

1. **TS 源码中的行号不对。** 断点命中的是编译产出的 JS，而不是 `.ts`。要么（a）在构建出的 `dist/*.js` 中下断点，要么（b）启用 sourcemap（`node --enable-source-maps`）并使用 `sb('src/app.tsx', N)`——但仅限会跟随 sourcemap 的 CDP 客户端。`node inspect` CLI 不会。

2. **`--inspect` 与 `--inspect-brk`。** `--inspect` 会启动 inspector 但不暂停；如果你接入得太晚，脚本会抢在你的第一个断点之前跑过去。当需要在任何代码运行之前设置断点时，使用 `--inspect-brk`。

3. **端口冲突。** 默认是 `9229`。如果有多个 Node 进程都在被 inspect，就传入 `--inspect=0`（随机端口），并从 `/json/list` 读取实际 URL：
   ```bash
   curl -s http://127.0.0.1:9229/json/list   # lists all inspectable targets on the host
   ```

4. **子进程。** 父进程上的 `--inspect` 不会 inspect 它的子进程。使用 `NODE_OPTIONS='--inspect-brk' node parent.js` 把它传播到每个子进程；注意它们都需要唯一的端口（继承 `NODE_OPTIONS='--inspect'` 时 Node 会自动递增端口）。

5. **后台终止。** 如果目标处于暂停状态时你用 `Ctrl+C` 退出 `node inspect`，目标会保持在暂停状态。要么先 `cont`，要么显式 `kill` 目标。

6. **通过智能体终端运行 `node inspect`。** 它是对 PTY 友好的 REPL。在 Hermes 中，用 `terminal(pty=true)` 或 `background=true` + `process(action='submit', data='...')` 启动它。非 PTY 的前台模式对一次性命令有效，但对交互式单步执行无效。

7. **安全。** `--inspect=0.0.0.0:9229` 暴露任意代码执行能力。除非你有隔离网络，否则始终绑定到 `127.0.0.1`（默认值）。

## 核验清单

搭建好调试会话之后，核验：

- [ ] `curl -s http://127.0.0.1:9229/json/list` 返回的正是你预期的那个目标
- [ ] 第一个断点确实命中（如果没命中，你很可能漏了 `--inspect-brk`，或在执行完成之后才接入）
- [ ] 暂停时的源码清单显示的是正确的文件（不匹配 = sourcemap 问题，见陷阱 1）
- [ ] `exec process.pid` 在 `repl` 中返回的正是你打算接入的那个 PID

## 一次性配方

**“为什么这个变量在第 X 行是 undefined？”**
```bash
node --inspect-brk script.js &
node inspect -p $!
# debug>
sb('script.js', X)
cont
# paused. Now:
repl
> myVariable
> Object.keys(this)
```

**“进入这个函数的调用路径是什么？”**
```
debug> sb('suspectFn')
debug> cont
# paused on entry
debug> bt
```

**“这条异步链卡住了——卡在哪？”**
```
# Start with --inspect (no -brk), let it run to the hang, then:
debug> pause
debug> bt
# Now you see the stuck frame
```
