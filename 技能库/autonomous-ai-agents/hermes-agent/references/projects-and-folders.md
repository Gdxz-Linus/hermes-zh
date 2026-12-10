# 项目与文件夹（Projects and folders，`hermes project`）

**项目（Project）**是一个具名工作区，可以横跨多个文件夹——一个代码仓库、一个单体仓库、
一个临时目录、一个你总是一起打开的兄弟仓库。项目就是桌面端侧边栏用来给对话分组的具名工作区；
一个关联到带主文件夹的项目的看板任务，默认会在该仓库下创建 worktree 与分支。

项目**不是** git 概念，也不是配置键：它们有自己的 SQLite 存储，每个配置档一份
（`$HERMES_HOME/projects.db`；默认 `~/.hermes`，Windows 上是 `%LOCALAPPDATA%\hermes`），首次使用时创建。
`hermes -p <配置档> project list` 可以查看另一个配置档的项目。

## 命令清单

各命令的参数以 `hermes project <子命令> --help` 为准。

| 子命令 | 作用 |
|---|---|
| `create <名称> [文件夹...]` | 新建项目。第一个文件夹成为主文件夹；可带 `--slug`、`--primary PATH`、`--description`、`--icon`、`--color`、`--board SLUG`、`--use`（设为当前激活）。 |
| `list`（别名 `ls`） | 列出项目，最早的在最前；`*` 标记当前激活的那个；`--all` 含已归档。 |
| `show <项目>` | 显示 slug、id、名称、简介/看板/主文件夹、文件夹列表（`*` 表示主文件夹）。 |
| `add-folder <项目> <路径>` | 添加文件夹；可带 `--label`、`--primary`（设为主文件夹）。 |
| `remove-folder <项目> <路径>` | 移除文件夹（若移除的是主文件夹，会重新指向另一个）。 |
| `rename <项目> <名称>` | 改显示名。slug **不会**变。 |
| `set-primary <项目> <路径>` | 设为主文件夹；该路径必须已属于该项目。 |
| `use [<项目>]` | 设置当前激活项目；不带参数则清除。 |
| `archive <项目>` / `restore <项目>` | 隐藏 / 取消隐藏项目（可逆；磁盘上不做任何移动）。 |
| `bind-board <项目> [<看板>]` | 在项目上记录一个看板；省略看板即解绑（见下文看板一节）。 |

`<项目>` 可以是 id（`p_1a2b3c4d`，精确匹配）或 slug（不区分大小写）。CLI **不接受**显示名；
用 `hermes project list` 取得 slug。

## 需要了解的语义

- **slug** —— 由名称派生（转小写、连续的非字母数字折叠成 `-`、最长 64 字符），除非显式给了 `--slug`。
  非法的 `--slug` 会以退出码 **2** 结束。slug 已被占用时会加后缀（`team-docs-2` 等），显式 `--slug`
  也一样，所以要从事先输出的 `Created project <slug>` 那行把 slug 读回来。
- **文件夹** —— 以绝对路径存储；`~`、相对路径与结尾斜杠在每条命令上都会归一化。路径**不做**检查也不创建。
  主文件夹是给出的第一个文件夹，或由 `--primary` 指定；它锚定看板 worktree，也是桌面端对话移动过去时的目标文件夹。
- **一个主文件夹只能属于一个项目** —— `create` 会拒绝把已被另一个（未归档）项目用作主文件夹的路径设为主文件夹
  （报 `folder already belongs to project '<slug>'` 等）。两个项目拥有同一路径会在侧边栏产生重复的子树。
- **激活项目** —— 每个配置档一个指针，由 `use` 设置与清除：就是 `hermes project list` 里的 `*`
  与桌面端侧边栏高亮的那个项目。它只是标记，不是作用域：看板任务与对话工作区不会跟随它。
- **已归档项目**从 `list` 里隐藏（需加 `--all`），并且不再为「路径 → 项目」解析认领它们的文件夹；
  但仍可用 id 或 slug 解析到。
- **路径 → 项目解析** —— 一个文件夹拥有它自身及其下所有内容，最长匹配者优先，所以嵌套的项目会解析到最内层那个。
- **删除** —— CLI 没有删除命令；`archive` 是退役项目的可逆方式。桌面端的项目菜单会永久删除项目记录
  （磁盘上的文件夹与对话都保留）。
- **退出码** —— `0` 正常；`1` 项目不存在，或该路径不是此项目的文件夹（`remove-folder`、`set-primary`）；
  `2` 输入非法（slug 或看板 slug 不合法、名称为空、主文件夹重复、参数不合法）。

## 项目实际驱动什么

- **桌面端侧边栏分组。** 一个对话的工作区（它的当前目录）按上面的路径规则解析到所属项目，
  TUI 状态行与桌面端状态栏会显示项目名。侧边栏也会为不是项目的仓库与文件夹显示自动分组
  （它们不出现在 `hermes project list` 里）；给其中一个设颜色或图标，它就会变成真正的项目。
- **`desktop_project` 工具**（工具集 `project`，由桌面端/TUI 网关折入；不在默认 CLI 或消息平台工具集里）。
  `action: create|switch|list`，配 `name` / `path`；与 CLI 不同，它也匹配显示名与已归档项目。
  `create` 只创建项目：调用它的对话留在原地，激活项目指针不变。在活动的桌面端/TUI 对话里，
  `switch` 把**该对话**的工作区移到项目的主文件夹，侧边栏随之跟随；这就是在项目之间移动对话的正当方式，
  而不是用 `cd`。在网关服务的对话里，移动在轮次结束时落地：结果显示 `moved: "pending"`，
  而该轮自己的命令仍用原来的文件夹。移动过的对话不会改变激活项目指针（共享的侧边栏选中项），
  尽管桌面端侧边栏跟随你正在看的对话时可能会选中新项目。无法移动的对话（项目没有文件夹、
  主文件夹在磁盘上不存在、CLI 或消息平台调用方）会得到 `moved: false` 加 `not_moved_reason`，
  此时改为设置指针。子智能体永远拿不到这个工具。用已被另一个项目用作主文件夹的 `path` 调 `create`
  时，会复用那个项目而不是失败。
- **看板。** 任务在创建时带 `hermes kanban create … --project <id-或-slug>`，或其看板在看板面板里
  （看板的 Project 选择器）绑定到该项目时，就与项目关联；这类看板上的任务会继承项目，除非创建时用了
  `--workspace scratch`。已关联的任务如果其项目有主文件夹，默认在 `<主文件夹>/.worktrees/<任务id>` 建 worktree、
  分支为 `<项目slug>/<任务id>[-<标题slug>]`，而不是通用的 `wt/<任务id>`；工作进程启动时主文件夹必须是 git 仓库。
  `--project` 传未知值不会失败：任务会以未关联状态创建。
  `hermes project bind-board` **不**设置那个看板绑定。它只是把看板记录在项目上，并且在看板存在、
  项目有主文件夹时，把看板的默认工作目录设为该文件夹（从 CLI 只有裸的 `--workspace worktree` 任务会用到它；
  桌面面板的新建任务表单会在那里预选 worktree 或目录任务）；在面板里已做的绑定保持原样。
  解绑（`bind-board <项目>` 不带看板）只清掉项目的记录；看板保留其默认工作目录与任何面板绑定。

## 常见操作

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

## 排障

- **`no such project: <名称>`** —— CLI 只接受 id 或 slug，不接受显示名。
- **看板任务没有 `project_id` / 分支** —— `--project` 没匹配到这个配置档里的任何 id 或 slug（不会报错），
  或者看板只是用 `hermes project bind-board` 绑定过。请传有效的 `--project <slug>`，
  或在看板面板里把看板绑定到项目。非 `dir` 任务有 `project_id` 但无分支，说明该项目没有主文件夹
  （`hermes project add-folder <项目> <路径> --primary`）。
- **「切换了项目但这个对话没动」** —— `hermes project use` 只移动指针。要在对话内部切换（用 `desktop_project` 工具），
  或在该项目的文件夹里启动对话；并确认主文件夹确实存在。
- **`create` 被拒：folder already belongs to project X** —— 该文件夹已经是 X 的主文件夹
  （可能是被设过颜色或图标的自动侧边栏分组）。请改用 X（`hermes project show X`，名字不对就 `rename`），
  而不是把这个文件夹再加给第二个项目。
- **项目的文件夹看起来「没归到项目」** —— 该项目已被归档；`hermes project restore <项目>`。
- **两个配置档显示不同的项目** —— 这是预期的：`projects.db` 是按配置档分开的。

## 参见

- `references/cli-reference.md` —— CLI 命令表里的 `hermes project`。
- `references/background-systems.md` —— 看板总览。
- `references/project-context-files.md` —— 另一个功能：加载进会话的 `AGENTS.md` / `.hermes.md` /
  `CLAUDE.md` 指令文件。
- https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban#managing-boards-from-the-dashboard
  （看板 ↔ 项目绑定）与
  https://hermes-agent.nousresearch.com/docs/reference/cli-commands#hermes-project
