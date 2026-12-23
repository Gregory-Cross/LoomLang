#!/usr/bin/env python3
"""ledger.py REFERENCE_LEAN E4: what `borrow` doesn't say by itself. For every file of the older edition: names that occur twice, how often each
`reading` hits and in which piece, pieces without a name that `definitions` drops, and declarations that the new edition neither borrows nor declares."""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from expand import ORDER, blank, bring, cut
root, own = Path(sys.argv[1]), sys.argv[2]
new = {}; used = {}
for f in sorted((root / own).rglob("*.lean")):
    if ".lake" in f.parts or f.name in ("Borrow.lean", "Whole.lean"): continue
    rel = f.relative_to(root / own).as_posix()
    for kind, name, text in cut(f.read_text())[1]:
        if kind != "borrow":
            if name: new.setdefault(name, []).append(rel)
            continue
        m = ORDER.search(text); path = m[2]; pieces = bring(root, "Loom" + own, text)
        for _, n, _ in pieces: used.setdefault(path, {}).setdefault(n, []).append(rel)
        src = (root / path).read_text().replace("Loom" + path.split("/")[0], "Loom" + own)
        for a, b in re.findall(r'"([^"]*)"\s+as\s+"([^"]*)"', m[5] or ""):
            where = [n for _, n, t in cut(src)[1] for _ in range(blank(t, False).count(a))]
            print(f"{rel}: reading {a!r}: {src.count(a)} places, in the code of {where}; borrowed: {sorted({n for _, n, _ in pieces} & set(where))}")
        if m[1]:
            _, all_ = cut(src); names = [n for _, n, _ in all_]
            i = names.index(m[3]) if m[3] else 0; j = names.index(m[4]) if m[4] else len(names)
            print(f"{rel}: `definitions` of {path} drops without a name:", [t.strip().split(chr(10))[-1][:60] for k, n, t in all_[i:j] if not n and k != "heading"])
lost = 0
for path in sorted(used):
    names = [n for _, n, _ in cut((root / path).read_text())[1] if n]
    twice = {n for n in names if names.count(n) > 1}
    gone = [n for n in names if n not in used[path] and n not in new]
    lost += len(gone)
    if twice or gone: print(f"{path}: twice {sorted(twice)}; neither borrowed nor declared anew: {gone}")
unused = [p.relative_to(root).as_posix() for p in sorted((root / "E3/LoomE3").rglob("*.lean")) if p.relative_to(root).as_posix() not in used]
print("files of E3 never borrowed:", unused); print("declarations of E3 without a counterpart:", lost)
