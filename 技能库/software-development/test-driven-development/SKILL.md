---
name: test-driven-development
description: "用于以 TDD 强制执行红-绿-重构循环、先写测试后写代码时。"
version: 1.1.0
author: Hermes Agent (adapted from obra/superpowers)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [testing, tdd, development, quality, red-green-refactor]
    related_skills: [systematic-debugging, subagent-driven-development]
---

# 测试驱动开发（TDD）

## 概述

先写测试。观察其失败。写最小代码使其通过。

**核心原则：** 你没有亲眼看到测试失败，就不知道它测的是不是正确的东西。

**违反规则的文字就是违反规则的精神。**

## 使用时机

**总是：**
- 新功能
- 缺陷修复
- 重构
- 行为变更

**例外（须先询问用户）：**
- 一次性原型
- 生成的代码
- 配置文件

在想「就这一次跳过 TDD」？停下。那是合理化说辞。

## 铁律

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

在测试之前写了代码？删除它。重新开始。

**无例外：**
- 不要把它留作「参考」
- 不要在写测试时「改造」它
- 不要看它
- 删除就是删除

从测试出发重新实现。仅此而已。

## 红-绿-重构循环

### 红 —— 编写失败的测试

写一个最小测试，表明应该发生什么。

**好测试：**
```python
def test_retries_failed_operations_3_times():
    attempts = 0
    def operation():
        nonlocal attempts
        attempts += 1
        if attempts < 3:
            raise Exception('fail')
        return 'success'

    result = retry_operation(operation)

    assert result == 'success'
    assert attempts == 3
```
名称清晰，测试真实行为，只测一件事。

**坏测试：**
```python
def test_retry_works():
    mock = MagicMock()
    mock.side_effect = [Exception(), Exception(), 'success']
    result = retry_operation(mock)
    assert result == 'success'  # What about retry count? Timing?
```
名称含糊，测试的是 mock 而非真实代码。

**要求：**
- 每个测试一个行为
- 名称清晰且具描述性（名称里出现「and」？拆分它）
- 用真实代码，不用 mock（除非确实不可避免）
- 名称描述行为，而非实现

### 验证红 —— 观察其失败

**强制。绝不跳过。**

```bash
# Use terminal tool to run the specific test
pytest tests/test_feature.py::test_specific_behavior -v
```

确认：
- 测试失败（而不是因拼写错误报错）
- 失败信息符合预期
- 失败原因是该功能缺失

**测试立即通过？** 你在测试既有行为。修改测试。

**测试报错？** 修正该错误，重跑直至它正确地失败。

### 绿 —— 最小代码

写最简单的代码使测试通过。别多加任何东西。

**好：**
```python
def add(a, b):
    return a + b  # Nothing extra
```

**坏：**
```python
def add(a, b):
    result = a + b
    logging.info(f"Adding {a} + {b} = {result}")  # Extra!
    return result
```

不要添加功能、重构其他代码，或超出测试范围去「改进」。

**在绿阶段可以取巧：**
- 硬编码返回值
- 复制粘贴
- 重复代码
- 跳过边界情况

我们会在重构阶段修正。

### 验证绿 —— 观察其通过

**强制。**

```bash
# Run the specific test
pytest tests/test_feature.py::test_specific_behavior -v

# Then run ALL tests to check for regressions
pytest tests/ -q
```

确认：
- 测试通过
- 其他测试仍然通过
- 输出干净（无错误、无警告）

**测试失败？** 修正代码，而不是测试。

**其他测试失败？** 立即修复回归。

### 重构 —— 清理

仅在绿之后：
- 消除重复
- 改进命名
- 抽取辅助函数
- 简化表达式

全程保持测试通过。不要添加行为。

**若重构期间测试失败：** 立即回退。缩小改动步长。

### 重复

为下一个行为写下一个失败的测试。一次一个循环。

## 避免横向切片

**不要**先写全部测试，再写全部实现。那是横向切片：红阶段变成「写一堆想象出来的
测试」，绿阶段变成「让那一堆测试通过」。它产出脆弱的测试，因为这些测试是在实现
尚未教会你哪些行为与接口真正重要之前就设计好的。

改用纵向曳光弹：

```text
WRONG:
  RED:   test1, test2, test3, test4
  GREEN: impl1, impl2, impl3, impl4

RIGHT:
  RED→GREEN: test1→impl1
  RED→GREEN: test2→impl2
  RED→GREEN: test3→impl3
```

一枚曳光弹是一个端到端的行为切片。它证明该路径可用，让你了解接口，并使下一个测试
扎根于你刚刚学到的东西。

## 顺序为何重要

**「我事后写测试来验证它能工作」**

代码之后写的测试会立即通过。立即通过什么也证明不了：
- 可能测的是错误的东西
- 可能测的是实现，而非行为
- 可能遗漏你忘记的边界情况
- 你从未看到它捕获该缺陷

测试先行迫使你看到测试失败，从而证明它确实测到了东西。

**「我已经手工测试了所有边界情况」**

手工测试是临时的。你以为自己测了全部，但是：
- 没有记录你测过什么
- 代码变更时无法重跑
- 在压力下容易遗漏情况
- 「我试的时候它能用」≠ 全面覆盖

自动化测试是系统性的。每次运行方式相同。

**「删除 X 小时的工作是浪费」**

沉没成本谬误。时间已经花掉了。你现在的选择：
- 删除并按 TDD 重写（高置信度）
- 保留它再事后补测试（低置信度，很可能有缺陷）

真正的「浪费」是保留你无法信任的代码。

**「TDD 是教条的，务实意味着变通」**

TDD 就是务实的：
- 在提交前发现缺陷（比事后调试更快）
- 防止回归（测试立即捕获破坏）
- 记录行为（测试展示如何使用代码）
- 支持重构（自由修改，测试捕获破坏）

「务实」的捷径 = 在生产环境调试 = 更慢。

**「事后测试达成同样的目标——精神比仪式重要」**

不是。事后测试回答「它做了什么？」测试先行回答「它应该做什么？」

事后测试受到你实现的偏见影响。你测的是你造出来的东西，而不是所要求的东西。测试
先行迫使在实现之前发现边界情况。

## 常见合理化说辞

| 借口 | 实情 |
|--------|---------|
| 「太简单了，不用测」 | 简单代码也会坏。测试只需 30 秒。 |
| 「我稍后测」 | 测试立即通过什么也证明不了。 |
| 「事后测试目标相同」 | 事后测试 = 「它做了什么？」测试先行 = 「它应该做什么？」 |
| 「已经手工测过」 | 临时 ≠ 系统。无记录，无法重跑。 |
| 「删除 X 小时是浪费」 | 沉没成本谬误。保留未核验的代码是技术债务。 |
| 「留作参考，先写测试」 | 你会改造它。那就是事后测试。删除就是删除。 |
| 「得先探索」 | 可以。丢弃探索产物，从 TDD 开始。 |
| 「测起来难 = 设计不清」 | 听测试的。难以测试 = 难以使用。 |
| 「TDD 会拖慢我」 | TDD 比调试快。务实 = 测试先行。 |
| 「手工测试更快」 | 手工测试证明不了边界情况。每次改动都要重测。 |
| 「既有代码没有测试」 | 你正在改进它。为你触碰的代码补测试。 |

## 危险信号 —— 停止并重新开始

若你发现自己做了以下任何一项，删除代码并按 TDD 重启：

- 测试之前先写代码
- 实现之后才写测试
- 测试首次运行立即通过
- 无法解释测试为何失败
- 「之后」再加测试
- 合理化「就这一次」
- 「我已经手工测过了」
- 「事后测试达到同样目的」
- 「留作参考」或「改造既有代码」
- 「已经花了 X 小时，删除是浪费」
- 「TDD 是教条的，我是在务实」
- 「这次不同，因为……」

**以上全部意味着：删除代码。按 TDD 重新开始。**

## 核验清单

在标记工作完成之前：

- [ ] 每个新函数/方法都有测试
- [ ] 在实现之前观察到每个测试失败
- [ ] 每个测试因预期原因失败（功能缺失，而非拼写错误）
- [ ] 写了最小代码使每个测试通过
- [ ] 所有测试通过
- [ ] 输出干净（无错误、无警告）
- [ ] 测试使用真实代码（仅在不可避免时用 mock）
- [ ] 覆盖边界情况与错误

无法全部勾选？你跳过了 TDD。重新开始。

## 受阻时

| 问题 | 解决办法 |
|---------|----------|
| 不知道如何测试 | 写出期望的 API。先写断言。询问用户。 |
| 测试过于复杂 | 设计过于复杂。简化接口。 |
| 必须 mock 所有东西 | 代码耦合过度。使用依赖注入。 |
| 测试准备代码庞大 | 抽取辅助函数。仍然复杂？简化设计。 |

## Hermes Agent 集成

### 运行测试

使用 `terminal` 工具在每个步骤运行测试：

```python
# RED — verify failure
terminal("pytest tests/test_feature.py::test_name -v")

# GREEN — verify pass
terminal("pytest tests/test_feature.py::test_name -v")

# Full suite — verify no regressions
terminal("pytest tests/ -q")
```

### 配合 delegate_task

派发子代理执行实现时，在目标中强制 TDD：

```python
delegate_task(
    goal="Implement [feature] using strict TDD",
    context="""
    Follow test-driven-development skill:
    1. Write failing test FIRST
    2. Run test to verify it fails
    3. Write minimal code to pass
    4. Run test to verify it passes
    5. Refactor if needed
    6. Commit

    Project test command: pytest tests/ -q
    Project structure: [describe relevant files]
    """,
    toolsets=['terminal', 'file']
)
```

### 配合 systematic-debugging

发现缺陷？写一个复现它的失败测试。遵循 TDD 循环。该测试证明修复并防止回归。

没有测试就绝不修复缺陷。

## 测试反模式

- **测试 mock 行为而非真实行为** —— mock 应用于核验交互，而非替代被测系统
- **测试实现细节** —— 测行为/结果，而非内部方法调用
- **只测正常路径** —— 始终测试边界情况、错误与边界
- **脆弱的测试** —— 测试应核验行为而非结构；重构不应使其失败

## 最终规则

```
Production code → test exists and failed first
Otherwise → not TDD
```

未经用户明确许可，无例外。
