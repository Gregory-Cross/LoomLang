"""Switch off one `need` of certify.py at a time and run test_certify.py. Which are noticed?  python weaken.py FIRST STEP   LOOM_REPO: a copy with the patch applied is made in LOOM_WORK."""
import ast, os, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent
SOURCE = (HERE.parent / "certify/certify.py").read_text()
WORK = Path(os.environ["LOOM_WORK"]) / ("weak" + sys.argv[1])
shutil.rmtree(WORK, ignore_errors=True)
places = [n for n in ast.walk(ast.parse(SOURCE)) if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") == "need"]


def one(k):
    n, lines = places[k], SOURCE.split("\n")
    first = lines[n.lineno - 1]
    # the condition is still evaluated, so what it reads ahead is read
    lines[n.lineno - 1] = first[:n.col_offset] + "(lambda *x: None)(" + first[n.col_offset + 5:]
    at = WORK / str(k)
    shutil.copytree(Path(os.environ["LOOM_REPO"]) / "compiler/m2", at / "compiler/m2", ignore=shutil.ignore_patterns("frozen", "integration"))
    (at / "compiler/m2/development/certify.py").write_text("\n".join(lines))
    shutil.copy(HERE.parent / "certify/test_certify.py", at / "compiler/m2/development")
    p = subprocess.run([sys.executable, "-B", at / "compiler/m2/development/test_certify.py", "-f"], capture_output=True, text=True)
    shutil.rmtree(at)
    return p.returncode != 0, n.lineno, first.strip()[:140]


with ThreadPoolExecutor(2) as pool:
    rows = list(pool.map(one, range(int(sys.argv[1]), len(places), int(sys.argv[2]))))
print(len(rows), "checks, switched off one at a time; noticed by the tests:", sum(r[0] for r in rows))
for seen, line, what in sorted(rows, key=lambda r: r[1]):
    if not seen:
        print("not noticed", line, what)
