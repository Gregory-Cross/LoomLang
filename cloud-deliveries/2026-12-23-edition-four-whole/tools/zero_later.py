"""The stored documents of the Lean folder with the row shl.zero: grants that a price decides. usage: zero_later.py TREE OLD NEW"""
import sys
from pathlib import Path
argv = sys.argv; sys.argv = [argv[0], argv[1], argv[2], argv[3], ""]; import zero_set as Z
p = Path(argv[1])/"reference/lean/E4/checks/later.jsonl"; L = p.read_bytes().decode().split("\n"); n = 0
for i, l in enumerate(L[:-1]):
    import json
    try: m = Z.fit(l)
    except Exception as e: print("left as it is:", json.loads(l)["start"], type(e).__name__, e); continue
    if m != l:
        a, b = json.loads(l)["grant"]["W"], json.loads(m)["grant"]["W"]; assert l.count('"W":%d' % a) == 1; L[i] = l.replace('"W":%d' % a, '"W":%d' % b); n += 1
p.write_bytes("\n".join(L).encode()); print("other grants", n)
