"""own.py TREE: the repository's own rows on prepare that need no compiler (a1_offer.emitter)."""
import json, sys
sys.path[:0] = [sys.argv[1] + "/compiler/m2/development", sys.argv[1] + "/compiler/m2/machine", sys.argv[1] + "/compiler/m2"]
import a1_offer
rows = a1_offer.emitter()
for r in rows: print(json.dumps(r, sort_keys=True, ensure_ascii=True))
print("rows", len(rows), "failed", sum(not r["ok"] for r in rows))
sys.exit(any(not r["ok"] for r in rows))
