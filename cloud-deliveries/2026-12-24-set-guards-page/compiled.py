#!/usr/bin/env python3
"""The starts of gaps.py in compiled programs on Linux.    LOOM_TREE=.. LOOM_WORK=.. LOOM_EVALUATOR=.. python3 -B compiled.py FOLDER-OF-both.py
both.py and its shim are those of claude/cloud-2026-12-24-edition-four-final, set/linux: gcc and stand-ins for a few Windows calls, not the pinned compiler."""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
sys.path.insert(0, sys.argv[1]); sys.setrecursionlimit(100000); sys.set_int_max_str_digits(0)
import both, ev, gaps
def one(row):
    name, _, _, d, hand = row; out = []
    for mode in both.MODES:
        for o in both.OBSERVERS:
            raw = json.dumps(d, ensure_ascii=False).encode(); code, text = ev.record(raw, o)
            try: image = both.image(d, mode); c = both.compiled(image, d, o)
            except (ValueError, RuntimeError) as e: out.append(("the compiler refuses, rightly" if code == 2 else "NO IMAGE", str(e)[:150])); continue
            if code == 2: ok = c[0] == 2 and not c[1] and c[2].startswith("refused: ")
            else: ok = (c[0], c[1].decode(), c[2]) == (0, text, "") and c[3]["blocks_allocated"] == c[3]["blocks_freed"] and c[3]["evidence"] == "ok"
            out.append(("the image refuses, rightly" if code == 2 else "match", "") if ok else ("DIFFERENT", f"{c[0]} {c[2][:150]} want {code}"))
    return name, out
with ThreadPoolExecutor(4) as pool: rows = list(pool.map(one, gaps.ROWS))
print(len(rows), "starts,", Counter(k for _, r in rows for k, _ in r))
for n, r in rows:
    for z in sorted({z for z in r if z[0] in ("NO IMAGE", "DIFFERENT")}): print(n, *z)
