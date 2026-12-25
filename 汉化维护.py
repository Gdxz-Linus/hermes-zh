# -*- coding: utf-8 -*-
"""汉化映射表维护：对比当前安装版本与映射表，报告差异。

映射表即基线
------------
映射表不回头看 Git 历史，也不与仓库任何提交绑定。它自己就是汉化的完整基线。
升级到哪个版本，那个版本就是新的基线。只处理有变化的条目，未变化的原样保留。

用法
----
    python 汉化维护.py            # 看差异（只报告，不改文件）
    python 汉化维护.py --apply    # 清理删减项，补齐新增项（中文留空待译）

典型流程
--------
    hermes update                 升级
    python 汉化维护.py            看有哪些变化
    按报告补译新增与变化的条目
    python 汉化维护.py --apply    清理已删减的条目
    python 部署汉化.py            部署到运行环境
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import 汉化库 as lib  # noqa: E402

# 这些工具的 schema 由函数现场生成，静态 AST 扫描抓不到；因此对比时
# 不能因为 current 里没有就把映射表中的条目判成「已删除」。
DYNAMIC_SCHEMA_TOOLS = {"tool_search", "tool_describe", "tool_call", "computer_use"}


# ── 扫描当前安装版本 ──────────────────────────────────────────────


def scan_installed_tools(repo: Path) -> dict:
    """扫描当前安装版本的 tools/，提取英文工具描述。"""
    tools: dict = {}
    tools_dir = repo / "tools"
    if not tools_dir.exists():
        return tools
    # 核心工具除了 tools/*.py，还有 tools/connectors/ 下按 registry.register 注册的
    # （如 manage_connections），只扫顶层目录会把它误判成「已删除」。
    paths = sorted(tools_dir.glob("*.py")) + sorted((tools_dir / "connectors").glob("*.py"))
    # 1.0.3 起 read_file、write_file、patch、search_files 移到了
    # tools/builtin/files/ 下，只扫上面两处会把它们误判成「删减」；
    # 这里递归补扫 tools/builtin，覆盖内置工具的子目录布局。
    paths += sorted((tools_dir / "builtin").rglob("*.py"))
    for path in paths:
        source = path.read_text(encoding="utf-8", errors="ignore")
        for name, data in lib.extract_tool_schemas(source).items():
            entry: dict = {}
            if data.get("description"):
                entry["description"] = data["description"]
            if data.get("params"):
                entry["params"] = data["params"]
            if entry:
                tools[name] = entry
    return tools


def scan_installed_plugin_tools(plugins_root: Path, *, require_git: bool = True) -> dict:
    """扫描插件目录，提取工具描述。

    require_git=True  只扫外部安装的插件（带 .git），描述通常是英文；
    require_git=False 只扫自定义插件（无 .git），描述通常是中文。

    跳过测试目录：插件测试里常有 {"name": "Create spec"} 这类示例字典。
    """
    tools: dict = {}
    if not plugins_root.exists():
        return tools
    for plugin_dir in sorted(p for p in plugins_root.iterdir() if p.is_dir()):
        # 外部安装有两种来源：git 克隆，或从插件目录下载的快照（后者无 .git，
        # 只有 .hermes-catalog.json 记录来源仓库与版本）
        is_external = (plugin_dir / ".git").exists() or (
            plugin_dir / ".hermes-catalog.json"
        ).is_file()
        if require_git and not is_external:
            continue
        if not require_git and is_external:
            continue
        if plugin_dir.name.startswith('.') or plugin_dir.name.endswith('.disabled'):
            continue
        for py in sorted(plugin_dir.rglob("*.py")):
            parts = py.parts
            if "__pycache__" in parts or "tests" in parts or "test" in py.name:
                continue
            source = py.read_text(encoding="utf-8", errors="ignore")
            for name, data in lib.extract_tool_schemas(source).items():
                # 真实工具名只用小写字母、数字与下划线
                if not name.replace("_", "").isalnum() or not name.islower():
                    continue
                if name in tools:
                    continue
                entry: dict = {}
                if data.get("description"):
                    entry["description"] = data["description"]
                if data.get("params"):
                    entry["params"] = data["params"]
                if entry:
                    tools[name] = entry
    return tools


def scan_installed_prompts(repo: Path, workdir: Path, mapping: dict) -> dict:
    """扫描当前安装版本的提示词模块，提取英文常量。

    带斜杠的条目的路径相对 repo 根目录（如 hermes_cli/init_command 对应
    repo/hermes_cli/init_command.py），映射键取最后一段（init_command）；
    不带斜杠的条目仍从 repo/agent/ 读取。

    mapping 同时用于限定 session_rules、agent 补扫的收录范围与常量归属。
    """
    prompts: dict = {}
    for module in lib.PROMPT_MODULES:
        if "/" in module:
            module_key = module.rsplit("/", 1)[-1]
            path = repo / f"{module}.py"
        else:
            module_key = module
            path = repo / "agent" / f"{module}.py"
        if not path.exists():
            continue
        source = path.read_text(encoding="utf-8", errors="ignore")
        consts = lib.extract_prompt_consts(
            source, module_name=f"probe_{module_key}", workdir=workdir
        )
        for name, value in consts.items():
            prompts.setdefault(module_key, {})[name] = value

    # 0.23.6 起，部分提示词常量被搬到了 session_rules/turns.py；1.0.8 起，
    # _LEAN_ANCHOR_HEADING 又搬到了 agent/anchors.py。只扫固定模块会把它们
    # 误判成「已删除」，所以这里同时补扫 session_rules 与 agent 两个目录的
    # 顶层 py 文件。
    # 文件所在目录并不等于常量的逻辑归属：只接收映射表已登记且前面没扫到的
    # 名字，并归回登记它的模块；同名常量保留先扫到的版本，已有条目不覆盖。
    owners: dict[str, str | None] = {}
    for module, consts in mapping.items():
        for name in consts:
            # 跨模块重名时无法判断原始归属，宁可不收，避免归错模块。
            owners[name] = None if name in owners else module

    pending = {
        name
        for name, owner in owners.items()
        if owner is not None and name not in prompts.get(owner, {})
    }
    for dirname in ("session_rules", "agent"):
        if not pending:
            break
        extra_dir = repo / dirname
        if not extra_dir.is_dir():
            continue
        for path in sorted(extra_dir.glob("*.py")):
            if not pending:
                break
            source = path.read_text(encoding="utf-8", errors="ignore")
            # 源码里没有待补名字时跳过，避免对无关模块执行临时导入。
            if not any(name in source for name in pending):
                continue
            consts = lib.extract_prompt_consts(
                source,
                module_name=f"probe_{dirname}_{path.stem}",
                workdir=workdir,
            )
            for name, value in consts.items():
                owner = owners.get(name)
                if owner is None or name not in pending:
                    continue
                module_consts = prompts.setdefault(owner, {})
                if name not in module_consts:
                    module_consts[name] = value
                    pending.discard(name)
    return prompts


# ── 差异对比 ──────────────────────────────────────────────────────


def diff_tools(current: dict, mapping: dict) -> dict:
    """对比英文原文与映射表英文侧。"""
    added, removed, changed = [], [], []
    for name, data in current.items():
        if name not in mapping:
            added.append(name)
            continue
        old = mapping[name]
        old_en = old.get("en", "")
        new_en = data.get("description", "")
        if old_en and new_en and old_en != new_en:
            changed.append(f"{name}.description")
        old_ps = old.get("params_en", {})
        old_zh = old.get("params", {})
        for pname, pdesc in data.get("params", {}).items():
            if pname not in old_ps:
                # 官方给已有工具加了新参数，映射表里从未见过
                changed.append(f"{name}.{pname}（新参数）")
            elif pname in old_zh and old_ps[pname] != pdesc:
                # 只对已翻译的参数报英文变化；未翻译的不构成待办
                changed.append(f"{name}.{pname}")
    for name in mapping:
        if name not in current and name not in DYNAMIC_SCHEMA_TOOLS:
            removed.append(name)
    return {"added": added, "removed": removed, "changed": changed}


def diff_prompts(current: dict, mapping: dict) -> dict:
    """对比英文原文与映射表英文侧。"""
    added, removed, changed = [], [], []
    for module, consts in current.items():
        for name, value in consts.items():
            key = f"{module}.{name}"
            if module not in mapping or name not in mapping[module]:
                added.append(key)
            else:
                old_en = mapping[module][name].get("en", "")
                if old_en and old_en != value:
                    changed.append(key)
    for module, consts in mapping.items():
        for name in consts:
            if module not in current or name not in current[module]:
                removed.append(f"{module}.{name}")
    return {"added": added, "removed": removed, "changed": changed}


def report(label: str, result: dict, *, skip_anchors: bool = False) -> int:
    """打印一类差异，返回需处理的数量。"""
    added = result["added"]
    if skip_anchors:
        added = [k for k in added if k not in lib.PROMPT_ANCHORS]

    total = len(added) + len(result["removed"]) + len(result["changed"])
    if not total:
        print(f"  {label}: 无变化")
        return 0

    print(
        f"  {label}: 新增 {len(added)}，删减 {len(result['removed'])}，"
        f"内容变化 {len(result['changed'])}"
    )
    for name in added[:20]:
        print(f"      新增  {name}")
    if len(added) > 20:
        print(f"      …… 另有 {len(added) - 20} 项新增")
    for name in result["removed"][:20]:
        print(f"      删减  {name}")
    if len(result["removed"]) > 20:
        print(f"      …… 另有 {len(result['removed']) - 20} 项删减")
    for name in result["changed"][:20]:
        print(f"      变化  {name}")
    if len(result["changed"]) > 20:
        print(f"      …… 另有 {len(result['changed']) - 20} 项变化")
    return total


# ── 主流程 ────────────────────────────────────────────────────────


def main() -> int:
    parser = argparse.ArgumentParser(description="汉化映射表差异对比")
    parser.add_argument("--apply", action="store_true", help="清理删减项，补齐新增项")
    parser.add_argument("--repo", default=str(lib.REPO), help="Hermes 安装路径")
    args = parser.parse_args()

    repo = Path(args.repo)
    if not repo.exists():
        print(f"安装路径不存在：{repo}")
        return 1

    core_tools = lib.load_json(lib.CORE_TOOLS)
    plugin_tools = lib.load_json(lib.PLUGIN_TOOLS)
    custom_tools = lib.load_json(lib.CUSTOM_TOOLS)
    prompts_map = lib.load_json(lib.CORE_PROMPTS)

    if not core_tools and not plugin_tools and not custom_tools and not prompts_map:
        print("映射表不存在。")
        return 1

    print(
        f"映射表基线：核心工具 {len(core_tools)} 个，"
        f"外部插件工具 {len(plugin_tools)} 个，"
        f"自定义插件工具 {len(custom_tools)} 个，"
        f"提示词 {lib.prompt_count(prompts_map)} 段"
    )
    print()

    workdir = lib.ROOT / "_probe"
    try:
        return _run_compare(
            repo, core_tools, plugin_tools, custom_tools, prompts_map, workdir, args
        )
    finally:
        # 临时目录用完即删，不留垃圾
        shutil.rmtree(workdir, ignore_errors=True)


def _run_compare(repo, core_tools, plugin_tools, custom_tools, prompts_map, workdir, args) -> int:
    """对比差异并可选应用。"""
    cur_core = scan_installed_tools(repo)
    # 插件目录与安装目录同级：HERMES_HOME/plugins；--repo 指向别处时跟着走
    cur_plug = scan_installed_plugin_tools(repo.parent / "plugins")
    # 独立版不发布本机自建插件的映射：表不存在时不扫描，否则每次运行都会报「新增 4」。
    cur_custom = (scan_installed_plugin_tools(repo.parent / "plugins", require_git=False)
                  if lib.CUSTOM_TOOLS.exists() else {})
    cur_prompts = scan_installed_prompts(repo, workdir, prompts_map)

    print("对比当前安装版本与映射表：")
    t_core = diff_tools(cur_core, core_tools)
    t_plug = diff_tools(cur_plug, plugin_tools)
    t_custom = diff_tools(cur_custom, custom_tools)
    p_diff = diff_prompts(cur_prompts, prompts_map)
    total = (
        report("核心工具", t_core)
        + report("外部插件工具", t_plug)
        + report("自定义插件工具", t_custom)
        + report("提示词", p_diff, skip_anchors=True)
    )
    print()

    if not total:
        print("映射表与当前安装版本一致，无需维护。")
        return 0

    if args.apply:
        removed = 0
        for name in t_core["removed"]:
            core_tools.pop(name, None)
            removed += 1
        for name in t_plug["removed"]:
            plugin_tools.pop(name, None)
            removed += 1
        for name in t_custom["removed"]:
            custom_tools.pop(name, None)
            removed += 1
        for key in p_diff["removed"]:
            module, _, name = key.partition(".")
            if module in prompts_map:
                prompts_map[module].pop(name, None)
                if not prompts_map[module]:
                    prompts_map.pop(module, None)
                removed += 1

        added = 0
        for name in t_core["added"]:
            src = cur_core[name]
            core_tools[name] = {
                "en": src.get("description", ""),
                "description": "",
                "params_en": src.get("params", {}),
                "params": {},
            }
            added += 1
        for name in t_plug["added"]:
            src = cur_plug[name]
            plugin_tools[name] = {
                "en": src.get("description", ""),
                "description": "",
                "params_en": src.get("params", {}),
                "params": {},
            }
            added += 1
        for name in t_custom["added"]:
            # 自定义插件的描述本身就是中文：原文与译文都写同一段，
            # 替换时等于原文替换原文，不影响输出；
            # 将来若被改成英文，对比会立刻报「内容变化」，提醒补译。
            src = cur_custom[name]
            text = src.get("description", "")
            custom_tools[name] = {
                "en": text,
                "description": text,
                "params_en": src.get("params", {}),
                "params": dict(src.get("params", {})),
            }
            added += 1
        for key in p_diff["added"]:
            if key in lib.PROMPT_ANCHORS:
                continue  # 锚点不翻译，也不入映射表
            module, _, name = key.partition(".")
            prompts_map.setdefault(module, {})[name] = {
                "en": cur_prompts[module][name],
                "zh": "",
            }
            added += 1

        # 已有工具的新参数：补英文原文，中文留空待译
        for key in list(t_core["changed"]) + list(t_plug["changed"]):
            if not key.endswith("（新参数）"):
                continue
            full = key[: -len("（新参数）")]
            tname, _, pname = full.rpartition(".")
            for mapping, current in ((core_tools, cur_core), (plugin_tools, cur_plug)):
                if tname not in mapping or tname not in current:
                    continue
                en_desc = current[tname].get("params", {}).get(pname)
                if not en_desc:
                    continue
                mapping[tname].setdefault("params_en", {})[pname] = en_desc
                mapping[tname].setdefault("params", {})
                added += 1
                break

        lib.save_json(lib.CORE_TOOLS, core_tools)
        lib.save_json(lib.PLUGIN_TOOLS, plugin_tools)
        # 独立版不发本机自建插件的映射：表被人为删除后，--apply 不该把它重建出来。
        if lib.CUSTOM_TOOLS.exists():
            lib.save_json(lib.CUSTOM_TOOLS, custom_tools)
        lib.save_json(lib.CORE_PROMPTS, prompts_map)
        print(f"已清理 {removed} 项删减条目，补齐 {added} 项新增条目。")
        print("新增条目的中文侧为空，需补译后运行 部署汉化.py 部署。")
        return 0

    print("这是报告模式，未改动文件。")
    print("  --apply    清理删减项并补齐新增项")
    print("  补译完成后运行 部署汉化.py 部署到运行环境")
    return 0


if __name__ == "__main__":
    sys.exit(main())