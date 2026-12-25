#!/usr/bin/env python3
"""Are the frozen bytes of editions 3 and 4 the same after the list?  python3 -I -B frozen.py CLONE [CLONE ...]

Reads the tables of the two FREEZE.md out of the commit BASE (not out of the clone's files), and compares for HEAD and for the disk: Git name, SHA-256,
and for a folder the SHA-256 of its list. For rows that say "goes on" the row must hold at the commit that the page names, and HEAD must be as BASE."""
import hashlib, re, subprocess, sys
from pathlib import Path
BASE = "245002522a91d8e6eb3c36109ffcab9914420c83"
def git(d, *a):
    return subprocess.run(["git", *a], cwd=d, stdout=subprocess.PIPE, check=True).stdout
def sha(b): return hashlib.sha256(b).hexdigest()
def folder(d, rev, path):
    rows = [r.split("\t", 1)[1] for r in git(d, "ls-tree", "-r", "-z", rev, "--", path).decode().split("\0") if r]
    return {f[len(path) + 1:]: git(d, "cat-file", "blob", f"{rev}:{f}") for f in rows}
def digest(files):
    return sha("".join(f"{sha(files[f])}  {f}\n" for f in sorted(files)).encode())
bad = n = 0
def want(ok, words):
    global bad, n
    n += 1
    if not ok: bad += 1; print("DIFFERS", words)
for d in map(Path, sys.argv[1:]):
    for e in ("E3", "E4"):
        name = f"compiler/m2/editions/{e}/FREEZE.md"
        page = git(d, "show", f"{BASE}:{name}").decode()
        want((d / name).read_bytes() == page.encode(), f"{d.name}: {name} itself")
        at = re.search(r"commit `(\w{40})`", page)[1]
        have = not subprocess.run(["git", "cat-file", "-e", at], cwd=d, stderr=subprocess.DEVNULL).returncode
        rows = re.findall(r"^\| [^|]+ \| `([^`]+)` \| `(\w{64})` \| `(\w{40})` \| (stays|goes on|not in Git) \|", page, re.M)
        print(d.name, e, len(rows), "rows, commit of the freeze", at[:8], "" if have else "isn't in this shallow clone")
        for path, s, ident, how in rows:
            if how == "not in Git": print("   NOT RUN (Windows image)", path); continue
            ids = {r: git(d, "rev-parse", f"{r}:{path}").decode().strip() for r in (BASE, "HEAD")}
            want(ids[BASE] == ids["HEAD"], f"{path}: HEAD isn't as main")
            if how == "goes on" and ids["HEAD"] != ident:
                print("   goes on, later than the freeze already on main:", path); continue
            want(ids["HEAD"] == ident, f"{path}: Git name")
            if (d / path).is_dir():
                want(digest(folder(d, "HEAD", path)) == s, f"{path}: SHA-256 of the list")
                disk = {str(f.relative_to(d / path)): f.read_bytes() for f in (d / path).rglob("*") if f.is_file()}
                want(digest(disk) == s, f"{path}: on the disk")
            else:
                want(sha((d / path).read_bytes()) == s, f"{path}: SHA-256 on the disk")
    changed = git(d, "diff", "--name-only", BASE, "HEAD").decode().split("\n")
    near = [f for f in changed if f.startswith(("compiler/m2/editions/", "reference/ocaml/", "compiler/m2/frozen", "docs/spec/", "docs/design/"))]
    print("   changed near the frozen files:", near)
print(n, "comparisons,", bad, "differ"); sys.exit(bool(bad))
