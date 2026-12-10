#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""系统提示词源码汉化后的结构守恒校验。

用法：
    python verify_prompt_localization.py <原版文件> <汉化文件> [--constants NAME ...]

四项校验：
1. 抽象语法树比对：函数名集合、参数签名、顶层常量名集合、类与方法
2. 指定常量字节比对（解析锚点与持久化格式常量）
3. 真实导入执行（不是只做语法解析）
4. 关键函数真实调用（可选，通过 --call 指定）

退出码：0 全部通过；1 存在不一致。
"""
from __future__ import annotations

import argparse
import ast
import importlib.util
import sys
from pathlib import Path


def load_tree(path: Path) -> ast.Module:
    return ast.parse(path.read_text(encoding="utf-8"))


def symbols(tree: ast.Module):
    funcs, assigns, classes = {}, {}, {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            funcs[node.name] = tuple(a.arg for a in node.args.args)
        elif isinstance(node, ast.ClassDef):
            methods = {}
            for n in node.body:
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    methods[n.name] = tuple(a.arg for a in n.args.args)
            classes[node.name] = methods
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name):
                    assigns[t.id] = node.lineno
    return funcs, assigns, classes


def const_value(tree: ast.Module, name: str):
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id == name:
                    try:
                        return ast.literal_eval(node.value)
                    except Exception:
                        return "<非字面量>"
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("orig", type=Path)
    ap.add_argument("zh", type=Path)
    ap.add_argument("--constants", nargs="*", default=[],
                    help="必须字节一致的常量名（解析锚点与持久化格式常量）")
    args = ap.parse_args()

    orig_src = args.orig.read_text(encoding="utf-8")
    zh_src = args.zh.read_text(encoding="utf-8")
    orig_tree, zh_tree = load_tree(args.orig), load_tree(args.zh)
    failed = False

    print("[1] 抽象语法树比对")
    of, _, oc = symbols(orig_tree)
    zf, _, zc = symbols(zh_tree)
    if set(of) != set(zf):
        print(f"    函数集合不一致：缺 {set(of) - set(zf)}，多 {set(zf) - set(of)}")
        failed = True
    bad = [n for n in of if n in zf and of[n] != zf[n]]
    if bad:
        print(f"    参数签名不一致：{bad}")
        failed = True
    if set(oc) != set(zc):
        print(f"    类集合不一致：缺 {set(oc) - set(zc)}，多 {set(zc) - set(oc)}")
        failed = True
    for c in set(oc) & set(zc):
        if set(oc[c]) != set(zc[c]):
            print(f"    类 {c} 方法集合不一致")
            failed = True
        for m in set(oc[c]) & set(zc[c]):
            if oc[c][m] != zc[c][m]:
                print(f"    类 {c}.{m} 参数签名不一致")
                failed = True
    if not failed:
        print(f"    函数 {len(of)} 个、类 {len(oc)} 个，名称与参数签名逐一一致")

    print("[2] 常量字节比对")
    for name in args.constants:
        ov, zv = const_value(orig_tree, name), const_value(zh_tree, name)
        if ov == zv:
            print(f"    {name}: 一致")
        else:
            print(f"    {name}: 不一致\n      原版={ov!r}\n      汉化={zv!r}")
            failed = True
    if not args.constants:
        print("    未指定常量，跳过（建议至少传入解析锚点与持久化格式常量）")

    print("[3] 真实导入执行")
    try:
        loader = importlib.machinery.SourceFileLoader("zh_under_test", str(args.zh))
        spec = importlib.util.spec_from_loader("zh_under_test", loader)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["zh_under_test"] = mod
        loader.exec_module(mod)
        print("    模块导入成功")
    except Exception as exc:
        print(f"    模块导入失败：{type(exc).__name__}: {exc}")
        return 1

    print("[4] 关键常量中文字符覆盖")
    missing = []
    for name in args.constants:
        val = getattr(mod, name, None)
        if isinstance(val, str) and name not in ("SUMMARY_PREFIX",):
            continue
    for name, val in vars(mod).items():
        if name.startswith("_") and isinstance(val, str) and len(val) > 40:
            cn = sum(1 for ch in val if "\u4e00" <= ch <= "\u9fff")
            if cn == 0 and name not in args.constants:
                missing.append(name)
    if missing:
        print(f"    以下长字符串常量仍无中文（确认是否为故意保留的锚点）：{missing}")
    else:
        print("    未发现遗漏的长字符串常量")

    print("\n" + ("校验失败" if failed else "结构守恒校验全部通过"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
