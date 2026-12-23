"""coverage.py REF AUTHOR_FOLDER REPOSITORY : the author's coverage table counted again, repeats, the stops the repository already has, and the author's two result forms that no answer shows."""
import json, os, re, sys, copy
from collections import Counter
from walk import replay, ref
REF, F, REPO = sys.argv[1:4]
rd = lambda s: [json.loads(l) for f in sorted(os.listdir(F)) if f.startswith(s) for l in open(os.path.join(F, f))]
docs, answers = rd("DOCUMENTS"), rd("ANSWERS"); cell = Counter(); sites = Counter(); points = Counter(); special = Counter(); sel = Counter()
tapes = {}
for t in rd("TAPES"): tapes.setdefault(t["donor"], []).append(t["event"])
for d, a in zip(docs, answers):
    if a["kind"] != "scheduled": continue
    e = a["last_event"]; p = e["phase"]; f = "S01-10" if a["donor"] <= "S10" else a["donor"]; points[p] += 1
    for i, on in enumerate((1, e["site"][2] == 1, e["site"][2] > 1, bool(e["context"]))): cell[e["planned_row"], p, i] += on
    sites[f if f == "S01-10" else "S11-15" if f <= "S15" else "S21-25" if f <= "S25" else "S26-30" if f <= "S30" else f, tuple(e["site"]), p] += 1
    n = a["trace_rows"]; t = tapes[a["donor"]]; sel["target"] += d["selection"] == e["site"]
    c = e["context"][-1] if e["context"] else [0] * 5
    for k, on in dict(subject=e["subjects"], jump=e["jump_candidate"], after=n > 1 and t[n - 2]["jump_candidate"], first=n == 1, last=n == len(t), lastarg=c[2] == "argument" and c[3] == len(d["program"]["definitions"][c[0]]["sites"][c[1]][2]) - 1).items(): special[k, p] += bool(on)
P = ("before-quote", "hold", "commit"); table = {}
for l in open(os.path.join(F, "COVERAGE.md")):
    m = re.match(r"\| ([a-z.-]+) \| ([\d/]+) \| ([\d/]+) \| ([\d/]+) \|", l)
    if m: table[m[1]] = list(m.groups()[1:])
mine = {r: ["/".join(str(cell[r, p, i]) for i in range(4)) for p in P] for r in {k[0] for k in cell}}
print("points", dict(points)); print("coverage table equal:", mine == table, len(table), "classes"); print("special places", {k: [special[k, p] for p in P] for k in sorted({x[0] for x in special})}, "selected event is the target in", sel["target"])
print("same programme shape, same site, visit and point: 200 stops give", len(sites), "different; most repeated", sites.most_common(5)); 
def key(d): s = d["context"]["schedule"]; return s["after"] if isinstance(s, dict) else None
have = []
b = json.load(open(os.path.join(REPO, "compiler/m2/editions/E3/byte-cases.json"))); q = [b]
r = json.load(open(os.path.join(REPO, "reference/ocaml/a3b-program-starts.json"))); q.append(r)
for name, x in zip(("byte-cases.json", "a3b-program-starts.json"), q):
    n = 0; st = [x]
    while st:
        y = st.pop()
        if isinstance(y, dict):
            if "program" in y and "context" in y and "pool" in y:
                if key(y):
                    c, o, e = ref.run(REF, y, "linked-exact"); n += 1
                    if c: print("  ", name, y["start"], "exit", c, e.strip()[:80]); continue
                    g = replay(y, ref.records(o)); z = g["events"][-1]; un = "-"
                    if g["stop"] and "rules" in y["program"]["definitions"].get(y["program"]["definitions"][z["site"][0]]["sites"].get(z["site"][1], ["", ""])[1] if y["program"]["definitions"][z["site"][0]]["sites"].get(z["site"][1], ["", ""])[0] == "call" else "", {}):
                        h = copy.deepcopy(y); h["context"]["schedule"] = "no-external-interruption"; h["grant"] = {"W": 10000, "C": 1000}; un = replay(h, ref.records(ref.run(REF, h, "linked-exact")[1]))["unmatched"]; un = "unmatched when healthy" if un else "matches"
                    print("  ", name, y["start"], z["site"], z["phase"], "cuts", len(g["cuts"]), "ruled call:", un)
            else: st += list(y.values())
        elif isinstance(y, list): st += y
    print(name, "scheduled documents", n)
for k in ("S21", "S26"):
    d = copy.deepcopy(next(d for d, a in zip(docs, answers) if a["donor"] == k)); d["context"]["schedule"] = "no-external-interruption"; print(k, "without a stop:", json.dumps(ref.records(ref.run(REF, d, "ordinary")[1])[-1]["projection"], ensure_ascii=False))
    if k == "S21":
        for p in P:
            d["context"]["schedule"] = {"selection": ["main", "outer", 1], "after": p, "cause": "x"}; g = replay(d, ref.records(ref.run(REF, d, "ordinary")[1])); print("   stopped at its call,", p, "prefix", g["prefix"], "pair", g["paid"], "projection", json.dumps(g["projection"]["stop"]), "rule line", g["unreached"])
