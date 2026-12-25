---
name: codebase-inspection
description: "用于借助 pygount 检查代码库的代码行数、语言构成与比例时。"
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [LOC, Code Analysis, pygount, Codebase, Metrics, Repository]
    related_skills: [github]
prerequisites:
  commands: [pygount]
---

# 使用 pygount 检查代码库

使用 `pygount` 分析仓库的代码行数、语言构成、文件数量与代码对注释的比例。

## 适用场景

- 用户询问 LOC（代码行数）统计
- 用户需要仓库的语言构成
- 用户询问代码库规模或组成
- 用户需要代码对注释的比例
- 一般性的「这个仓库有多大」类问题

## 前置条件

```bash
pip install --break-system-packages pygount 2>/dev/null || pip install pygount
```

## 1. 基础汇总（最常用）

获取完整的语言构成，包含文件数、代码行与注释行：

```bash
cd /path/to/repo
pygount --format=summary \
  --folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,.eggs,*.egg-info" \
  .
```

**重要：** 始终使用 `--folders-to-skip` 排除依赖/构建目录，否则 pygount 会爬取这些目录，耗时极长或挂起。

## 2. 常见目录排除项

按项目类型调整：

```bash
# Python projects
--folders-to-skip=".git,venv,.venv,__pycache__,.cache,dist,build,.tox,.eggs,.mypy_cache"

# JavaScript/TypeScript projects
--folders-to-skip=".git,node_modules,dist,build,.next,.cache,.turbo,coverage"

# General catch-all
--folders-to-skip=".git,node_modules,venv,.venv,__pycache__,.cache,dist,build,.next,.tox,vendor,third_party"
```

## 3. 按特定语言过滤

```bash
# Only count Python files
pygount --suffix=py --format=summary .

# Only count Python and YAML
pygount --suffix=py,yaml,yml --format=summary .
```

## 4. 逐文件的详细输出

```bash
# Default format shows per-file breakdown
pygount --folders-to-skip=".git,node_modules,venv" .

# Sort by code lines (pipe through sort)
pygount --folders-to-skip=".git,node_modules,venv" . | sort -t$'\t' -k1 -nr | head -20
```

## 5. 输出格式

```bash
# Summary table (default recommendation)
pygount --format=summary .

# JSON output for programmatic use
pygount --format=json .

# Pipe-friendly: Language, file count, code, docs, empty, string
pygount --format=summary . 2>/dev/null
```

## 6. 结果解读

汇总表的各列：
- **Language** —— 检出的编程语言
- **Files** —— 该语言的文件数量
- **Code** —— 实际代码行数（可执行/声明式）
- **Comment** —— 注释或文档行
- **%** —— 占总量的百分比

特殊的伪语言：
- `__empty__` —— 空文件
- `__binary__` —— 二进制文件（图像、编译产物等）
- `__generated__` —— 自动生成的文件（启发式检出）
- `__duplicate__` —— 内容相同的文件
- `__unknown__` —— 未识别的文件类型

## 易错点

1. **始终排除 .git、node_modules、venv** —— 若不使用 `--folders-to-skip`，pygount 会爬取所有内容，在大型依赖树上可能耗时数分钟或挂起。
2. **Markdown 显示 0 代码行** —— pygount 将所有 Markdown 内容归类为注释而非代码。这是预期行为。
3. **JSON 文件显示偏低的代码计数** —— pygount 可能保守地统计 JSON 行。若需准确的 JSON 行数，直接使用 `wc -l`。
4. **大型单体仓库** —— 对超大型仓库，考虑使用 `--suffix` 指定特定语言，而非扫描全部内容。
