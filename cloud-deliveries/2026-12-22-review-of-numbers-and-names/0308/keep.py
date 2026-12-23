"""Recounts the author's retention from the starts and the reference's records. python3 -B keep.py REF RESULT_DIR BANK_DIR
Stops of 0281: the class is rebuilt from the RECORD (axis, kind of event, request, deficits, kinds of the earlier events, place of the last site) and
compared with KEEP's classes; shortest line, then name, must be the member kept. Prints what each criterion is worth: classes with more than one member,
features only one kept start has, and pairs of starts whose records are the same but for names of definitions, sites and the start."""
import glob, hashlib, json, re, subprocess, sys
from collections import Counter, defaultdict
REF, RES, BANK = sys.argv[1:4]
raw = {json.loads(l)["start"]: l for p in ("/*0281*/DOCUMENTS-*.jsonl", "/*0282*/STARTS.jsonl") for f in sorted(glob.glob(BANK + p)) for l in open(f, "rb")}
keep = [json.loads(l) for f in sorted(glob.glob(RES + "/KEEP-*.jsonl")) for l in open(f)]
kept = {k["id"] for k in keep}; members = [m["id"] for k in keep for m in k["equivalent_members"]]
print("kept", len(keep), "members", len(members), len(set(members)), "missing", len(set(raw) - set(members)), Counter(k["kind"] for k in keep), Counter(len(k["equivalent_members"]) for k in keep))
print("kept one is the shortest line, then name:", sum(k["id"] == min((m["id"] for m in k["equivalent_members"]), key=lambda i: (len(raw[i]), i)) for k in keep), "of", len(keep))
def records(i):
    b = raw[i]; d = json.loads(b)
    out = subprocess.run([REF, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True).stdout
    return d, [json.loads(l) for l in out.splitlines()]
def places(defs, f, x):
    out = []; D = defs[f]
    if D.get("root") == x: out.append("root" if f == "main" else "callee")
    out += ["rule body"] * sum(r["body"] == x for r in D.get("rules", []))
    def add(tag, l):
        for i, y in enumerate(l):
            if y == x: out.append((tag, "only" if len(l) == 1 else "first" if i == 0 else "last" if i == len(l) - 1 else "inner"))
    for s, n in D["sites"].items():
        k = n[0]
        if k == "let": add("init", [n[1]]); add("body", [n[2]])
        elif k == "call": add("ruled" if "rules" in defs[n[1]] else "plain", n[2])
        elif k == "tuple": add("field", n[1])
        elif k == "case": add("payload", [n[3]])
        elif k == "case_of": add("subject", [n[1]]); add("arm", [b for _, b in n[3]]); add("else", [n[4]])
        elif k == "prim": add(n[1], n[2])
        elif k == "length": add("length", [n[1]])
        elif k == "get": add("get", n[1:3])
    return out if x != "entry" else ["entry"]
def kind(r):
    e = r["event"]
    if e == "compare": return e, "same" if r["fragments"][0]["operand_headers"][0].get("width") == r["fragments"][0]["operand_headers"][1].get("width") else "different"
    if e == "get": return e, next((f["route"] for f in r["fragments"] if "route" in f), None)
    if e in ("add", "sub", "length"): return e, any(h.get("kind") != ("tuple" if e == "length" else "natural") for h in r["fragments"][0].get("operand_headers", []))
    return e
mine = defaultdict(set); plain = defaultdict(list); lineskel = defaultdict(list)
for i in raw:
    d, R = records(i); ev = [r for r in R if r["kind"] == "private-event"]
    if i[0] in "PTSO" and "-" in i and ev and "stop" in ev[-1]["terminal"]:
        l = ev[-1]; q = l["requested"]
        mine[json.dumps([l["terminal"]["stop"]["axis"], kind(l), q, l["deficits"], [kind(r) for r in ev[:-1]], places(d["program"]["definitions"], l["definition"], l["occurrence"])])].add(i)
    t = "\n".join(json.dumps({k: v for k, v in r.items() if k not in ("start", "batch", "start_context")}, sort_keys=True) for r in R)
    if R: plain[hashlib.sha256(re.sub(r'"(main|recur|again|f\d*|g|h)(\.[^"]*)?"|"s\d+"|"[pv]\d+"', '"_"', t).encode()).hexdigest()].append(i)
    lineskel[json.dumps([[r.get("event", r.get("transition")), r.get("requested"), r.get("event_debit"), r.get("selection")if type(r.get("selection"))is str else None] for r in R])].append(i)
theirs = {frozenset(m["id"] for m in k["equivalent_members"]) for k in keep if k["kind"] == "0281-stop"}; my = {frozenset(v) for v in mine.values()}
print("classes of stops: theirs", len(theirs), "from the records", len(my), "the same", len(theirs & my)); print("  only theirs", [sorted(x)[:4] for x in list(theirs - my)[:3]], "only mine", [sorted(x)[:4] for x in list(my - theirs)[:3]])
for t, G in (("records equal but for the names of definitions, sites, labels", plain), ("same sequence of kinds of line, requests, debits, choice of rule", lineskel)):
    print(t + ":", len(G), "classes in 1,315;", len({k for k, v in G.items() if set(v) & kept}), "classes in the", len(kept), "kept; largest", [(len(v), v[:3]) for v in sorted(G.values(), key=len, reverse=True)[:2]])
q = json.load(open(RES + "/QUICK-SUITE.json")); E = q["entries"]; cover = Counter(f for e in E for f in e["features"])
print("quick", len(E), "features", len(cover), "without a feature of its own", sum(all(cover[f] > 1 for f in e["features"]) for e in E), "by outcome", Counter(e["outcome"] for e in E), "not in the kept", len({e["id"] for e in E} - kept))
print("own features by kind", Counter(f.split(":")[0] for e in E for f in e["private_features"]))
