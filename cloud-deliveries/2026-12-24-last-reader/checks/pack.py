"""pack.py REPO BASE SERIES_TIP OWNER_TIP OLD_DELIVERY OUT : write series/, owner/, plan.json from the commits of REPO"""
import hashlib, json, os, subprocess, sys
from pathlib import Path
repo, base, stip, otip, old, out = sys.argv[1:7]; old, out = Path(old), Path(out)
def git(*a, inp=None, env=None): return subprocess.run(["git", "-c", "core.quotepath=false", "-c", "apply.whitespace=nowarn", *a], cwd=repo, input=inp, stdout=subprocess.PIPE, check=True, env={**os.environ, **(env or {})}).stdout
plan = json.loads((old / "plan.json").read_text())
def commits(a, b): return git("rev-list", "--reverse", f"{a}..{b}").decode().split()
def trim(body):
    """g changes one row of README.md beside rows that a changes: keep only the two rows below it as context."""
    lines = body.split(b"\n"); i = lines.index(b"+++ b/README.md") + 1; j = next((k for k in range(i, len(lines)) if lines[k].startswith(b"diff ")), len(lines) - 1)
    head, hunk = lines[i], lines[i + 1:j]; assert not any(x.startswith(b"@@") for x in hunk)
    first = next(k for k, x in enumerate(hunk) if x[:1] in b"-+"); last = max(k for k, x in enumerate(hunk) if x[:1] in b"-+")
    keep = hunk[first:last + 3]; at = int(head.split(b" ")[1][1:].split(b",")[0]) + first
    n = sum(x[:1] != b"+" for x in keep); m = sum(x[:1] != b"-" for x in keep)
    return b"\n".join(lines[:i] + [b"@@ -%d,%d +%d,%d @@" % (at, n, at, m)] + keep + lines[j:])
def write(folder, names, cs):
    d = out / folder; d.mkdir(parents=True, exist_ok=True); assert len(names) == len(cs), (len(names), len(cs)); sums = []
    for n, c in zip(names, cs):
        msg = git("log", "-1", "--format=%B", c).decode().split("\nCo-Authored-By:")[0].rstrip("\n") + "\n"
        body = git("diff", "--no-ext-diff", "--no-renames", "--full-index", "--no-color", c + "^", c)
        if n.startswith("g-"): body = trim(body)
        for end, raw in ((".patch", body), (".msg", msg.encode())):
            (d / (n + end)).write_bytes(raw); sums.append(f"{hashlib.sha256(raw).hexdigest()}  {n}{end}\n")
    (d / "SHA256SUMS").write_bytes("".join(sums).encode())
S = plan["series"] + ["13-axioms-from-outside", "14-proof-20", "15-lists-of-theorems", "16-checks-that-missed"]; O = plan["owner"] + ["j-way-to-the-proofs"]
write("series", S, commits(base, stip)); write("owner", O, commits(stip, otip))
for n in plan["series"]:                                        # the first twelve are the old ones, byte for byte
    assert (out / "series" / (n + ".patch")).read_bytes() == (old / "series" / (n + ".patch")).read_bytes(), n
    (out / "series" / (n + ".msg")).write_bytes((old / "series" / (n + ".msg")).read_bytes())
(out / "series/SHA256SUMS").write_bytes("".join(f"{hashlib.sha256((out / 'series' / (n + e)).read_bytes()).hexdigest()}  {n}{e}\n" for n in S for e in (".patch", ".msg")).encode())
plan["series"], plan["owner"] = S, O
idx = {"GIT_INDEX_FILE": str(out / "tmp-index")}; marks = {}
def mark(tree): return hashlib.sha256(git("ls-tree", tree, "--", *plan["marked"])).hexdigest()[:16]
marks["base"] = mark(stip + "^{tree}")
def walk(tree, done, rest):
    for i, n in enumerate(rest):
        if any(y not in done for y in plan["needs"].get(n[0], [])): continue
        git("read-tree", tree, env=idx)
        git("apply", "--cached", "-", inp=(out / "owner" / (n + ".patch")).read_bytes(), env=idx)
        t = git("write-tree", env=idx).decode().strip(); marks[done + n[0]] = mark(t); walk(t, done + n[0], rest[i + 1:])
walk(git("rev-parse", stip + "^{tree}").decode().strip(), "", O); (out / "tmp-index").unlink()
plan["marks"] = marks
rows = git("ls-tree", "-r", "-z", stip, "--", *plan["marked"]).decode().split("\0")
plan["pages"] = {r.split("\t", 1)[1]: r.split()[2] for r in rows if r}
(out / "plan.json").write_bytes((json.dumps(plan, indent=1, ensure_ascii=False) + "\n").encode())
print(len(marks), "marks;", "all choices of the owner apply; finished tree", git("rev-parse", otip + "^{tree}").decode().strip())
