"""Writes the patches and files.json from three scratch trees.  python3 -B package.py OUT MAIN AFTER_SEVEN SEVEN_SECOND
MAIN and AFTER_SEVEN end with the four commits; SEVEN_SECOND ends with one commit, the rebased first patch of the seven operations, whose parent is MAIN."""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1]); import step                                   # noqa: E402
out = Path(sys.argv[1]).resolve(); table = {}
NAMES = ["1-ledger", "2-text", "3-sites", "4-words"]


def one(tree, a, b, kind, name):
    git = lambda *w: subprocess.run(["git", "-C", tree, *w], capture_output=True, check=True).stdout
    files = [f for f in git("diff", "--name-only", a, b).decode().split() if f != step.PIN]
    (out / "patches" / kind).mkdir(parents=True, exist_ok=True)
    (out / "patches" / kind / (name + ".patch")).write_bytes(git("diff", "--full-index", a, b, "--", *files))
    sides = []
    for c in (a, b):
        git("checkout", "-q", c); step.REPO = Path(tree); sides.append([step.plain(f) for f in files])
    table.setdefault(kind, {})[name.split("-")[0]] = dict(zip(files, zip(*sides)))


for tree, kind in ((sys.argv[2], "main"), (sys.argv[3], "after-seven")):
    c = subprocess.run(["git", "-C", tree, "rev-list", "-5", "--reverse", "HEAD"], capture_output=True, text=True, check=True).stdout.split()
    for n in range(4): one(tree, c[n], c[n + 1], kind, NAMES[n])
c = subprocess.run(["git", "-C", sys.argv[4], "rev-list", "-2", "--reverse", "HEAD"], capture_output=True, text=True, check=True).stdout.split()
one(sys.argv[4], *c, "main", "seven-evaluator"); (out / "files.json").write_text(json.dumps(table, indent=1) + "\n")
