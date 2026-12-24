#!/usr/bin/env python3
"""reach.py against the page's count, every step in its four numbers, both ways: python3 -B ten.py PLAYGROUND START.json ..."""
import json, subprocess, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
here = pathlib.Path(__file__).parent
def one(f):
    p = json.loads(subprocess.run(["node", str(here / "rows.cjs"), sys.argv[1], f], capture_output=True, check=True, text=True).stdout)
    said = []
    for way in ("stays", "goes"):
        try: r = subprocess.run([sys.executable, "-B", str(here / "reach.py"), f, way], capture_output=True, text=True, timeout=100)
        except subprocess.TimeoutExpired: said.append(f"{way}: NOT DONE in 100 s"); continue
        if not r.stdout: said.append(f"{way}: {r.stderr.strip()[-200:]}"); continue
        mine = json.loads(r.stdout); page = p[way]
        bad = [i + 1 for i, (a, b) in enumerate(zip(mine, page["rows"])) if a != b]
        top = max(((sum(x), -i) for i, x in enumerate(mine) if x[3]), default=(0, 0)); peak = [top[0], 1 - top[1]]
        same = not bad and len(mine) == len(page["rows"]) and peak == page["peak"]
        said.append(f"{way} {'agrees' if same else 'DIFFERS'}: {len(mine)} steps, peak {peak[0]} at {peak[1]}" + ("" if same else f"; the page {len(page['rows'])} steps, {page['peak']}; first other step {bad[:1]} {[(mine[i-1], page['rows'][i-1]) for i in bad[:1]]}"))
    return f"{pathlib.Path(f).name} ({p['end']}): " + " | ".join(said)
with ThreadPoolExecutor(4) as pool:
    out = list(pool.map(one, sys.argv[2:])); print("\n".join(out))
print(sum("DIFFERS" not in x and "NOT" not in x and x.count("agrees") == 2 for x in out), "of", len(out), "agree in every step, both ways")
