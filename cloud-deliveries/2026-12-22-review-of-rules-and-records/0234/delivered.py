"""Turn the author's nested desk documents into real starts, run them on the reference, compare with what the delivery states.
usage: python3 -B delivered.py REPO EVALUATOR DELIVERY
Inputs taken from the delivery: the documents in NEW-CASES.json and OLD-HAND-CONTROLS.json, the generator text panel.family (inputs only), stated ends and prices.
Guard cases go to the b15 route (profile b4-pair), which has no primitives; everything else is a3b-pair."""
import collections, glob, json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parent / "reference-build")]
from run_start import run
import guards, admit, deval, normal
L = lambda x: [L(i) for i in x] if isinstance(x, (list, tuple)) else x
def convert(doc, base):
    labs, pool, seen = {}, {}, {}
    def lab(v, want=None):
        k = json.dumps(L(v))
        if k in seen: return seen[k]
        e = v if isinstance(v, int) else ["tuple", [lab(x) for x in v[1]]] if v[0] == "tuple" else ["case", v[1], {"option": 2, "order": 3, "truth": 2}.get(v[1], 2), v[2], lab(v[3])]
        n = want or "z%d" % len(seen); seen[k] = n; pool[n] = e; return n
    for l, v in doc["pool"].items():
        if isinstance(v, int): lab(v, l)
    for l, v in doc["pool"].items(): labs[l] = lab(v, l)
    defs = {}; guarded = False
    for d, D in doc["defs"].items():
        S = {}; P = list(D["params"])
        def name(b):
            q = b.split(".")
            if len(q) == 2: return b if q[1] in P else "%s.s%s" % tuple(q)
            return b if "rules" in D and q[1][0] == "r" and q[1][1:].isdigit() and not q[2].startswith("b0") else "%s.s%s.%s" % tuple(q)
        def ex(x):
            nonlocal guarded
            o, op, a = x[0], x[1], x[2:]; s = "s" + o
            if op == "local": n = ["local", name(a[0])]
            elif op == "literal": n = ["literal", labs[a[0]]]
            elif op == "call":
                n = ["call", a[0], [ex(y) for y in a[1]], {}]
                for tag, t, pos in a[2]:
                    guarded = True; k, i = tag[:-1].split("("); i = int(i)
                    if k == "membership": n[3][str(i - 1)] = t; assert L(pos) == [i - 1]
                    else: conds.setdefault(a[0], []).append({"test": t, "on": L(pos)})
            elif op == "analysis": n = ["case_of", ex(a[0]), a[1], [[j, ex(b)] for j, b in a[2]], ex(a[3]) if a[3] is not None else None]
            elif op == "tuple": n = ["tuple", [ex(y) for y in a[0]]]
            elif op == "case": n = ["case", a[0], a[1], ex(a[2])]
            elif op == "let": n = ["let", ex(a[0]), ex(a[1])]
            elif op in ("add", "sub", "compare"): n = ["prim", op, [ex(a[0]), ex(a[1])]]
            elif op == "get": n = ["get", ex(a[0]), ex(a[1])]
            else: raise ValueError(op)
            assert s not in S; S[s] = n; return s
        conds = doc.setdefault("_c", {})
        E = defs[d] = {"parameters": P, "sites": S}
        if "body" in D: E["root"] = ex(D["body"])
        else: E["rules"] = [{"patterns": L(ps), "body": ex(b)} for ps, b in D["rules"]]
    sel = [doc["select"][0], doc["select"][1] if doc["select"][1] == "entry" else "s" + doc["select"][1], doc["select"][2]]
    out = {"batch": "D", "start": "D", "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
           "pool": pool, "admissions": {"h0": lab(doc["input"])}, "offered": ["h0"], "grant": {"W": doc["grant"][0], "C": doc["grant"][1]}, "declarations": [["a", 2], ["b", 2]], "program": {"entry": "d", "definitions": defs}, "selection": sel}
    if guarded:
        for f, c in doc["_c"].items(): defs[f]["conditions"] = c
        for E in defs.values(): E.setdefault("conditions", [])
        out.update({k: base[k] for k in ("batch", "start", "fixture_key", "admission_mode", "rule_mode", "guard_mode")}); out["result_maps"] = {}; out["context"]["descriptors"]["profile"] = "b4-pair"; out["declarations"] = [["a", 2], ["b", 2]]
    else:
        for E in defs.values():
            for n in E["sites"].values():
                if n[0] == "call": del n[3]
        out["builtin_pool"] = [labs["e"], labs["none"]]
    return out, guarded
def go(exe, d, g):
    code, rows, err = guards.ref(exe, d, "linked-exact") if g else run(exe, d, "linked-exact")[:3]
    if code or not rows or rows[-1]["kind"] != "public-projection": return ("exit %d %s" % (code, err.strip()[:160]) if code else "pre-entry " + rows[0]["report"]["cause"], None, None, None, rows)
    p = rows[-1]["projection"]; ev = [r for r in rows if r["kind"] == "private-event"]; f = p.get("failure")
    end = "return" if "result" in p else "cut" if "stop" in p else "guard-failure" if "check" in f["payload"] else "failure"
    return end, ev[-1]["committed_pair"], ev[-1]["settled"], p, rows
def own(d):
    r = deval.run(guards.start(d)); e = r["end"]; ev = [x for x in r["rows"] if x["kind"] == "event"]
    return e["end"], list(e["paid"]), list(e["available"]), len(ev), sum(x["ordinal"] is not None for x in ev)
def value(v): return v if isinstance(v, int) else ("t",) + tuple(value(x) for x in v[1]) if v[0] == "tuple" else ("c", v[1], v[2], value(v[3]))
if __name__ == "__main__":
    repo, exe, dl = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]); base = json.load(open(repo + "/reference/ocaml/b15-program-starts.json", encoding="utf-8"))[2]; bad = 0
    print("== NEW-CASES.json")
    for c in json.load(open(dl / "NEW-CASES.json")):
        e, r = c["expected"], c["record"]; d, g = convert(e["doc"], base); end, paid, left, p, rows = go(exe, d, g)
        names = [T for T in (x["fragments"][-1].get("publication", {}).get("reference") for x in rows if x["kind"] == "private-event" and x["event"] in ("add", "sub", "tuple", "case") and x["phase"] == "Commit")]
        if e["end"] == "outside": ok = end.startswith("exit 2")
        else:
            ok = end == e["end"] and paid == e["paid"] and left == r["remaining"] and p["selected_debit"] == r["linked"]["selected_debit"] and p["available"] == r["linked"]["available"]
            if e["value"] is not None: ok &= p["result"] == normal.content(value(e["value"]))
            if e["formation"]: ok &= names[-1] == e["formation"]
            m = [x for x in rows if x.get("transition") == "rule-selection" and x["selection"] == "matched"]
            if e["match"] is not None: ok &= m[-1]["selected"]["rule"] == e["match"]
        bad += not ok; print("  ", "same" if ok else "DIFFERENT", e["name"], "b15 route" if g else "a3b", end, paid, names[-1:] if e["formation"] else "")
    print("== OLD-HAND-CONTROLS.json")
    sys.path.insert(0, str(dl)); import panel                                 # inputs only
    docs = {x[0]: x[1] for x in panel.old_controls()}
    for c in json.load(open(dl / "OLD-HAND-CONTROLS.json")):
        nm, rec = c["old_hand_control"], c["record"]; doc = docs[nm]
        d, g = convert(doc, base)
        if g: end, paid, left, reaches, commits = own(d)
        else: end, paid, left, p, rows = go(exe, d, g)
        ok = end == rec["end"]["kind"] and paid == rec["paid"] and left == rec["remaining"]; nm += " (my evaluator; the b4 route has no primitives)" if g else ""
        bad += not ok; print("  ", "same" if ok else "DIFFERENT", nm, end, paid, rec["paid"])
    print("== SYNTHETIC-*.jsonl against the reference")
    n = collections.Counter(); shapes = set()
    for f in sorted(glob.glob(str(dl / "SYNTHETIC-*.jsonl"))):
        for s in map(json.loads, open(f)):
            n["rows"] += 1; n["stated " + s["end"]] += 1; d, g = convert(panel.family(s["family"], s["x"], s["y"]), base)
            shapes.add(json.dumps(L(list(panel.family(s["family"], s["x"], s["y"])["defs"].items()))))
            if g:                                                            # b4 route has no primitives: my own evaluator, rule 20
                end, paid, left, reaches, commits = own(d); ok = (end, paid, left) == (s["end"], s["paid"], s["remaining"]); n["guard family on deval.py: same end, paid, left" if ok else "DIFFERENT"] += 1; bad += not ok; n["reaches"] += reaches; n["commits"] += commits; continue
            end, paid, left, p, rows = go(exe, d, g); ok = (end, paid, left) == (s["end"], s["paid"], s["remaining"]); n["same end, paid, left" if ok else "DIFFERENT"] += 1; bad += not ok
            n["reaches"] += sum(r["kind"] == "private-event" for r in rows); n["commits"] += sum(r["kind"] == "private-event" and r["phase"] == "Commit" for r in rows)
            if not ok and n["DIFFERENT"] < 5: print("  ", s, end, paid, left)
    n["written skeletons"] = len(shapes); print(json.dumps(n, indent=1)); sys.exit(1 if bad else 0)
