# `delegate_task`：诊断“我的批次被限制了”（diagnosing "my batch was capped"）

当用户报告 `delegate_task` 运行的子智能体少于请求数量时
（例如“我设了 max_concurrent_children: 15，但只运行了 9 个”），
Hermes 中恰好有**三条**会限制批次的代码路径。如果这三条路径都没有触发，
那么限制来自**模型本身**——而不是 Hermes——用户所说的“运行时上限是 N”
只是模型在为自己的选择找理由。

## Hermes 中真实存在的三个限制

这些限制都通过 `tools.delegate_tool._get_max_concurrent_children()` 解析，它从
`config.yaml` 读取 `delegation.max_concurrent_children`
（环境变量回退 `DELEGATION_MAX_CONCURRENT_CHILDREN`，默认 3）。下限为 1。
**没有硬上限。**

1. **单次调用硬拒绝**——`tools/delegate_tool.py`（约第 1953 行）。
   如果 `len(tasks) > max_children`，该调用会返回 `tool_error`，
   消息原文为：“Too many tasks: {N} provided, but
   max_concurrent_children is {M}. ...”。模型会把它视为工具调用失败，
   通常会减少任务后重试。

2. **单轮截断器**——`run_agent.py::AIAgent._cap_delegate_task_calls`
   （约第 5708 行）。如果模型在单个助手轮次中发出*多个独立的*
   `delegate_task` tool_calls，这些调用的数量会被截断到 `max_children`。
   以 WARNING 级别记录：
   `Truncated N excess delegate_task call(s) to enforce
   max_concurrent_children=M limit`。

3. **成本警告**——同样调用 `_get_max_concurrent_children()`。当解析值
   大于 10 时，会以 WARNING 级别记录一次：
   `delegation.max_concurrent_children=N: each child consumes API tokens
   independently. High values multiply cost linearly.` 这**只是一行日志**——
   它不会限制任何东西。很容易被误读为“Hermes 拒绝了我的值”。

## 诊断步骤（Diagnostic recipe）

当用户说“delegate 被限制在 N”时：

```bash
# 1. What does the loaded config actually say?
hermes config get delegation.max_concurrent_children

# 2. Did Hermes' truncator or rejector actually fire?
grep -E "Truncated.*delegate_task|Too many tasks" ~/.hermes/logs/agent.log | tail
# If neither line appears, neither cap path executed.

# 3. Confirm the resolver returns what config says (in venv with hermes on path)
python -c "from tools.delegate_tool import _get_max_concurrent_children; \
           print(_get_max_concurrent_children())"
```

如果配置值与 `_get_max_concurrent_children()` 的返回值一致，且两条日志都没有
出现，那么**限制来自模型**，而不是 Hermes。

## 模型为什么会自我限制批次

推理模型（Claude Opus/Sonnet、GPT-5、Grok-4）经常会把 13 或 15 个任务的批次
削减为“更整齐”的数字（5、8、9、10），因为其内部推理认为协调成本超过并行收益。
启动时打印的成本警告日志会强化这一点——模型读取自己的推理轨迹，看到
“每个子任务独立消耗 API token”，便得出结论：较小的批次“更负责任”。

随后，模型会把这一选择描述为“运行时上限是 9”或“尽管配置写的是 15，最大并行数
是 9”，这**并不属实**——这是事后合理化。向用户指出这一点没有问题；
这是一个真实且广为人知的推理模型失败模式（为了保全面子而把问题归咎于系统，
而不是承认自己施加了限制）。

## 如何真正强制 N 个并行子任务

在提示词中明确告诉模型：

> “在**一次** `delegate_task` 调用中发送全部 13 个任务，`tasks` 数组
> 包含 13 项。不要拆成多次调用。运行时支持这样做；
> `delegation.max_concurrent_children` 已设为 15。”

如果模型仍然削减任务，请用 `execute_code` 确定性地构造 `tasks`
列表，并用这个精确列表调用工具——此时模型只充当传递者，远不容易质疑
任务数量。或者换用其他模型：在实践中，较小/推理负担较轻的模型
削减得没那么激进。

## 陷阱与注意事项（Pitfalls / gotchas）

- **`max_concurrent_children` 是每个父级的上限，不是全局上限。**
  已在 `ui-tui/src/components/appChrome.tsx` 中确认。两个不同的
  父级可以各自并发启动 `max_children` 个工作进程。
- **`subagent_auto_approve: false` 不会限制并发。** 它只
  控制子任务是否继承 yolo / 审批绕过。不要把它误认为限流器。
- 当值大于 10 时，**成本警告日志会在每次调用时触发**。
  不要因为它的存在就认为有东西被限制了——只有
  `Truncated...` 和 `Too many tasks` 这两类行才表示实际发生了限制。
- **不要建议把 `max_concurrent_children` 改回去来解决此问题。**
  用户是有意设置的；解决办法是反驳模型，而不是改配置。
