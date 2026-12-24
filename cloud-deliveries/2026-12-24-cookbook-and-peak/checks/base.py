#!/usr/bin/env python3
"""The tree on which the patches of this folder were made: python3 -B base.py CLONE NEW_FOLDER third-reader|last-reader

main at 9100b7f, the series of guard-exit, what the one list wants before it and main lacks, a stand-in for the freeze, the one list with a yes to all.
CLONE needs the branches named below fetched to refs/remotes/origin. A patch that main holds already (it can be taken back, not put on) is skipped and said."""
import json, re, subprocess, sys
from pathlib import Path
src, new, which = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
MAIN = "9100b7f13a1c826e3015a754669834c2f6ff6947"
GUARD = "b4e0831f"
TIP = sys.argv[4] if len(sys.argv) > 4 else f"origin/claude/cloud-2026-12-24-{which}"
def run(cwd, *a, given=None, ok=True):
    p = subprocess.run(["git", "-c", "core.whitespace=-trailing-space,-blank-at-eof", *a], cwd=cwd, input=given, capture_output=True)
    if ok and p.returncode: sys.exit(f"STOP git {' '.join(a[:3])}: {p.stderr.decode()[:1500]}")
    return p.stdout if ok else p
show = lambda rev, path: run(src, "show", f"{rev}:{path}")
run(".", "clone", "-q", "-s", src, str(new)); run(new, "checkout", "-q", "-b", "tree", MAIN)
run(new, "config", "user.name", "Claude"); run(new, "config", "user.email", "noreply@anthropic.com")
tree = lambda: run(new, "rev-parse", "HEAD^{tree}").decode().strip()
def put(name, patch, message=None):
    if run(new, "apply", "--index", given=patch, ok=False).returncode:
        if run(new, "apply", "--check", "-R", given=patch, ok=False).returncode == 0:
            return print(f"{tree()} {name}: in main already", flush=True)
        why = run(new, "apply", "--index", given=patch, ok=False).stderr.decode()
        sys.exit(f"STOP {name}: {why[:1500]}")
    run(new, "commit", "-q", "-m", message or name); print(tree(), name, flush=True)
D = "cloud-deliveries/2026-12-24-"
for n in ("1-evaluator", "2-edition", "3-compiler", "4-judges", "5-last-place", "6-design", "7-lean", "8-old-gaps"):
    put("edition 4: " + n, show(GUARD, f"{D}guard-exit/series/{n}.patch"))
plan = json.loads(show(TIP, f"{D}{which}/plan.json"))
for branch, commit, *paths in plan["before"]:
    if "last-lines-four" in branch: continue                       # guard-exit's series takes its place
    if "three-proofs-read" in branch or "proofs-go" in branch: continue      # in main since 9100b7f: the same files but for one line of README.md
    for p in paths: put("before: " + Path(p).stem, show(commit, p))
b, c, p = plan["freeze"]
(new / "compiler/m2/editions/E4/FREEZE.md").write_bytes(re.sub(rb"<<[^>]*>>", b"stand-in", show(c, p)))
run(new, "add", "-A"); run(new, "commit", "-q", "-m", "STAND-IN for the freeze"); print(tree(), "stand-in for the freeze")
yes = set(plan.get("letters") or "abcdefghij")
def fitted(name, patch):
    """9100b7f changed the line on proofs in README.md, which the owner's patch a replaces. What a puts there says more, so only the line that goes is another."""
    if name != "a-two-editions": return patch
    old = [x for x in patch.split(b"\n") if x.startswith(b"-| Proofs |")]
    now = [x for x in show(MAIN, "README.md").split(b"\n") if x.startswith(b"| Proofs |")]
    assert len(old) == len(now) == 1
    return patch.replace(old[0], b"-" + now[0])
for folder in ("series", "owner"):
    for r in plan[folder]:
        if isinstance(r, str): r = {"patch": r, "message": r, "with": [], "without": []}      # last-reader's plan
        if folder == "owner" and (not set(r["with"]) <= yes or set(r["without"]) & yes): continue
        put(f"{folder}/{r['patch']}", fitted(r["patch"], show(TIP, f"{D}{which}/{folder}/{r['patch']}.patch")), show(TIP, f"{D}{which}/{folder}/{r.get('message', r['patch'])}.msg").decode())
