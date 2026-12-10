# 持久化与后台系统

有四套系统与主对话循环并行运行。这里只作速查；完整的开发者说明在 `AGENTS.md`，
面向用户的文档在 `website/docs/user-guide/features/` 下。

### 任务委托（`delegate_task`）

启动一个拥有独立上下文与终端会话的子智能体。

- **单任务：** `delegate_task(goal, context)`。
- **批量：** `delegate_task(tasks=[{goal, ...}, ...])` 并行运行多个子任务，
  并发上限由 `delegation.max_concurrent_children` 控制（默认 3）。
- **后台：** `delegate_task(background=true)` 立即返回一个句柄，父循环继续运行；
  子任务完成后，其结果作为新一轮消息重新进入对话。
- **角色：** `leaf`（默认，不能再向下委托）与 `orchestrator`
  （可以自己再派发工作进程，层数受 `delegation.max_spawn_depth` 限制）。
- **不是持久化的。** 后台子任务仍然属于进程内任务——父进程退出，子任务就丢了。
  必须活得比进程更久的工作，请用 `cronjob` 或
  `terminal(background=True, notify_on_complete=True)`。

配置项：`config.yaml` 里的 `delegation.*`。

### 定时任务（cron）

持久化调度器——`cron/jobs.py` 与 `cron/scheduler.py`。通过 `cronjob` 工具、
`hermes cron` 命令行（`list`、`add`、`edit`、`pause`、`resume`、`run`、`remove`）
或 `/cron` 斜杠命令驱动。

- **时间写法：** 时长（`"30m"`、`"2h"`）、every 短语（`"every monday 9am"`）、
  五段式 cron（`"0 9 * * *"`），或 ISO 时间戳。
- **每项任务可调：** `skills`、`model`/`provider` 覆盖、`script`
  （运行前的数据采集；`no_agent=True` 时脚本本身就是整个任务）、
  `context_from`（把任务 A 的输出接进任务 B）、`workdir`
  （在指定目录运行，并加载该目录的 `AGENTS.md` / `CLAUDE.md`）、多平台投递。
- **固定约束：** 每次运行 3 分钟硬中断；`.tick.lock` 文件防止多进程重复触发；
  cron 会话默认传 `skip_memory=True`；cron 投递带首尾标记，而不是直接镜像进
  目标网关会话（保证角色交替关系不被破坏）。

用户文档：https://hermes-agent.nousresearch.com/docs/user-guide/features/cron

### 技能管家（curator，技能生命周期）

对智能体自建技能做后台维护：统计使用情况、把闲置技能标记为陈旧、归档陈旧技能，
并在每次运行前留一份 tar.gz 备份，确保内容不丢。

- **命令行：** `hermes curator <动词>` —— `status`、`usage`、`run`、`pause`、
  `resume`、`pin`、`unpin`、`archive`、`restore`、`list-archived`、`prune`、
  `backup`、`rollback`。
- **斜杠命令：** `/curator <子命令>`，与命令行一致。
- **作用范围：** 只处理来源标记为 `created_by: "agent"` 的技能。
  内置技能与从技能库安装的技能不碰。**从不删除**——最重的动作是归档。
  已固定的技能豁免所有自动状态转换与每一轮模型审查。
- **开销：** 确定性的闲置/清理扫描不花任何费用。由辅助模型执行的
  「把重叠技能合并成伞形技能」这一遍**默认关闭**——需用
  `curator.consolidate: true` 或 `hermes curator run --consolidate` 主动开启。
  日常的后台维护消耗零 token。
- **使用统计：** 旁挂文件 `~/.hermes/skills/.usage.json`，记录每个技能的
  `use_count`、`view_count`、`patch_count`、`last_activity_at`、`state`、`pinned`。

配置项：`curator.*`（`enabled`、`interval_hours`、`min_idle_hours`、
`stale_after_days`、`archive_after_days`、`backup.*`）。
用户文档：https://hermes-agent.nousresearch.com/docs/user-guide/features/curator

### 看板（kanban，多智能体工作队列）

用于多配置档、多工作进程协作的持久化 SQLite 看板。用户通过
`hermes kanban <动词>` 操作；由调度器派发的工作进程只能看到受
`HERMES_KANBAN_TASK` 限定的 `kanban_*` 工具集，编排者配置档可以主动选用
范围更大的 `kanban` 工具集。普通会话默认不加载任何 `kanban_*` 结构，
因此没有额外占用。

- **常用命令：** `init`、`create`、`list`（别名 `ls`）、
  `show`、`assign`、`link`、`unlink`、`comment`、`complete`、`block`、
  `unblock`、`archive`、`tail`。较少用：`watch`、`stats`、`runs`、
  `log`、`dispatch`、`daemon`、`gc`。
- **工作进程与编排者工具集：** `kanban_show`、`kanban_complete`、
  `kanban_block`、`kanban_heartbeat`、`kanban_comment`、`kanban_create`、
  `kanban_link`；在调度器派发的任务之外主动启用 `kanban` 工具集的配置档，
  还会拿到 `kanban_list` 与 `kanban_unblock` 用于看板路由。
- **调度器**默认跑在网关进程内（`kanban.dispatch_in_gateway: true`）——
  回收过期认领、把就绪任务提升为可执行、原子性认领、派发到指定的配置档。
  连续派发失败达到 `failure_limit` 次（默认 2；可用 `kanban.failure_limit`
  或单个任务的 `max_retries` 调整）后自动把任务标记为阻塞。
- **隔离：** 看板是硬边界（工作进程的环境变量里固定写入 `HERMES_KANBAN_BOARD`）；
  租户是看板内的软命名空间，用于隔离工作区路径与记忆键。

用户文档：https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban
