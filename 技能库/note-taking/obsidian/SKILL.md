---
name: obsidian
description: 用于在 Obsidian 库中读取、检索、创建与编辑笔记时。
version: 1.0.0
author: Teknium (teknium1), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [Obsidian, Notes, Markdown, Vault]
    related_skills: []
---

# Obsidian 库

当工作是在文件系统层面处理 Obsidian 库——读取笔记、列出笔记、检索笔记文件、创建笔记、追加内容与添加 wikilink 时，使用本技能。

## 库路径

在调用文件工具之前，使用一个已知或已解析的库路径。

文档记载的库路径约定是 `OBSIDIAN_VAULT_PATH` 环境变量，例如来自 `${HERMES_HOME:-~/.hermes}/.env`。若未设置，则使用 `~/Documents/Obsidian Vault`。

文件工具不会展开 shell 变量。不要把包含 `$OBSIDIAN_VAULT_PATH` 的路径传给 `read_file`、`write_file`、`patch` 或 `search_files`；先解析出库路径，再传入具体的绝对路径。库路径可能包含空格，这也是优先使用文件工具而非 shell 命令的另一个理由。

若库路径未知，可用 `terminal` 解析 `OBSIDIAN_VAULT_PATH`，或检查回退路径是否存在。一旦路径已知，切回文件工具。

## 读取笔记

对已解析的笔记绝对路径使用 `read_file`。优先于 `cat`，因为前者提供行号与分页。

## 列出笔记

对已解析的库路径使用 `search_files`，并指定 `target: "files"`。优先于 `find` 或 `ls`。

- 若要列出所有 markdown 笔记，在库路径下使用 `pattern: "*.md"`。
- 若要列出某个子文件夹，在该子文件夹的绝对路径下检索。

## 检索

文件名检索与内容检索都使用 `search_files`。优先于 `grep`、`find` 或 `ls`。

- 检索文件名时，使用 `search_files` 并指定 `target: "files"` 与文件名 `pattern`。
- 检索笔记内容时，使用 `search_files` 并指定 `target: "content"`、以内容正则作为 `pattern`，当希望把匹配限制在 markdown 笔记时再加 `file_glob: "*.md"`。

## 创建笔记

对已解析的绝对路径使用 `write_file` 并传入完整 markdown 内容。优先于 shell heredoc 或 `echo`，因为前者避免 shell 引号问题并返回结构化结果。

## 追加到笔记

在不别扭的情况下，优先使用原生的文件工具流程：

- 用 `read_file` 读取目标笔记。
- 当存在稳定的上下文时（例如在现有标题后新增一节，或在已知结尾块之前追加），使用 `patch` 做锚定追加。
- 当整体重写笔记比构造一个脆弱的补丁更清晰时，使用 `write_file`。

用 `patch` 做锚定追加时，将锚点替换为「锚点 + 新内容」。

在没有稳定上下文的简单追加场景下，如果 `terminal` 是最清晰且安全的选择，则可以使用它。

## 定向编辑

当现有内容提供了稳定上下文时，使用 `patch` 做聚焦的笔记修改。优先于 shell 文本重写。

## Wikilink

Obsidian 使用 `[[Note Name]]` 语法在笔记之间建立链接。创建笔记时，用此语法链接相关内容。
