# -*- coding: utf-8 -*-
"""Read-only audit: object resolution by short name / partial path in Maya cmds code.

Rules were calibrated against Maya 2027 behaviour (see probe_duplicate_names.py):
  * cmds.ls("ctrl")            -> ['B|ctrl', 'A|ctrl']   (all matches, partial paths)
  * cmds.getAttr("ctrl.tx")    -> [0.0, 0.0]             (silently a LIST)
  * cmds.connectAttr("ctrl.tx", ...) -> connects ONE arbitrary node, no error
  * cmds.setAttr/select/delete/parent/listRelatives/nodeType/xform/... -> hard error
  * cmds.objExists("ctrl")     -> True                   (bad gate)
  * MSelectionList.add("ctrl") -> kInvalidParameter

Usage:
    mayapy scan_names.py <root> --json out.json --csv out.csv --md out.md
"""
import argparse
import ast
import csv
import io
import json
import os
import sys

# cmds functions whose positional args are node / plug names
NODE_ARGS = {
    "ls": (0,),
    "objExists": (0,),
    "nodeType": (0,),
    "listRelatives": (0,),
    "listConnections": (0,),
    "listAttr": (0,),
    "listHistory": (0,),
    "listFuture": (0,),
    "select": (0,),
    "setAttr": (0,),
    "getAttr": (0,),
    "connectAttr": (0, 1),
    "disconnectAttr": (0, 1),
    "parent": (0, 1),
    "group": (0,),
    "delete": (0,),
    "rename": (0,),
    "duplicate": (0,),
    "xform": (0,),
    "move": (0,),
    "rotate": (0,),
    "scale": (0,),
    "addAttr": (0,),
    "deleteAttr": (0,),
    "lockNode": (0,),
    "makeIdentity": (0,),
    "pointConstraint": (0,),
    "orientConstraint": (0,),
    "parentConstraint": (0,),
    "scaleConstraint": (0,),
    "aimConstraint": (0,),
    "poleVectorConstraint": (0,),
}

# node comes in a keyword argument
KEYWORD_NODE_ARGS = {"attributeQuery": ("n", "node")}

# Maya's own single-instance nodes
DEFAULT_NODES = {
    "persp", "top", "front", "side", "time1", "sequenceManager1",
    "defaultRenderGlobals", "defaultLightSet", "defaultObjectSet",
    "initialShadingGroup", "initialParticleSE", "lambert1",
    "particleCloud1", "shaderGlow1", "defaultTextureList1", "lightList1",
    "renderPartition", "hardwareRenderingGlobals", "defaultViewColorManager",
    "hyperShadePrimaryNodeEditorSavedTabsInfo",
}

# Maya 2027: these pick one node silently instead of raising
SILENT_FUNCS = {"getAttr", "connectAttr", "disconnectAttr", "objExists"}

NS = {"cmds", "mc", "maya.cmds", "openMayaCmds"}


def chain(node):
    parts = []
    cur = node
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if isinstance(cur, ast.Name):
        parts.append(cur.id)
        return ".".join(reversed(parts))
    return None


def short_expr(src, limit=120):
    s = " ".join((src or "").split())
    return s if len(s) <= limit else s[:limit - 3] + "..."


class FuncCtx(object):
    def __init__(self, fn, helpers):
        self.fn = fn
        self.helpers = helpers
        self.assign = {}
        for n in ast.walk(fn):
            if isinstance(n, ast.Assign):
                for t in n.targets:
                    if isinstance(t, ast.Name):
                        self.assign.setdefault(t.id, n.value)


class Visitor(object):
    def __init__(self, path, src):
        self.path = path
        self.src = src
        self.hits = {}      # (line, func) -> record

    # ---------------- name-expression classification ----------------
    def classify(self, expr, ctx, depth=0):
        if depth > 4:
            return "unknown", ""
        if expr is None:
            return "no_arg", ""

        if isinstance(expr, ast.Constant) and isinstance(expr.value, str):
            v = expr.value
            if "|" in v:
                return "full", v
            if "*" in v or "?" in v or "[" in v:
                return "pattern", v            # multi-match by design
            if ":" in v:
                return "ns_qualified", v
            if v.split(".")[0] in DEFAULT_NODES:
                return "safe_default", v
            return "short_literal", v

        built = self.built_parts(expr)
        if built is not None:
            texts, exprs = built
            joined = "".join(texts)
            if "|" in joined and not exprs:
                return "full", joined
            if len(exprs) == 1:
                kind, detail = self.classify(exprs[0], ctx, depth + 1)
                if kind == "short_literal":
                    return "short_built", short_expr(joined or detail)
                return kind, detail
            if exprs and ("." in joined or any(t.startswith(".") for t in texts)):
                kind, detail = self.classify(exprs[0], ctx, depth + 1)
                if kind == "short_literal":
                    return "short_built", short_expr(joined)
                return kind, detail
            return "short_built", short_expr(joined)

        if isinstance(expr, ast.Subscript):
            base = expr.value
            while isinstance(base, ast.BoolOp) and base.values:
                base = base.values[0]
            if isinstance(base, ast.Call):
                f = self.cmds_func(base)
                if f == "ls":
                    if self.ls_is_long(base):
                        return "ls_first", "ls(long=True)[0]（仍是任取）"
                    return "ls_first", "ls()[0]"
            return self.classify(base, ctx, depth + 1)

        if isinstance(expr, ast.Call):
            f = self.cmds_func(expr)
            if f == "ls":
                if self.ls_is_long(expr):
                    return "long_query", "ls(long=True)"
                return "short_derived", "ls()"
            callee = (f or chain(expr.func) or "").split(".")[-1]
            if callee in ctx.helpers:
                return "safe_helper", callee
            if callee in ("listRelatives", "listConnections", "duplicate",
                          "instance", "polyCube", "polySphere", "createNode"):
                has_full = any(k.arg == "fullPath" and getattr(k.value, "value", None) is True
                               for k in expr.keywords)
                if not has_full:
                    return "short_derived", callee + "()"
            return "unknown", "call:" + (f or chain(expr.func) or "?")

        if isinstance(expr, ast.Name):
            if expr.id in ctx.assign:
                return self.classify(ctx.assign[expr.id], ctx, depth + 1)
            return "param", expr.id

        if isinstance(expr, ast.Attribute):
            return "unknown", chain(expr) or "attr"

        if isinstance(expr, (ast.List, ast.Tuple)):
            if not expr.elts:
                return "no_arg", ""
            kinds = [self.classify(e, ctx, depth + 1)[0] for e in expr.elts]
            if all(k in ("full", "long_derived", "long_query", "safe_default",
                         "safe_helper", "ls_first_long") for k in kinds):
                return "full", "list"
            if any(k in ("short_literal", "short_built", "ls_first") for k in kinds):
                return "short_literal", "list"
            return "unknown", "list"

        return "unknown", type(expr).__name__

    def built_parts(self, expr):
        texts, exprs = [], []
        if isinstance(expr, ast.JoinedStr):
            for v in expr.values:
                if isinstance(v, ast.Constant):
                    texts.append(str(v.value))
                elif isinstance(v, ast.FormattedValue):
                    exprs.append(v.value)
            return texts, exprs
        if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Add):
            def is_str(n):
                return isinstance(n, ast.Constant) and isinstance(n.value, str)
            if not (is_str(expr.left) or is_str(expr.right)
                    or self.built_parts(expr.left) is not None
                    or self.built_parts(expr.right) is not None):
                return None
            for side in (expr.left, expr.right):
                sub = self.built_parts(side)
                if sub is not None:
                    texts += sub[0]
                    exprs += sub[1]
                elif is_str(side):
                    texts.append(side.value)
                else:
                    exprs.append(side)
            return texts, exprs
        if isinstance(expr, ast.BinOp) and isinstance(expr.op, ast.Mod):
            if isinstance(expr.left, ast.Constant) and isinstance(expr.left.value, str):
                texts.append(expr.left.value)
                right = expr.right
                if isinstance(right, ast.Tuple):
                    exprs.extend(right.elts)
                else:
                    exprs.append(right)
                return texts, exprs
        if isinstance(expr, ast.Call) and chain(expr.func) == "str.format":
            recv = expr.func.value
            if isinstance(recv, ast.Constant) and isinstance(recv.value, str):
                texts.append(recv.value)
                exprs.extend(expr.args)
                return texts, exprs
        return None

    @staticmethod
    def ls_is_long(call):
        for kw in call.keywords:
            if kw.arg in ("long", "l") and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                return True
        return False

    @staticmethod
    def cmds_func(call):
        ch = chain(call.func)
        if not ch:
            return None
        parts = ch.split(".")
        if len(parts) >= 2 and (".".join(parts[:-1]) in NS or ".".join(parts[:-1]).endswith(".cmds")):
            return parts[-1]
        return None

    # ---------------- walk ----------------
    def run(self):
        tree = ast.parse(self.src, filename=self.path)
        helpers = set()
        for n in ast.walk(tree):
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name.startswith("_"):
                body = ast.get_source_segment(self.src, n) or ""
                if "long=True" in body and ("ambiguous" in body or "候選" in body):
                    helpers.add(n.name)

        for fn in [n for n in ast.walk(tree)
                   if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
            ctx = FuncCtx(fn, helpers)
            for call in ast.walk(fn):
                if not isinstance(call, ast.Call):
                    continue
                fname = self.cmds_func(call)
                positions = NODE_ARGS.get(fname, ()) if fname else ()

                if isinstance(call.func, ast.Attribute) and call.func.attr == "add":
                    holder = chain(call.func.value) or ""
                    if "MSelectionList" in holder and call.args:
                        positions = (0,)
                        fname = "MSelectionList.add"

                for pos in positions:
                    expr = call.args[pos] if len(call.args) > pos else None
                    kind, detail = self.classify(expr, ctx)
                    if kind == "no_arg":
                        continue
                    self.add(fname, call, pos, kind, detail)

                if fname is None and chain(call.func) == "cmds.attributeQuery":
                    for kw in call.keywords:
                        if kw.arg in KEYWORD_NODE_ARGS["attributeQuery"]:
                            kind, detail = self.classify(kw.value, ctx)
                            if kind != "no_arg":
                                self.add("attributeQuery", call, -1, kind, detail)

            # `cmds.ls(...)[0]` anywhere (also inside assignments)
            for sub in ast.walk(fn):
                if not isinstance(sub, ast.Subscript):
                    continue
                base = sub.value
                while isinstance(base, ast.BoolOp) and base.values:
                    base = base.values[0]
                if isinstance(base, ast.Call) and self.cmds_func(base) == "ls":
                    self.add("ls()[0]", base, 0,
                             "ls_first_long" if self.ls_is_long(base) else "ls_first",
                             "ls(...)[0]")

    def add(self, fname, call, pos, kind, detail):
        cls, reason = self.judge(fname, kind)
        if fname == "ls" and self.ls_is_long(call):
            cls, reason = "safe", "long=True 回完整路徑清單"
        if fname == "ls()[0]":
            cls = "broken"
            reason = ("ls(...)[0] 重名時靜默挑第一筆（long=True 也只是長路徑的任取）"
                      if kind == "ls_first_long" else "ls(...)[0] 重名時靜默挑第一筆")
        key = (call.lineno, fname)
        rec = self.hits.get(key)
        if rec is None:
            rec = self.hits[key] = {
                "file": self.path,
                "line": call.lineno,
                "func": fname,
                "positions": set(),
                "kind": kind,
                "detail": detail,
                "class": cls,
                "reason": reason,
                "code": short_expr(ast.get_source_segment(self.src, call)),
            }
        rec["positions"].add(pos)
        order = {"broken": 3, "possible": 2, "safe": 1}
        if order[cls] > order[rec["class"]]:
            rec["class"], rec["kind"], rec["reason"] = cls, kind, reason

    @staticmethod
    def judge(fname, kind):
        """Return (class, reason). Kind first, then what the command does with a
        name that matches more than one node (measured on Maya 2027)."""
        if kind in ("full", "long_derived", "long_query", "safe_default",
                    "safe_helper", "pattern", "ls_first_long"):
            return "safe", "名稱唯一（完整路徑／long=True／單一內建節點／已判重名）"
        if kind == "ns_qualified":
            return "possible", "namespace 限定名，跨 namespace 仍可能撞名"
        if kind in ("param", "unknown", "short_derived"):
            why = "參數／屬性來源，無法靜態證明唯一"
            if kind == "short_derived":
                why = "來源 API 預設回短名（未帶 fullPath／long=True）"
            return "possible", why
        if fname == "ls":
            return "possible", "ls 本身回全部候選；用 [0] 或當存在性判斷才出錯"
        # short_literal / short_built / ls_first
        if fname in SILENT_FUNCS:
            return "broken", "重名時靜默取錯（Maya 不報錯）"
        if kind == "ls_first":
            return "broken", "ls() 取 [0]，重名時靜默挑第一筆"
        return "broken", "重名時整個指令報錯，工具中途失敗"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--json")
    ap.add_argument("--csv")
    a = ap.parse_args()

    rows, skipped = [], []
    for dirpath, dirnames, filenames in os.walk(a.root):
        dirnames[:] = [d for d in dirnames if d not in ("__pycache__", ".git")]
        for fn in sorted(filenames):
            if not fn.endswith(".py"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, a.root).replace("\\", "/")
            try:
                with io.open(full, encoding="utf-8", errors="replace") as fh:
                    src = fh.read()
                v = Visitor(rel, src)
                v.run()
                rows += list(v.hits.values())
            except SyntaxError as e:
                skipped.append((rel, str(e)))

    for r in rows:
        r["positions"] = ",".join(str(p) for p in sorted(r["positions"]))

    print("call sites:", len(rows))
    for c in ("broken", "possible", "safe"):
        print("  %-9s %d" % (c, sum(1 for r in rows if r["class"] == c)))
    print("kind breakdown:")
    for k in sorted({r["kind"] for r in rows}):
        print("  %-14s %d" % (k, sum(1 for r in rows if r["kind"] == k)))
    if skipped:
        print("skipped:", skipped)

    if a.json:
        with io.open(a.json, "w", encoding="utf-8") as fh:
            json.dump(rows, fh, ensure_ascii=False, indent=1)
    if a.csv:
        with io.open(a.csv, "w", encoding="utf-8-sig", newline="") as fh:
            cols = ["file", "line", "func", "positions", "class", "kind", "detail", "reason", "code"]
            w = csv.DictWriter(fh, fieldnames=cols)
            w.writeheader()
            for r in rows:
                w.writerow({k: r[k] for k in cols})


if __name__ == "__main__":
    main()
