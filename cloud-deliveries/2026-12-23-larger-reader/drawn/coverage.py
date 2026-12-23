"""What drawn.jsonl holds, over the ample runs; and a brute check that S of the page is the set of constructions that occur (widths 1..6)."""
import collections, json
import model as M
c, ws = collections.Counter(), collections.Counter()
for l in open("drawn.jsonl"):
    if '-ample"' not in l: continue
    d = json.loads(l); m = M.Machine(d).run(); c["programs"] += 1
    for k in ("let", "call", "case_of", "tuple", "case"): c["programs with " + k] += any(n[0] == k for f in d["program"]["definitions"].values() for n in f["sites"].values())
    c["programs with the self call (gcd)"] += "g" in d["program"]["definitions"]
    c["programs with a visit above 1"] += any(e["place"][2] > 1 for e in m.short)
    c["programs with a shl nobody can pay"] += m.end["kind"] == "cut"
    c["programs that name a builtin value"] += '["builtin"' in m.record["ordinary"].decode()
    for e in m.lines:
        for f in e.get("fragments", []):
            q = f.get("e4_price")
            if not q or "contributions" in q: continue
            a, b = q["a"], q["b"]; w = max(a, b)
            c["sites of " + q["route"] + (" far" if "header_size" in f else "")] += 1
            ws["1" if w == 1 else "2-5" if w < 6 else "6-12" if w < 13 else "13-40" if w < 41 else "41-99" if w < 100 else "100+"] += 1
            c["the seven, both operands one value"] += f["operand_headers"][0]["reference"] == f["operand_headers"][1]["reference"]
for k, v in {**c, **{"larger width " + k: v for k, v in ws.items()}}.items(): print(v, k)
W = 10 ** 9; found = collections.defaultdict(set); S = {}
for x in range(64):
    for y in range(64):
        for op in ("add", "sub") + M.SEVEN:
            row, kind, q, w, s = M.price(op, x, y, W)
            if kind == "paired": continue
            k = row, M.bits(x), M.bits(y); S[k] = s; r = M.result(op, x, y)
            z = 3 + M.bits(x // y) + M.bits(x % y) if op == "divmod" else M.bits(r)
            found[k].add(z)
            assert z <= q["R"], (op, x, y)
def members(s): return set(s[1]) if s[0] == "set" else set(range(s[1], s[2] + 1)) if s[0] == "interval" else {s[1], *range(s[2], s[3] + 1)}
bad = [(k, sorted(found[k]), S[k]) for k in S if (found[k] != members(S[k]) if k[0] != "divmod.funded" or k[2] == 1 else not found[k] <= members(S[k]))]
print("S against the constructions that occur:", len(S), "pairs of row and widths,", len(bad), "wrong", bad[:5])
