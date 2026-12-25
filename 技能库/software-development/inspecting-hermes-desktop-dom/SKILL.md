---
name: inspecting-hermes-desktop-dom
description: "用于通过 CDP 读取 Hermes 桌面端实时 DOM 与 CSS 时。"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [desktop, electron, cdp, dom, ui-verification, self-inspection]
    related_skills: [node-inspect-debugger, systematic-debugging, dogfood]
---

# 检查 Hermes 桌面端的实时 DOM

## 概述

当你正在开发 `apps/desktop`，而用户运行的正是同一个应用（`hgui` / `pnpm run dev`）时，你可以直接读取用户眼前那个窗口的**实时渲染 DOM**——计算后的样式、几何信息、究竟是哪条 CSS 规则最终生效、控制台输出——而不必从 `.tsx` 去推断并推断出错。

开发服务器运行时会在 `127.0.0.1:9222` 上自动开启 Chrome DevTools Protocol 端口。渲染进程就是一个 Chromium 页面，因此 DevTools 能读到的一切，脚本也能读到。

**这不能替代用眼睛去看。** CDP 回答的是*事实性*问题（“计算后的 padding 是多少”、“这个元素渲染出来了吗”、“哪个选择器命中”）。它无法告诉你结果好不好看。色彩配比、间距手感，以及“这是不是很丑”，仍然需要用户的眼睛或一张截图。用 CDP 回答事实，把审美交给用户。

## 何时使用

- 验证某项 UI 改动在运行中的应用里确实生效
- “这个元素为什么还是 X？”——在动手改任何东西之前找出最终生效的规则
- 为即将改动的组件定位一个稳定的选择器
- 查看某个设计令牌在真实节点上的计算值
- 读取用户提到但复制不出来的渲染进程控制台报错

**不要用于：** 性能剖析或堆内存分析（见 `node-inspect-debugger`、`debugging-hermes-desktop`），或任何真正的问题是“看起来对不对”的场景。

## 端口

任何一次开发服务器运行都会在 `127.0.0.1:9222` 上开启该端口。仅在两种情况下关闭（`apps/desktop/electron/dev-cdp.ts`）：

- **打包构建**——始终关闭，且没有任何环境变量可覆盖；
- **没有 `HERMES_DESKTOP_DEV_SERVER`**——以未打包的 `electron .` 面对 `dist/` 运行，正是打包应用做冒烟测试的方式，因此其行为与打包应用一致。

`HERMES_DESKTOP_CDP_PORT` 可移动端口（`=9333`）或将其禁用（`=off`）。

在做任何其他事之前先检查：

```bash
curl -s --max-time 3 http://127.0.0.1:${HERMES_DESKTOP_CDP_PORT:-9222}/json/version
```

返回为空即表示没有端口。不要默默猜测其他端口。

**绝不要为了拿到端口而重启用户的应用。** 那会毁掉他们的会话与状态。请改为启动你自己的隔离实例（见下文）。

## 读取 DOM

`apps/desktop/scripts/eval.mjs` 是一行式的入口：

```bash
cd apps/desktop
node scripts/eval.mjs "document.querySelectorAll('[data-slot]').length"
```

多步骤工作请使用共享客户端——它具备目标发现与支持 promise 的求值：

```js
import { CDP, SELECTORS } from './scripts/perf/lib/cdp.mjs'

const cdp = await CDP.connect({ port: 9222, match: '5174' })
const out = await cdp.eval(`JSON.stringify({
  radius: getComputedStyle(document.documentElement).getPropertyValue('--radius-scalar').trim(),
  composer: !!document.querySelector('[data-slot="composer-rich-input"]')
})`)
cdp.close()
```

`scripts/perf/lib/cdp.mjs` 中的 `SELECTORS` 保存了稳定的 `data-slot` 挂钩（输入区、线程视口、助手消息、轮次对、配置栏）。优先使用它们，而不是自己造一个 `querySelector`——组件迁移时它们会作为整体一起更新。

## 它最擅长的提问：哪条规则生效了？

因为某个样式“没生效”就去改每一个调用点，是典型的浪费。先读真实节点：

```js
const el = document.querySelector('[data-slot="aui_assistant-message-root"] a')
JSON.stringify({
  ownClasses: el.className,
  weight: getComputedStyle(el).fontWeight,
  parents: (() => {
    const out = []
    let n = el
    while ((n = n.parentElement) && out.length < 6) out.push(n.className)
    return out
  })()
})
```

若该节点自身不携带任何类名，则该取值是**继承**而来的——翻遍调用点也没用，你需要的是祖先规则。插件样式表（例如 `@tailwindcss/typography` 的 `prose a { font-weight: 500 }`）常常压过工具类；应在共享类上覆写，而不是在每一处用法上覆写。

## 你自己的隔离实例

当没有可用端口，或你绝不能打扰用户的窗口时：

```bash
cd apps/desktop
HERMES_HOME=$HOME/.hermes/cache/scratch/cdp-probe-home \
HERMES_DESKTOP_DEV_SERVER=http://127.0.0.1:5174 \
HERMES_DESKTOP_CDP_PORT=9333 \
  pnpm exec electron . --user-data-dir=$HOME/.hermes/cache/scratch/cdp-probe-userdata
```

独立的 `--user-data-dir` 可避开 Electron 的单实例锁，因此不会与正在运行的 `hgui` 冲突；独立的 `HERMES_HOME` 则让它远离真实会话。出于同样原因，请选一个 9222 之外的端口。在后台运行它，用完后杀掉。

若你还想同时要性能测试架，`pnpm run perf:serve` 会做同样的事，并预先内置一个临时的 `HERMES_HOME`。

## 常见陷阱

- **绝不要为了“腾出”什么而杀掉用户的开发服务器或应用。** 在服务中途杀进程会摧毁 Chromium 的套接字池，随后出现的 `ERR_NETWORK_CHANGED` 会被归咎于你刚改的东西。
- **一次性的 `HERMES_HOME` 没有后端。** 应用会为 `hermes:api` 记录 `ECONNREFUSED`，并可能自行退出。渲染进程仍会挂载、DOM 仍可读取——请及时读取，不要把自行退出的探测实例误判为端口损坏。Chromium 绑定成功时会记录 `DevTools listening on ws://127.0.0.1:<port>/…`；这一行就是端口已打开的凭据。
- **要轮询，不要只探测一次。** 刚启动的应用需要一两秒端口才会应答。
- **绝不要倾倒整个 DOM。** 桌面端会渲染数百个节点，`outerHTML` 会把你的上下文淹没。请在求值表达式中就把结果投影成一个小的 JSON 对象。
- **给 `CDP.connect` 传 `match`。** 否则你可能挂到宠物浮层、快速输入窗口或某个 devtools 目标上，而不是主窗口。
- **`cdp.eval` 直接返回取值；裸用 `Runtime.evaluate` 会多套一层**（`.result.result.value`）。请使用封装好的方法。
- **在本仓库中，`vite dev` 下 `import.meta.env.DEV` 为 `true`。** `apps/desktop/scripts/profile-typing-lag.md` 中声称相反的说明已经过时。
