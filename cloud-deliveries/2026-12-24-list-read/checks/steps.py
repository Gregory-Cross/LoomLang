#!/usr/bin/env python3
"""Which delivered patch is each step, byte for byte; else which delivered patches hold the same files?  steps.py SRC"""
import hashlib, re, sys
from pathlib import Path
src = Path(sys.argv[1]); wl = src / "2026-12-24-whole-list"
def parts(raw):                      # file -> (old blob, new blob, added lines, removed lines)
    out = {}
    for d in re.split(rb"(?m)^(?=diff --git )", raw)[1:]:
        f = d.split(b"\n", 1)[0].decode().rsplit(" b/", 1)[1]
        m = re.search(rb"^index (\w+)\.\.(\w+)", d, re.M)
        body = d[d.find(b"\n@@"):] if b"\n@@" in d else b""
        out[f] = (m[1].decode() if m else "", m[2].decode() if m else "", [l[1:] for l in body.split(b"\n") if l.startswith(b"+")], [l[1:] for l in body.split(b"\n") if l.startswith(b"-")])
    return out
others = {p: p.read_bytes() for p in sorted(src.rglob("*.patch")) if wl not in p.parents}
by = {}
for p, r in others.items(): by.setdefault(hashlib.sha256(r).hexdigest(), []).append(str(p.relative_to(src)))
if __name__ == "__main__":
    for s in [*sorted((wl / "series").glob("*.patch")), *sorted((wl / "owner").glob("*.patch"))]:
        raw = s.read_bytes(); same = by.get(hashlib.sha256(raw).hexdigest())
        if same: print(f"{s.stem}: byte for byte {same}"); continue
        mine = parts(raw)
        best = []
        for p, r in others.items():
            q = parts(r); both = [f for f in mine if f in q]
            if both: best.append((sum(mine[f][2:] == q[f][2:] for f in both), len(both), len(q), str(p.relative_to(src))))
        best.sort(reverse=True)
        print(f"{s.stem}: {len(mine)} files; not a delivered patch. Files changed alike / in both / there:", *[f"{b[3]} {b[0]}/{b[1]}/{b[2]}" for b in best[:7]], sep="\n     ")
