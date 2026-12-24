"""Takes one statement at a time out of bring.py and runs test_bring.py; survivors again with the evaluator. usage: lines.py CLONE EVALUATOR WORK"""
import ast, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R, EV, W = sys.argv[1:]; src = Path(R, "examples/bring.py").read_text(); L = src.splitlines(); tree = ast.parse(src)
sites = [n for n in ast.walk(tree) if isinstance(n, (ast.Expr, ast.Assign, ast.AugAssign)) and not (isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant))]
sites = [n for n in sites if n.lineno == n.end_lineno]
def text(n): b = L[n.lineno-1].encode(); return b[n.col_offset:n.end_col_offset].decode()
def cut(n):
    M = L[:]; b = M[n.lineno-1].encode(); M[n.lineno-1] = (b[:n.col_offset] + b"pass" + b[n.end_col_offset:]).decode(); return "\n".join(M) + "\n"
def test(n, ev):
    with tempfile.TemporaryDirectory(dir=W) as t:
        shutil.copytree(Path(R, "examples"), Path(t, "examples")); Path(t, "examples/bring.py").write_text(cut(n) if n else src)
        try: return subprocess.run([sys.executable, "-B", "examples/test_bring.py", *([EV] if ev else [])], cwd=t, capture_output=True, timeout=200).returncode
        except subprocess.TimeoutExpired: return 99
assert test(None, False) == 0
with ThreadPoolExecutor(4) as p: r = list(p.map(lambda n: test(n, False), sites))
left = [n for n, x in zip(sites, r) if x == 0]
with ThreadPoolExecutor(2) as p: r2 = list(p.map(lambda n: test(n, True), left))
print(len(sites), "statements taken out one at a time,", len(sites)-sum(x == 0 for x in r2), "noticed; unseen:")
for n, x in zip(left, r2):
    if x == 0: print(f"  line {n.lineno}: {text(n)[:170]}")
