---
name: dogfood
description: "用于对 Web 应用执行探索式 QA 测试时：定位缺陷、采集证据、输出报告。"
version: 1.0.0
author: Teknium (teknium1), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [qa, testing, browser, web, dogfood]
    related_skills: []
---

# Dogfood：Web 应用系统性 QA 测试

## 概述

本技能指导你使用 `browser_exec` 对 Web 应用执行系统性的探索式 QA 测试。你将导航应用、与页面元素交互、采集问题证据，并产出结构化的缺陷报告。

## 前置条件

- 必须启用 `browser` 工具集（`browser_exec`）。`browser_exec` 运行 Python 并预导入辅助函数（`new_tab`、`goto_url`、`wait_for_load`、`page_info`、`js`、`fill_input`、`click_at_xy`、`capture_screenshot`、`cdp`）；浏览器状态在多次调用之间保持，Python 变量不保持。
- 来自用户的目标 URL 与测试范围

## 输入

用户提供：
1. **目标 URL**——测试的入口点
2. **范围**——需要重点关注的区域／功能（或“整站”以执行全面测试）
3. **输出目录**（可选）——用于保存截图与报告的目录（默认：`./dogfood-output`）

## 工作流程

按以下五阶段系统性流程执行：

### 阶段 1：规划

1. 创建输出目录结构：
   ```
   {output_dir}/
   ├── screenshots/       # Evidence screenshots
   └── report.md          # Final report (generated in Phase 5)
   ```
2. 根据用户输入确定测试范围。
3. 通过规划要测试的页面与功能，构建粗略的站点地图：
   - 落地页／首页
   - 导航链接（页头、页脚、侧边栏）
   - 关键用户流程（注册、登录、搜索、结算等）
   - 表单与交互元素
   - 边界情形（空状态、错误页面、404）

### 阶段 2：探索

将每一步的动作合并到一次 `browser_exec` 调用中。针对计划中的每个页面或功能：

1. **在已安装控制台钩子的状态下导航。** 在导航之前于标签页上注册钩子，使页面加载期间抛出的错误也被捕获：
   ```python
   # Open page with console-error capture
   HOOK = """window.__qa_errors = [];
   const _e = console.error;
   console.error = (...a) => { window.__qa_errors.push(a.map(String).join(' ')); _e(...a); };
   addEventListener('error', e => window.__qa_errors.push('uncaught: ' + e.message));
   addEventListener('unhandledrejection', e => window.__qa_errors.push('rejection: ' + String(e.reason)));"""
   new_tab('about:blank')  # first call only: the hook binds to the current tab
   cdp('Page.addScriptToEvaluateOnNewDocument', source=HOOK)
   goto_url("https://example.com/page")
   wait_for_load()
   print(page_info())
   print(js('window.__qa_errors || []'))
   ```
   在任何后续会发生导航的调用开头重新注册该钩子。静默的 JS 错误是高价值发现。

2. **读取页面结构**——列出可见的交互元素及其视口中心坐标（需要角色／名称时使用 `cdp('Accessibility.getFullAXTree')` 并在 Python 中过滤）：
   ```python
   # List interactive elements
   print(js("""(() => [...document.querySelectorAll('a,button,input,select,textarea,[role=button]')]
     .filter(e => e.offsetParent).slice(0, 80).map((e, i) => { const r = e.getBoundingClientRect();
       return {i, tag: e.tagName, text: (e.innerText || e.value || e.getAttribute('aria-label') || '').trim().slice(0, 60),
               id: e.id, name: e.name, x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2)}; }))()"""))
   ```

3. **对页面做视觉评估：** 调用 `capture_screenshot()`，检查附加的图像是否存在布局问题、破损元素或无障碍问题。若你的模型无法查看图像，将打印出的路径传给 `vision_analyze`。

4. **系统性地测试交互元素：**
   - 点击按钮与链接：`js("document.querySelector('#submit').click()")`，或使用第 2 步取得的中心坐标调用 `click_at_xy(x, y)`
   - 填写表单：`fill_input('input[name=email]', 'test input')`
   - 测试键盘导航：`cdp('Input.dispatchKeyEvent', type='keyDown', key='Tab', code='Tab', windowsVirtualKeyCode=9)`，随后发送匹配的 `keyUp`，再用 `js('document.activeElement.outerHTML.slice(0, 200)')` 确认焦点落点；`key='Enter'`、`code='Enter'`、`windowsVirtualKeyCode=13` 同理
   - 滚动内容：`js('window.scrollBy(0, 800)')`
   - 后退：`js('history.back()')`，随后 `wait_for_load()`
   - 用无效输入测试表单校验
   - 测试空提交

5. **每次交互之后**，在同一次调用中检查：
   - 控制台错误：`print(js('window.__qa_errors || []'))`
   - 视觉变化：`capture_screenshot()` 并与前一张对比
   - 预期行为与实际行为（`page_info()`，或用 `js()` 读取相关元素）

### 阶段 3：采集证据

对发现的每个问题：

1. **截图**以展示该问题：`capture_screenshot()` 会打印保存路径。将其复制到 `{output_dir}/screenshots/` 下并赋予描述性名称（例如 `issue-03-broken-login.png`）——报告中你将引用该文件。

2. **记录细节**：
   - 问题出现的 URL
   - 复现步骤
   - 预期行为
   - 实际行为
   - 控制台错误（若有）
   - 截图路径

3. **对问题分类**，使用问题分类法（见 `references/issue-taxonomy.md`）：
   - 严重程度：Critical / High / Medium / Low
   - 类别：Functional / Visual / Accessibility / Console / UX / Content

### 阶段 4：归类

1. 复查所有已采集的问题。
2. 去重——合并同一缺陷在不同位置表现出的问题。
3. 为每个问题确定最终的严重程度与类别。
4. 按严重程度排序（Critical 优先，其后 High、Medium、Low）。
5. 按严重程度与类别统计问题数量，用于执行摘要。

### 阶段 5：报告

使用 `templates/dogfood-report-template.md` 处的模板生成最终报告。

报告必须包含：
1. **执行摘要**：问题总数、按严重程度的分项统计与测试范围
2. **逐问题章节**，包含：
   - 问题编号与标题
   - 严重程度与类别标记
   - 观察到该问题的 URL
   - 问题描述
   - 复现步骤
   - 预期行为与实际行为
   - 截图引用（内嵌图片使用 `MEDIA:<screenshot_path>`）
   - 相关控制台错误（若适用）
3. 所有问题的**汇总表**
4. **测试说明**——已测试内容、未测试内容、任何阻塞因素

将报告保存到 `{output_dir}/report.md`。

## 工具参考

所有浏览器动作都是 `browser_exec` 调用；以下是上文使用的辅助函数与惯用写法。

| 动作 | `browser_exec` 惯用写法 |
|------|---------|
| 前往 URL | 调用一次 `new_tab(url)`（或在注册钩子之前调用 `new_tab('about:blank')`），然后 `goto_url(url)`；随后执行 `wait_for_load()` |
| 页面状态 | `page_info()` |
| DOM／无障碍树 | `js(...)` 提取，或在 Python 中过滤 `cdp('Accessibility.getFullAXTree')` |
| 点击 | `js("document.querySelector(sel).click()")` 或 `click_at_xy(x, y)` |
| 向输入框输入 | `fill_input(selector, text)` |
| 滚动 | `js('window.scrollBy(0, 800)')` |
| 后退 | `js('history.back()')` |
| 按键 | `cdp('Input.dispatchKeyEvent', type='keyDown', key=..., code=..., windowsVirtualKeyCode=...)` + `keyUp` |
| 截图 | `capture_screenshot()`（图像附加在结果中；纯文本模型对路径调用 `vision_analyze`） |
| JS 控制台错误 | 通过 `cdp('Page.addScriptToEvaluateOnNewDocument', source=HOOK)` 安装钩子，用 `js('window.__qa_errors || []')` 读取 |

## 提示

- **在导航之后与每次重要交互之后，始终读取 `window.__qa_errors`。** 静默的 JS 错误属于价值最高的发现。
- **将每个子流程合并为一次 `browser_exec` 调用**（导航、等待、提取、动作、检查错误）——往返次数更少，且钩子保持在位。
- **当你需要推断元素位置，或 DOM 提取结果不明确时，调用 `capture_screenshot()`**；`click_at_xy` 使用元素列表中的中心坐标。
- **同时使用有效与无效输入进行测试**——表单校验缺陷很常见。
- **滚动长页面**——折叠线以下的内容可能存在渲染问题。
- **测试导航流程**——端到端点击贯穿多步流程。
- **检查响应式行为**，注意截图中可见的任何布局问题。
- **不要遗漏边界情形**：空状态、超长文本、特殊字符、快速连续点击。
- 向用户呈报截图时，包含 `MEDIA:<screenshot_path>`，使证据可内嵌查看。
