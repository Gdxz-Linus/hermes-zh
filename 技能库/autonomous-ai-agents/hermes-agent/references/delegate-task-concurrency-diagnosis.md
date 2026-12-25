# delegate_task：排查「我的批次被限流了」（delegate_task: diagnosing "my batch was capped"）

当用户报告 `delegate_task` 跑出的子智能体少于所要求的数量（例如「我把 max_concurrent_children 设成 15，但只跑了 9 个」），Hermes 中恰好有**三条**会限制批量的代码路径。如果这三条都没有触发，那么限制来自**模型自身**——不来自 Hermes——而用户听到的「运行时上限是 N」只是模型在为它自己的选择找理由。

## Hermes 中真实存在的三处限制

它们全部经由 `agent.subagents.spawn._get_max_concurrent_children()` 解析，该函数从 `config.yaml` 读取 `delegation.max_concurrent_children`（默认 10），下限为 1。
**没有硬上限。**

1. **单次调用硬拒绝** —— `agent/subagents/spawn.py`（约第 1953 行）。
   如果 `len(tasks) > max_children`，调用返回一个 `tool_error`，消息原文为：`"Too many tasks: {N} provided, but max_concurrent_children is {M}. ..."`。模型会把它看作一次失败的工具调用，通常会减少任务数重试。

2. **单轮截断器** —— `run_agent.py::AIAgent._cap_delegate_task_calls`
   （约第 5708 行）。如果模型在单个助手轮次里发出*多个彼此独立*的 `delegate_task` tool_calls，这些调用的数量会被截断到 `max_children`。以 WARNING 级别记录 `Truncated N excess delegate_task call(s) to enforce max_concurrent_children=M limit`。

3. **成本警告** —— 同样是 `_get_max_concurrent_children()`。解析出的值 `> 10` 时，以 WARNING 级别记录一次：`delegation.max_concurrent_children=N: each child consumes API tokens independently. High values multiply cost linearly.` 这**只是一行日志**——它不限制任何东西。容易被误读成「Hermes 在拒绝我的取值」。

## 诊断步骤

当用户说「delegate 的上限是 N」：

```bash
# 1. What does the loaded config actually say?
hermes config get delegation.max_concurrent_children

# 2. Did Hermes' truncator or rejector actually fire?
#    search_files(pattern="Truncated.*delegate_task|Too many tasks", path="~/.hermes/logs/agent.log")
#    Matches come back oldest first, 50 at a time: for the newest, repeat with offset=50, 100, ...
#    until a call returns fewer than 50 (or read_file the log's last page).
#    If neither line appears, neither cap path executed.

# 3. Confirm the resolver returns what config says (in venv with hermes on path)
python -c "from agent.subagents.spawn import _get_max_concurrent_children; \
           print(_get_max_concurrent_children())"
```

如果配置与 `_get_max_concurrent_children()` 一致，且两行日志都没有出现，那么**限制就是模型**，不是 Hermes。

## 模型为什么会自行缩小批量

推理型模型（Claude Opus/Sonnet、GPT-5、Grok-4）常把一个 13 或 15 个任务的批量削减成「更整齐」的数字（5、8、9、10），因为其内部推理认为协调成本超过了并行带来的收益。启动时打印的那行成本警告日志会*强化*这一点——模型读到自己的推理轨迹，看到「每个子任务独立消耗 API 令牌」，于是断定更小的批量「更负责」。

随后模型会把这一选择叙述成「运行时上限是 9」或「尽管配置写的是 15，最大并行数是 9」——这**不成立**——那是事后的自我合理化。向用户点明这一点是可以的；这是一种真实且广为人知的推理模型失效模式（为避免承认自我设限，而把原因推给系统）。

## 如何真正强制并行 N 个子任务

在提示词里明确地要求模型：

> 「把全部 13 个任务放进**一次** `delegate_task` 调用，`tasks` 数组包含 13 个元素。不要拆成多次调用。运行时支持这样；`delegation.max_concurrent_children` 已设为 15。」

如果模型仍然削减，就用 `execute_code` 确定性地构造 `tasks` 列表，并以这个精确列表调用工具——此时模型只是传话者，重新质疑数量的概率要低得多。或者换一个模型：实践中更小、推理负担更轻的模型削减得没那么激进。

## 需注意的坑

- **`max_concurrent_children` 是每个父任务的限制，不是全局限制。** 已在 `ui-tui/src/components/appChrome.tsx` 中确认。两个不同的父任务可以各自并发生成 `max_children` 个工作进程。
- **`subagent_auto_approve: false` 不会限制并发。** 它只控制子任务是否继承 yolo / 审批绕过。不要把它当成限流开关。
- **取值 > 10 时，成本警告日志在每次调用都会打印。** 不要因为它出现就认定有什么被限制了——只有 `Truncated...` 与 `Too many tasks` 这两行才表明真的发生了限制。
- **不要建议把 `max_concurrent_children` 调回去来解决这个问题。** 用户是刻意设定它的；该修正的是模型，不是配置。
