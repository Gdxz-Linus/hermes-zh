---
name: github
description: "用于通过 gh CLI 完成 GitHub 全流程操作：拉取请求、工单、代码审查、仓库与鉴权。"
version: 2.0.0
author: Ben Barclay (benbarclay), Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [github, gh, git, pull-requests, issues, code-review, repos, auth, ci]
    category: software-development
    related_skills: [codebase-inspection, requesting-code-review]
---

# GitHub

用 `gh` CLI 端到端地完成 GitHub 上的一切操作（有 REST 兜底的地方会另行注明）：
鉴权、工单、拉取请求全流程、从工单到 PR 的交付、代码审查与仓库管理。
本技能整合了原先的六个技能；每套工作流程都在对应的 reference 文件里完整展开——
开始那套流程之前**务必**先读对应文件，本文正文只做路由。

## 路由

| 任务 | 先读 |
|---|---|
| 鉴权失效／换新机器／配置令牌或 SSH／gh login | `references/auth.md` |
| 创建、分类、打标签、指派人、关闭工单 | `references/issues.md` |
| 建分支、提交、开 PR、盯 CI、合并 | `references/pr-workflow.md` |
| 把一条 ISSUE 做成经过验证的 PR（完整交付流程） | `references/issue-to-pr.md` |
| 审查别人的 PR：差异、行内评论、结论 | `references/code-review.md` |
| 克隆／创建／fork 仓库、远端、发布 | `references/repo-management.md` |

配套资源：`scripts/gh-env.sh` 与 `scripts/git-credential-token.py`（鉴权辅助），
`templates/`（PR 正文、缺陷报告、功能请求），
`references/ci-troubleshooting.md`、`references/conventional-commits.md`、
`references/github-api-cheatsheet.md`、`references/review-output-template.md`。

## 核心纪律（适用于每套工作流程）

- 每个会话先做一次预检：`gh auth status`——若失败，先转去 `references/auth.md`，再谈其他。
- 优先用 `gh` 而非裸 REST；只有 `gh` 自己缺的端点才降到 `gh api`（速查表里列了有哪些）。
- 没有亲自跑过 `gh pr checks`，不得宣称 CI 通过；没有核对过 `state,mergedAt`，不得宣称已合并。
- 动手之前先把上下文读全：`gh issue view --comments` / `gh pr view --comments`——
  结论往往写在讨论串里，不在标题里。
- 创建任何东西之前先查重：`gh pr list --search` / `gh issue list --search`。

## 验证

- 该任务是否做完，由对应的工作流程 reference 文件定义。
- 通则：任何关于远端状态的结论（CI、合并、发布、工单状态），
  都要有一次新鲜的 `gh` 读取作依据，绝不凭记忆。
