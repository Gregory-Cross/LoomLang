"""plant8.py EIGHT.py E3-SHELF OUT [N...]: makes the weakenings of eight.py in kept copies of a built folder and builds them."""
import sys, shutil, subprocess, os, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
src = Path(sys.argv[1]).read_text(); shelf = Path(sys.argv[2]).resolve(); out = Path(sys.argv[3]).resolve(); which = list(map(int, sys.argv[4:])) or range(1, 9)
sys.argv = ["eight.py", str(shelf), "-"]
ns = {}; exec(src[:src.index("def run(args, cwd)")], ns)
def one(i):
    plant, title = ns["ALL"][i - 1]; root = out / f"w{i}"; t0 = time.time()
    if root.exists(): shutil.rmtree(root)
    shutil.copytree(shelf.parent, root / "reference/lean"); shutil.copytree(shelf.parents[2] / "examples", root / "examples")
    p = root / "reference/lean/E3-shelf"; plant(p)
    q = subprocess.run(["lake", "build"], cwd=p, capture_output=True, text=True, env={**os.environ, "LEAN_NUM_THREADS": "1"})
    s = q.stdout + q.stderr
    return f"{i} exit {q.returncode} warnings {s.count('warning:')} {time.time()-t0:.0f}s {title}" + ("\n" + s[-800:] if q.returncode else "")
with ThreadPoolExecutor(4) as e:
    for r in e.map(one, which): print(r, flush=True)
