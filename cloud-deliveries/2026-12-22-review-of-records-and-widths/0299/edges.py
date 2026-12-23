"""Mechanical edges on given starts: grants and visits beyond 64 bits, and uncommon names in every place that a name has.

usage: python3 -B edges.py IN.jsonl OUT.jsonl COUNT [--names-only]"""
import json, random, sys
ODD = ["\U00010000", "\uffee", "~", "\x7f", "a b", "??=", "%s%n", "*/", "'", "é", "e\u0301", "\u2028", "0", "-1", "NULL", "x" * 300, "/", "#", "{", "[", "\u202e", " "]
def rename(d, r):
    names, used = {}, set()
    def new(kind, old):
        if (kind, old) not in names:
            v = r.choice(ODD)
            while (kind[:1], v) in used: v += r.choice(ODD)
            used.add((kind[:1], v)); names[kind, old] = v
        return names[kind, old]
    built = {"option", "order", "truth"}; choice = lambda c: c if c in built else new(("choice",), c).replace("(", "").replace(")", "")
    defs = {}
    for f, x in d["program"]["definitions"].items():
        F = new(("definition",), f); site = lambda s: new(("site " + f,), s)
        # parameters and sites of one definition share a space, so that a parameter never takes a site's name
        def binder(b):
            p = b.split(".")[1:]
            return F + "." + (site(p[0]) if len(p) == 1 else site(p[0]) + "." + p[1] if p[1].startswith("b") else ".".join([p[0], new(("var",), p[1])]))
        def pattern(p): return ["var", new(("var",), p[1])] if p[0] == "var" else ["con", choice(p[1]), p[2], [pattern(q) for q in p[3]]]
        def node(n):
            k = n[0]
            return [k, binder(n[1])] if k == "local" else [k, new(("pool",), n[1])] if k == "literal" else [k, site(n[1]), site(n[2])] if k in ("let", "get") else [k, new(("definition",), n[1]), [site(a) for a in n[2]]] if k == "call" \
                else [k, [site(a) for a in n[1]]] if k == "tuple" else [k, choice(n[1]), n[2], site(n[3])] if k == "case" else [k, n[1], [site(a) for a in n[2]]] if k == "prim" else [k, site(n[1])] if k == "length" \
                else [k, site(n[1]), choice(n[2]), [[j, site(b)] for j, b in n[3]], n[4] and site(n[4])]
        y = {"parameters": [site(p) for p in x["parameters"]], "sites": {site(s): node(n) for s, n in x["sites"].items()}}
        if "root" in x: y["root"] = site(x["root"])
        else: y["rules"] = [{"patterns": [pattern(p) for p in q["patterns"]], "body": site(q["body"])} for q in x["rules"]]
        defs[F] = y
    ref = lambda p: new(("pool",), p); at = lambda t: [new(("definition",), t[0]), t[1] if t[1] == "entry" else new(("site " + t[0],), t[1]), t[2]]
    d["program"] = {"entry": ref and new(("definition",), d["program"]["entry"]), "definitions": defs}
    d["pool"] = {ref(k): v if isinstance(v, int) or v[0] == "natural" else ["tuple", [ref(a) for a in v[1]]] if v[0] == "tuple" else ["case", choice(v[1]), v[2], v[3], ref(v[4])] for k, v in d["pool"].items()}
    d["builtin_pool"] = [ref(k) for k in d["builtin_pool"]]; d["admissions"] = {r.choice(ODD): ref(v) for v in d["admissions"].values()}; d["offered"] = list(d["admissions"])
    d["declarations"] = [[choice(c), n] for c, n in d["declarations"]]; d["selection"] = at(d["selection"])
    s = d["context"]["schedule"]
    if isinstance(s, dict): s["selection"] = at(s["selection"]); s["cause"] = r.choice(ODD)
    d["context"]["program"] = r.choice(ODD); return d
if __name__ == "__main__":
    rows = [json.loads(json.loads(l)["text"]) for l in open(sys.argv[1], encoding="utf-8")]; r = random.Random("edges"); n = int(sys.argv[3]); r.shuffle(rows)
    with open(sys.argv[2], "w", encoding="utf-8") as f:
        for i, d in enumerate(rows[:n]):
            k = 2 if "--names-only" in sys.argv else i % 3; big = lambda: r.choice(((1 << 32) - 1, 1 << 32, (1 << 63) - 1, 1 << 63, (1 << 64) - 1, 1 << 64, (1 << 64) + 1, 10 ** 40)); s = d["context"]["schedule"]
            if k == 0: d["grant"]["C"] = big(); d["grant"]["W"] = d["grant"]["W"] if r.random() < .5 else d["grant"]["W"] + 7
            if k == 1:
                d["selection"][2] = r.choice((d["selection"][2] + (1 << 64), big()))
                if isinstance(s, dict): s["selection"][2] = r.choice((s["selection"][2] + (1 << 64), big()))
            if k == 2: d = rename(d, r)
            f.write(json.dumps({"text": json.dumps(d, ensure_ascii=False, separators=(",", ":")), "status": ("big-grant", "big-visit", "names")[k]}, ensure_ascii=False) + "\n")
