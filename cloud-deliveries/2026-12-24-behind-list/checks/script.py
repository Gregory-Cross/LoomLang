#!/usr/bin/env python3
"""script.py NEW_FOLDER TREE...    behind.py on clones that hold the whole list with different answers: all, A alone, B alone, A then B, B then A. Then planted faults, each of
which must stop it. The first tree must have the page COMPILE.md."""
import json, re, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent; T = Path(sys.argv[1]).resolve(); T.mkdir(); trees = [Path(x).resolve() for x in sys.argv[2:]]; bad = []
def go(source, name, *more, script=HERE):
    p = subprocess.run([sys.executable, "-B", str(script / "behind.py"), str(source), str(T / name), *more], capture_output=True, text=True, encoding="utf-8"); return p.returncode, p.stdout + p.stderr
def tree(name): return subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=T / name, capture_output=True, text=True).stdout.strip()
def note(ok, *words): print("ok  " if ok else "FAIL", *words, flush=True); ok or bad.append(words)
def whole(t):
    n = t.name; r = [go(t, n + "-all"), go(t, n + "-A", "--only", "A"), go(t, n + "-B", "--only", "B")]; r += [go(T / (n + "-A"), n + "-AB", "--only", "B"), go(T / (n + "-B"), n + "-BA", "--only", "A")]
    left = "37-note-page: left out" in r[0][1]; names = lambda a, b: subprocess.run(["git", "diff", "--name-only", tree(a), tree(b)], cwd=T / (n + "-all"), capture_output=True, text=True).stdout.split()
    same = len({tree(n + x) for x in ("-all", "-AB", "-BA")}) == 1
    return (all(c == 0 and "All in." in s for c, s in r) and same and "left out, check_pins" in r[3][1] and all(x.startswith("reference/lean/") for x in names(n + "-all", n + "-A")) and not any(x.startswith("reference/lean/") for x in names(n + "-all", n + "-B")),
            n, "page left out" if left else "with the page", tree(n + "-all"), "" if same else [s[-300:] for _, s in r])
def fault(k):
    name, change, want = FAULTS[k]; d = T / ("script%d" % k); shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("results", "checks")); src = T / ("source%d" % k)
    subprocess.run(["git", "clone", "-q", str(trees[0]), str(src)], check=True); change(d, src); c, s = go(src, "out%d" % k, script=d); return c == 1 and want in s and "Traceback" not in s, "planted:", name, "" if want in s else s[-300:]
def resealed(d, step, f):
    p = d / "series" / (step + ".patch"); raw = f(p.read_bytes()); p.write_bytes(raw); plan = json.loads((d / "plan.json").read_text(encoding="utf-8")); import hashlib
    for r in plan: r["sha256"] = hashlib.sha256(raw).hexdigest() if r["name"] == step else r["sha256"]
    (d / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
def commit(src): subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x", "commit", "-qam", "x"], cwd=src, check=True)
def edit(f): return lambda d, src: ((src / f).write_text((src / f).read_text(encoding="utf-8") + "\n", encoding="utf-8"), commit(src))
def new_file(path, text): return lambda d, src: resealed(d, "33-pins", lambda raw: raw + ("diff --git a/%s b/%s\nnew file mode 100644\nindex %s..%s\n--- /dev/null\n+++ b/%s\n@@ -0,0 +1 @@\n+%s\n" % (path, path, "0" * 40, blob(text), path, text)).encode())
def blob(text): import hashlib; b = (text + "\n").encode(); return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
FAULTS = [("a patch with the line ends of Windows", lambda d, s: (p := d / "series/36-run-note-mends.patch").write_bytes(p.read_bytes().replace(b"\n", b"\r\n")), "its digest differs"),
          ("a file of A was changed since", edit("compiler/linux-compile.py"), "isn't the file that the patch was made for"), ("a file of B was changed since", edit("reference/lean/E4/LoomE4/Decode.lean"), "isn't the file that the patch was made for"),
          ("a file that Python made comes along, as in the patch delivered for A", new_file("compiler/__pycache__/x.cpython-313.pyc", "x"), "is no text that somebody wrote"),
          ("an address comes along", new_file("compiler/x.txt", "somebody" + "@" + "example.org"), "with an address"), ("a patch too few", lambda d, s: (d / "series/42-file-size.patch").unlink(), "doesn't name the same patches"),
          ("the whole list isn't there", lambda d, s: subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x", "rm", "-qr", "compiler/linux-compile.py"], cwd=s, check=True) and commit(s), "the whole list isn't in SOURCE")]
with ThreadPoolExecutor(2) as ex:
    for r in [*ex.map(whole, trees), *ex.map(fault, range(len(FAULTS)))]: note(*r)
print("all as due" if not bad else "%d FAIL" % len(bad)); sys.exit(bool(bad))
