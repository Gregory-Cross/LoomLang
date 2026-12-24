"""Makes patch 12 from the tree with eleven patches.   make12.py TREE11 OUT.patch   (TREE11 is a git clone with patch 11 committed; it is changed)
Each change is an old text that must stand exactly once, and a new one. The digests are computed, never typed."""
import hashlib, json, subprocess, sys
from pathlib import Path
T = Path(sys.argv[1]); E4 = "compiler/m2/editions/E4/"; PINS = T / "reference/lean/E4/checks/pins.json"
sys.path.insert(0, str(Path(__file__).parent)); from words12 import CHANGES
sha = lambda f: hashlib.sha256((T / f).read_bytes()).hexdigest()
before = {f: sha(E4 + f) for f in ("EDITION.md", "MEMBERS.md", "DIVISION-PRICE.md")}
def put(path, pairs):
    b = path.read_bytes()
    for old, new in pairs:
        assert b.count(old.encode()) == 1, (path.name, b.count(old.encode()), old[:70]); b = b.replace(old.encode(), new.encode())
    path.write_bytes(b)
for f in ("MEMBERS.md", "DIVISION-PRICE.md", "EDITION.md"):   # EDITION.md last: it names the digests of the two others
    pairs = [(o, n) for g, o, n in CHANGES if g == f]
    if f == "EDITION.md": pairs += [(before[g], sha(E4 + g)) for g in ("MEMBERS.md", "DIVISION-PRICE.md") if before[g] != sha(E4 + g)]
    put(T / (E4 + f), pairs)
put(PINS, [(before[f], sha(E4 + f)) for f in before if before[f] != sha(E4 + f)])
d = subprocess.run(["git", "-C", str(T), "diff", "--full-index"], capture_output=True, check=True).stdout; Path(sys.argv[2]).write_bytes(d)
for f in before: print(f, before[f], "->", sha(E4 + f))
print("patch", hashlib.sha256(d).hexdigest())
