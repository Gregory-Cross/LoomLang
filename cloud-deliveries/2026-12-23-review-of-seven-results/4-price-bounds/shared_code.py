"""What A and B share: imports, and for each pair of functions with the same task the likeness of their syntax trees (names and constants removed / kept), 1 = equal."""
import ast, difflib, os
F = os.environ["FINAL"]
src = {n: open("%s/%s.py" % (F, n)).read() for n in ("guard_io", "kernel_a", "kernel_b", "checker_a", "checker_b", "proposer", "safe_cli")}
tr = {n: ast.parse(s) for n, s in src.items()}
for n, t in tr.items(): print(n, "imports", [ast.unparse(x) for x in ast.walk(t) if isinstance(x, (ast.Import, ast.ImportFrom))])
def fun(m, q):
    b = tr[m].body
    for p in q.split("."): f = [x for x in b if isinstance(x, (ast.FunctionDef, ast.ClassDef)) and x.name == p][0]; b = f.body
    return f
def toks(f, names):
    return [type(x).__name__ + (":" + str(getattr(x, "id", getattr(x, "attr", getattr(x, "value", "")) if not isinstance(x, ast.Constant) else x.value)) if names and isinstance(x, (ast.Name, ast.Attribute, ast.Constant)) else "") for x in ast.walk(f)]
P = [("checker_a.verify", "checker_b.verify"), ("kernel_a.charge_shape", "kernel_b.cost"), ("kernel_a.values", "kernel_b.pool_value"), ("kernel_a.widths_only", "kernel_b.blur"), ("kernel_a.width", "kernel_b.hs"), ("kernel_a.join", "kernel_b.hull"), ("kernel_a.plus", "kernel_b.seqadd"),
     ("kernel_a.matches", "kernel_b.pmatch"), ("kernel_a.prim", "kernel_b.arith"), ("kernel_a.getop", "kernel_b.fetch"), ("kernel_a.lengthop", "kernel_b.size"), ("kernel_a.Engine.definition", "kernel_b.Kernel.body"), ("kernel_a.Engine.expr", "kernel_b.Kernel.ex"), ("kernel_a.overall", "kernel_b.bound"), ("kernel_a.start_args", "kernel_b.start_domain")]
for a, b in P:
    x, y = fun(*a.split(".", 1)), fun(*b.split(".", 1)); r = [difflib.SequenceMatcher(None, toks(x, n), toks(y, n), autojunk=False).ratio() for n in (False, True)]
    print("%-28s %-24s form %.2f  form and names %.2f" % (a, b, *r))
a = [l.strip() for l in src["checker_a"].splitlines() if len(l.strip()) > 8]; b = [l.strip() for l in src["checker_b"].splitlines()]; print("lines of checker_a that stand word for word in checker_b:", sum(l in b for l in a), "of", len(a))
a = {l.strip() for l in src["kernel_a"].splitlines() if len(l.strip()) > 25}; print("same for the kernels:", [l for l in map(str.strip, src["kernel_b"].splitlines()) if l in a])
