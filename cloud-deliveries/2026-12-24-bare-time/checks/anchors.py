"""Texts in the kept tests that stood in the C files before a patch and don't after it: a planted fault that looks for one would find nothing.
argv: tree before, tree after"""
import ast, pathlib, sys
A, B = map(pathlib.Path, sys.argv[1:3]); C = "compiler/m2"
def texts(t): return {p.name: p.read_text() for d in ("runtime", "integration") for p in sorted((t/C/d).glob("*.[ch]"))}
def strings(f):
    names = {}
    def value(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, str): return n.value
        if isinstance(n, ast.Name): return names.get(n.id)
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
            a, b = value(n.left), value(n.right); return a + b if a is not None and b is not None else None
    tree = ast.parse(f.read_text()); out = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and value(n.value) is not None: names[n.targets[0].id] = value(n.value)
    for n in ast.walk(tree):
        v = value(n) if isinstance(n, (ast.Constant, ast.BinOp)) else None
        if v and len(v) > 12: out.add(v)
    return out
old, new = texts(A), texts(B); bad = tried = 0
for f in sorted((B/C).rglob("*.py")):
    for s in strings(f):
        for n, t in old.items():
            if t.count(s) == 1:
                tried += 1
                if new[n].count(s) != 1: bad += 1; print("LOST", f.name, n, new[n].count(s), repr(s[:150]))
print(tried, "texts found once before,", bad, "not once after")
