#!/usr/bin/env python3
"""script.py MAIN NEW_FOLDER    fit.py on a clone MAIN of main: each part alone, two, three, and one after another in every order; the trees must agree. Then planted faults, each of which must stop it."""
import hashlib, itertools, json, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE = Path(__file__).resolve().parent.parent; M, T = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(); T.mkdir(); bad = []
def go(source, name, only, script=HERE, folder=None):
    p = subprocess.run([sys.executable, "-B", str(script / "fit.py"), str(source), str(folder or T / name), "--only", only], capture_output=True, text=True, encoding="utf-8"); return p.returncode, p.stdout + p.stderr
def tree(name): return subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=T / name, capture_output=True, text=True).stdout.strip()
def note(ok, *w): print("ok  " if ok else "FAIL", *w, flush=True); ok or bad.append(w)
def chain(parts):
    at = M
    for i in range(len(parts)):
        name = "then-" + "-".join(parts[:i + 1]) + ("" if i + 1 == len(parts) else "-of-" + "".join(parts)); c, s = go(at, name, parts[i]); at = T / name
        if c or "All in." not in s: return name, "STOPPED " + s[-300:]
    return "".join(sorted("".join(parts))), tree(at.name)
def resealed(d, step, f):
    p = d / "series" / (step + ".patch"); raw = f(p.read_bytes()); p.write_bytes(raw); plan = json.loads((d / "plan.json").read_text(encoding="utf-8"))
    for r in plan: r["sha256"] = hashlib.sha256(raw).hexdigest() if r["name"] == step else r["sha256"]
    (d / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
def commit(s): subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x", "commit", "-qam", "x"], cwd=s, check=True)
def edit(f): return lambda d, s: ((s / f).write_bytes((s / f).read_bytes() + b"\n"), commit(s))
def new_file(step, path, text):
    b = (text + "\n").encode(); h = hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()
    return lambda d, s: resealed(d, step, lambda raw: raw + ("diff --git a/%s b/%s\nnew file mode 100644\nindex %s..%s\n--- /dev/null\n+++ b/%s\n@@ -0,0 +1 @@\n+%s\n" % (path, path, "0" * 40, h, path, text)).encode())
FAULTS = [("a patch with the line ends of Windows", "A", lambda d, s: (p := d / "series/43-run-note-mends.patch").write_bytes(p.read_bytes().replace(b"\n", b"\r\n")), "its digest differs"),
          ("a file of A was changed since", "A", edit("compiler/linux-compile.py"), "isn't the file that the patch was made for"), ("a file of B was changed since", "B", edit("reference/lean/E4-shelf/checks/fingerprints.txt"), "isn't the file that the patch was made for"),
          ("a file of C was changed since", "C", edit("reference/lean/WHAT-IS-CHECKED.md"), "isn't the file that the patch was made for"),
          ("a file that Python made comes along", "A", new_file("41-without-list", "compiler/__pycache__/x.cpython-313.pyc", "x"), "is no text that somebody wrote"),
          ("an address comes along", "C", new_file("66-pages", "docs/x.txt", "somebody" + "@" + "example.org"), "with an address"), ("a patch too few", "B", lambda d, s: (d / "series/55-file-size.patch").unlink(), "doesn't name the same patches"),
          ("main without the eight patches", "C", lambda d, s: (subprocess.run(["git", "rm", "-q", "reference/lean/WHAT-IS-CHECKED.md"], cwd=s, check=True), commit(s)), "SOURCE's last commit has no")]
def fault(k):
    name, part, change, want = FAULTS[k]; d, s = T / f"script{k}", T / f"source{k}"; shutil.copytree(HERE, d, ignore=shutil.ignore_patterns("results", "checks", "__pycache__")); subprocess.run(["git", "clone", "-q", str(M), str(s)], check=True); change(d, s)
    c, said = go(s, f"out{k}", part, d); return c == 1 and want in said and "Traceback" not in said, "planted:", name, "" if want in said else said[-300:]
with ThreadPoolExecutor(3) as ex:
    rows = list(ex.map(chain, [("A",), ("B",), ("C",), ("AB",), ("AC",), ("BC",), ("ABC",), *itertools.permutations("ABC")]))
    for k in dict.fromkeys(r[0] for r in rows): v = [r[1] for r in rows if r[0] == k]; note(len(set(v)) == 1 and len(v[0]) == 40, k, *dict.fromkeys(v), f"{len(v)} ways")
    for r in ex.map(fault, range(len(FAULTS))): note(*r)
c, s = go(M, "", "A", folder=M / "inside"); note(c == 1 and "lies in SOURCE" in s and not (M / "inside").exists(), "planted: the new folder lies in SOURCE")
print("all as due" if not bad else f"{len(bad)} FAIL"); sys.exit(bool(bad))
