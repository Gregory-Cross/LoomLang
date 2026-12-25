#!/usr/bin/env python3
"""Changes that nobody thought of: every constant of ev.py up and down by one, every comparison its neighbours, every condition dropped or one of its parts.
python3 generic.py FOLDER-OF-THE-SET [PART OF-PARTS] [--extra STARTS.jsonl]        prints what no start notices"""
import ast, copy, sys
import trials
tree = ast.parse(trials.SRC)
SWAP = {ast.Lt: [ast.LtE], ast.LtE: [ast.Lt], ast.Gt: [ast.GtE], ast.GtE: [ast.Gt], ast.Eq: [ast.NotEq, ast.GtE, ast.LtE], ast.NotEq: [ast.Eq]}
def variants():
    nodes = [n for n in ast.walk(tree)]
    parent = {c: p for p in nodes for c in ast.iter_child_nodes(p)}
    for n in nodes:
        if not hasattr(n, "lineno"): continue
        def give(what, change, undo):
            change()
            try: yield (f"{n.lineno}", what, ast.unparse(tree))
            finally: undo()
        if isinstance(n, ast.Constant) and type(n.value) is int:
            v = n.value
            for z in (v + 1, v - 1): yield from give(f"{v} -> {z}", lambda: setattr(n, "value", z), lambda: setattr(n, "value", v))
        if isinstance(n, ast.Compare) and type(n.ops[0]) in SWAP:
            op = n.ops[0]
            for z in SWAP[type(op)]: yield from give(f"{type(op).__name__} -> {z.__name__}", lambda: n.ops.__setitem__(0, z()), lambda: n.ops.__setitem__(0, op))
        if isinstance(n, ast.BoolOp):
            old = list(n.values)
            for i, x in enumerate(old): yield from give(f"without `{ast.unparse(x)[:70]}`", lambda: setattr(n, "values", old[:i] + old[i + 1:]) if len(old) > 2 else setattr(n, "values", [old[1 - i]] * 2), lambda: setattr(n, "values", old))
        if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") in ("need", "members"):
            old = n.value; yield from give(f"no `{ast.unparse(old)[:90]}`", lambda: setattr(n, "value", ast.Constant(0)), lambda: setattr(n, "value", old))
        if isinstance(n, ast.If):
            old = n.test
            for z in (0, 1): yield from give(f"if {z} for `{ast.unparse(old)[:70]}`", lambda: setattr(n, "test", ast.Constant(z)), lambda: setattr(n, "test", old))
        if isinstance(n, ast.IfExp):
            old = n.test
            for z in (0, 1): yield from give(f"{z} if for `{ast.unparse(old)[:70]}`", lambda: setattr(n, "test", ast.Constant(z)), lambda: setattr(n, "test", old))
if __name__ == "__main__":
    k, of = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 and sys.argv[2].isdigit() else (0, 1)
    trials.DOCS = trials.load(); trials.MANY = 2; text = {}
    ms = []
    for i, (line, what, src) in enumerate(variants()):
        if i % of == k: text[f"{line}#{i}"] = src; ms.append((f"{line}#{i}", what, "", "observer"))
    trials.changed = lambda m: text[m[0]]
    rows = trials.run(ms)
    lines = trials.SRC.split("\n"); none = [r for r in rows if r[2] == 0]
    print(len(rows), "changes,", len(none), "that nothing notices,", sum(r[2] == 1 for r in rows), "that one start notices")
    for r in none: print(r[0].split("#")[0], "|", r[1], "|", lines[int(r[0].split("#")[0]) - 1].strip()[:150])
