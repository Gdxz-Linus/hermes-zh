# 项目与文件夹（Projects and folders，`hermes project`）

**项目**是一个具名工作区，可以横跨多个文件夹——一个仓库、一个 monorepo、一个临时目录、一个你总是同时打开的兄弟仓库。项目就是桌面侧栏用来对聊天进行分组的具名工作区，而一个关联到拥有主文件夹的项目的看板任务，默认会使用该仓库下的 worktree 与分支。

项目**不是** git 概念，也不是配置键：它们保存在各自的 SQLite 存储中，每个配置档一份（`$HERMES_HOME/projects.db`；默认为 `~/.hermes`，Windows 上为 `%LOCALAPPDATA%\hermes`），首次使用时创建。`hermes -p <profile> project list` 可以显示另一个配置档的项目。

## 命令面（Command surface）

`hermes project <sub> --help` 是各类标志的权威说明。

| 子命令 | 作用 |
|---|---|
| `create <name> [folders...]` | 新建项目。第一个文件夹成为主文件夹；可用 `--slug`、`--primary PATH`、`--description`、`--icon`、`--color`、`--board SLUG`、`--use`（使其成为活动项目）。 |
| `list`（别名 `ls`） | 列出项目，最早的在前；`*` 标记活动项目；`--all` 包含已归档项目。 |
| `show <project>` | 显示 slug、id、名称、简介／看板／主文件夹、文件夹列表（`*` = 主文件夹）。 |
| `add-folder <project> <path>` | 添加一个文件夹；`--label`、`--primary`（使其成为主文件夹）。 |
| `remove-folder <project> <path>` | 移除一个文件夹（若它是主文件夹，则重新指定主文件夹）。 |
| `rename <project> <name>` | 更改显示名称。slug **不会**改变。 |
| `set-primary <project> <path>` | 指定主文件夹；该路径必须已属于该项目。 |
| `use [<project>]` | 设置活动项目；不带参数时清除。 |
| `archive <project>` / `restore <project>` | 隐藏／取消隐藏项目（可逆；磁盘上不会有任何移动）。 |
| `bind-board <project> [<board>]` | 在项目上记录一个看板；省略看板则以解绑（参见下文看板一节）。 |

`<project>` 是 id（`p_1a2b3c4d`，精确匹配）或 slug（任意大小写）。CLI 不**接受**显示名称；请从 `hermes project list` 获取 slug。

## 值得了解的行为语义（Semantics worth knowing）

- **Slug**——由名称派生（转小写，连续的非字母数字字符折叠为 `-`，长度上限 64 个字符），除非提供了 `--slug`。无效的 `--slug` 以退出码 **2** 结束。已被占用的 slug 会获得后缀（`team-docs-2` 等），显式指定的 `--slug` 也不例外，因此请从 `Created project <slug>` 这一行回读 slug。
- **文件夹**——以绝对路径存储；`~`、相对路径和末尾斜杠在每条命令中都会被规范化。路径不会被检查或创建。主文件夹是最先给出的文件夹，或由 `--primary` 指定；它作为看板 worktree 的锚点，也是桌面聊天迁移到的文件夹。
- **每个主文件夹只属于一个项目**——`create` 会拒绝那些已是另一个（未归档）项目主文件夹的路径（`folder already belongs to project '<slug>'` …）。两个项目共有一个路径会产生重复的侧栏子树。
- **活动项目**——每个配置档只有一个指针，由 `use` 设置与清除：即 `hermes project list` 中的 `*` 以及桌面侧栏中高亮的项目。它是一个标记，而非作用域：看板任务与聊天工作区不会跟随它。
- **已归档项目**从 `list` 中隐藏（需用 `--all`），并且不再为「路径 → 项目」解析声明它们的文件夹；它们仍可通过 id 或 slug 解析。
- **路径 → 项目解析**——一个文件夹管辖它自身以及其下的所有内容，且匹配最长者获胜，因此嵌套的项目会解析到最内层的那个。
- **删除**——CLI 没有删除命令；`archive` 是退役项目的可逆方式。桌面应用的项目菜单会永久删除项目记录（磁盘上的文件夹与聊天都会保留）。
- **退出码**——`0` 正常；`1` 没有该项目，或该路径不是该项目的文件夹（`remove-folder`、`set-primary`）；`2` 输入无效（错误的 slug 或看板 slug、空名称、重复的主文件夹、错误参数）。

## 项目实际驱动的功能（What projects actually drive）

- **桌面侧栏分组。** 聊天的工作区（即其 cwd）按上述路径规则解析到所属项目，TUI 状态行与桌面状态栏会显示该项目名称。侧栏还会为并非项目的仓库和文件夹显示自动分组（它们不会出现在 `hermes project list` 中）；为其中之一设置颜色或图标，就会把它变成真正的项目。
- **`desktop_project` 工具**（工具集 `project`，由桌面／TUI 网关并入；不在默认 CLI 或消息工具集中）。`action: create|switch|list` 搭配 `name` / `path`；与 CLI 不同，它也会匹配显示名称以及已归档项目。`create` 只创建项目：发起调用的聊天仍留在原处，活动项目指针保持不变。在实时的桌面／TUI 聊天中，`switch` 会把*该聊天自身的*工作区移动到项目的主文件夹，侧栏随之跟进；这是在项目之间移动聊天的预期方式，而不是 `cd`。在由网关服务的聊天中，移动会在本轮结束时落地：结果的 `moved: "pending"`，且本轮的自身命令仍保留其文件夹。发生移动的聊天不会改动活动项目指针（即共享的侧栏选择），不过跟随你当前查看聊天的桌面侧栏会选择新项目。无法移动的聊天（没有文件夹的项目、磁盘上不存在的主文件夹、CLI 或消息调用方）会得到 `moved: false` 与 `not_moved_reason`，此时改为设置该指针。子智能体永远拿不到该工具。当 `create` 的 `path` 已是另一个项目的主文件夹时，它会复用那个项目而不是失败。
- **看板。** 当任务以 `hermes kanban create … --project <id-or-slug>` 创建时，或当其看板在看板仪表盘中绑定到该项目时（看板的 Project 选择器），任务就与项目关联；这类看板上的任务会继承该项目，除非创建时使用了 `--workspace scratch`。已关联的任务若其项目拥有主文件夹，则默认在 `<primary>/.worktrees/<task-id>` 创建 worktree、使用分支 `<project-slug>/<task-id>[-<title-slug>]`，而不是通用的 `wt/<task-id>`；worker 启动时主文件夹必须是 git 仓库。未知的 `--project` 值不会失败：任务会以未关联状态创建。
  `hermes project bind-board` 不设置那种看板绑定。它在项目上记录该看板，并且当看板存在且项目拥有主文件夹时，把看板的默认 workdir 设为该文件夹（从 CLI 来看，只有裸的 `--workspace worktree` 任务会用到它；仪表盘的新建任务表单会在那里预选 worktree 或 dir 任务）；
  在仪表盘中建立的绑定则保持原样。解绑（`bind-board <project>` 不带看板）只清除项目上的记录；看板保留其默认 workdir 以及任何仪表盘绑定。

## 常见任务（Common tasks）

```bash
# Make a project for a repo and start using it
hermes project create "Hermes Agent" ~/Work/hermes-agent --use

# A workspace spanning two repos (first given = primary)
hermes project create "Payments" ~/Work/payments-api ~/Work/payments-web

# Add a folder later / move the primary
hermes project add-folder payments ~/Work/payments-infra --label infra
hermes project set-primary payments ~/Work/payments-web

# What is active (archived included), and what a project contains
hermes project list --all
hermes project show payments

# Retire one without losing it
hermes project archive payments        # hidden from list / path resolution
hermes project restore payments

# A project-linked kanban task (worktree + deterministic branch)
hermes kanban create "Wire the webhook" --project payments
```

## 排障（Troubleshooting）

- **`no such project: <Name>`**——CLI 接受 id 或 slug，不接受显示名称。
- **看板任务没有 `project_id` / 分支**——`--project` 未匹配到本配置档中的 id 或 slug（不会抛出错误），或者看板只是通过 `hermes project bind-board` 绑定。请传入有效的 `--project <slug>`，或是在看板仪表盘中把看板绑定到该项目。非 `dir` 任务上有 `project_id` 却没有分支，意味着该项目没有主文件夹（`hermes project add-folder <project> <path> --primary`）。
- **“已切换项目但该聊天未移动”**——`hermes project use` 只移动指针。请从聊天内部切换（`desktop_project` 工具），或在项目的文件夹中启动聊天；并检查主文件夹是否存在。
- **`create` 被拒绝：folder already belongs to project X**——该文件夹已是 X 的主文件夹（可能是被赋予了颜色或图标的自动侧栏分组）。请使用 X（`hermes project show X`，若名称有误则 `rename` 它），而不是把该文件夹添加到第二个项目。
- **项目的文件夹看起来“未项目化”**——该项目已归档；执行 `hermes project restore <project>`。
- **两个配置档显示不同的项目**——这是预期行为：`projects.db` 是按配置档分开的。

## 另见（See also）

- `references/cli-reference.md`——CLI 命令总览中的 `hermes project`。
- `references/background-systems.md`——看板概览。
- `references/project-context-files.md`——另一项功能：加载进会话的 `AGENTS.md` / `.hermes.md` / `CLAUDE.md` 指令文件。
- https://hermesagent.com/docs/user-guide/features/kanban#managing-boards-from-the-dashboard
  （看板 ↔ 项目绑定）以及
  https://hermesagent.com/docs/reference/cli-commands#hermes-project
