"""Drawn documents: field by field, and the evaluator's record of the document and of each translated one (both observers in turn).
usage: S=... python3 -B roundtrip_drawn.py COUNT [plain] [plant]   (plant: a deliberate fault in the COMPACT reader that swaps the operands of sub; must be caught)"""
import sys, collections, json, re
from forms import *
import draw_rules; draw_other = load("draw_other", os.path.join(HERE, "..", "shared", "draw_earlier.py"))
count = int(sys.argv[1]); plain = "plain" in sys.argv
if "plant" in sys.argv:
    e, p = FORMS["COMPACT"]
    def bad(t):
        g = p(t)
        for d in g["definitions"].values():
            for n in d["sites"].values():
                if n[0] == "prim" and n[1] == "sub" and n[2][0] != n[2][1]: n[2] = n[2][::-1]; return g
        return g
    FORMS["COMPACT"] = (e, bad)
C = collections.Counter(); why = {}; ends = collections.Counter(); tot = collections.Counter()
for src, D in (("mine, with rules", lambda i: draw_rules.document(i, plain=plain)), ("shared drawing", lambda i: (draw_other.document(i, 379), {}))):
    for i in range(count if src[0] == "m" else count // 3):
        d, st = D(i); obs = ("ordinary", "linked-exact")[i % 2]; b = ref.raw(d); r0 = ref.run(REF, b, obs)
        for k, v in st.items(): tot[k] += (v if k != "deep" else 0); tot["deepest pattern"] = max(tot["deepest pattern"], st.get("deep", 0))
        k = "exit 2" if r0[0] else list(json.loads(r0[1].splitlines()[-1]).get("projection", {"pre-entry report": 0}))
        if type(k) is list: k = next((x for x in ("result", "failure", "stop", "pre-entry report") if x in k), str(k))
        ends[src, k] += 1; tot["sites"] += sum(len(x["sites"]) for x in d["program"]["definitions"].values())
        if r0[0]: why.setdefault("exit 2", r0[2][:200])
        for f in FORMS:
            v, t, h = there_and_back(f, d["program"]); C[src, f, "fields", v] += 1
            if v.startswith("refused"): q = re.sub(r"line \d+, column \d+, word .*?: ", "", t)[:50]; C[src, f, v, q] += 1; why.setdefault((f, v, q), "%s %d" % (src, i)); continue
            r1 = ref.run(REF, dict(d, program=h), obs); s = r1[:2] == r0[:2] and (r0[0] == 0 or r1[2] == r0[2])
            C[src, f, "record", "same" if s else "DIFFERENT"] += 1
            if not s: why.setdefault((f, "record"), "%s %d %s | %s" % (src, i, r0[2][:80], r1[2][:80]))
for k in sorted(C): print(*k, C[k], sep="\t")
print("ends", dict(ends)); print("drawn", dict(tot))
for k, v in why.items(): print("first", k, "->", v)
