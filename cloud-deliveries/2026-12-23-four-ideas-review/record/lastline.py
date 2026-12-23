"""Which part of the last line is the answer, and which the list of accesses? Counts are compared with formulas, for a start that
holds the doubled value (price 2, 0) and a run that builds it. `--plant` shifts one formula: the check must then fail."""
import json, sys; from grow import doubling, given, fail; from loom import run
plant = "--plant" in sys.argv; bad = 0
size = lambda x: len(json.dumps(x, ensure_ascii=False, separators=(",", ":")).encode())
def bodies(acc):  # one entry for each body and slot, instead of one for each path
    seen, out = set(), []
    for a in acc:
        k = json.dumps([a["access"], a.get("reference"), a.get("position"), a.get("failure_argument")])
        if k not in seen: seen.add(k); out.append(a)
    return out
for tag, f in (("given", given), ("built", doubling)):
    for k in (1, 4, 8, 12, 14):
        r = run(f(k)); p = r["proj"]; ans, acc = p["projection"]["result"], p["private_projection_accesses"]
        want = 8 * 2**k - 7 - (7 if plant and k > 1 else 0)          # bytes of the answer: B(k+1) = 2 B(k) + 7
        n = 4 * 2**k - 3                                             # accesses: A(k+1) = 2 A(k) + 3
        ok = len(ans.encode()) == want and len(acc) == n; bad += not ok
        b = bodies(acc)
        print(f"{tag} k={k:2} paid {r['pair']} start {r['start']} answer {len(ans.encode()):7} accesses {len(acc):6} = {size(acc):8} bytes"
              f" ({100*size(acc)/r['kinds']['public-projection'][1]:.1f}% of the last line); once for each body: {len(b)} = {size(b)} bytes {'ok' if ok else 'WRONG'}")
sys.exit(bad > 0)
