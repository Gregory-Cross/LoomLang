"""Small builder of E3 start documents from nested terms, and the evaluator call. Mine, not the author's.

Values (Python): int; ("t", v...) tuple; (choice, j, v) a case. EMPTY = ("t",).
Terms: ["l",x] read name x; ["k",value]; ["let",x,e,b]; ["call",f,e...]; ["t",e...]; ["c",choice,j,e];
       ["of",e,choice,[[j,x,body]...],else|None]; ["add"|"sub"|"compare",a,b]; ["get",a,b]; ["length",a].
Definitions: ("root",[params],term) or ("rules",[params],[([pattern...],term)...]).
Patterns: "x" a variable; (choice,j) no child; (choice,j,pattern)."""
import json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reference-build")); sys.dont_write_bytecode = True
from run_start import run
EMPTY = ("t",)
COUNT = {"option": 2, "order": 3, "truth": 2}
EXE = "/tmp/claude-0/-home-user-LoomLang/08d9d66d-496a-5137-927f-223f6bd8c503/scratchpad/ref/evaluator"
def build(name, defs, value, W=1000, C=1000, choices=(("a", 2), ("b", 2)), select=("d", "entry", 1), schedule=None, entry="d"):
    pool, labels = {}, {}
    count = {**COUNT, **dict(choices)}
    def label(v):
        if v in labels: return labels[v]
        if isinstance(v, int): item = v
        elif v[0] == "t": item = ["tuple", [label(x) for x in v[1:]]]
        else: item = ["case", v[0], count[v[0]], v[1], label(v[2])]
        labels[v] = "v%d" % len(labels); pool[labels[v]] = item; return labels[v]
    out, where = {}, {}
    def pattern(p):
        return ["var", p] if isinstance(p, str) else ["con", p[0], p[1], [pattern(q) for q in p[2:]]]
    def names(p): return [p] if isinstance(p, str) else [n for q in p[2:] for n in names(q)]
    for f, (kind, params, body) in defs.items():
        sites = {}
        def term(e, env, sites=sites, f=f):
            me = "n%d" % len(sites); sites[me] = None; op = e[0]; go = lambda x, more={}: term(x, {**env, **more})
            if op == "l": r = ["local", env[e[1]]]; where.setdefault((f, "l", e[1]), me)
            elif op == "k": r = ["literal", label(e[1])]
            elif op == "let": r = ["let", go(e[2]), go(e[3], {e[1]: f + "." + me})]
            elif op == "call": r = ["call", e[1], [go(x) for x in e[2:]]]; where.setdefault((f, "call", e[1]), me)
            elif op == "t": r = ["tuple", [go(x) for x in e[1:]]]
            elif op == "c": r = ["case", e[1], e[2], go(e[3])]
            elif op == "of":
                s = go(e[1]); arms = [[j, go(b, {x: "%s.%s.b%d" % (f, me, i)})] for i, (j, x, b) in enumerate(e[3])]
                r = ["case_of", s, e[2], arms, None if e[4] is None else go(e[4])]
            elif op in ("add", "sub", "compare"): r = ["prim", op, [go(e[1]), go(e[2])]]
            else: r = [op, *(go(x) for x in e[1:])]
            sites[me] = r; return me
        if kind == "root": out[f] = {"parameters": params, "root": term(body, {p: f + "." + p for p in params}), "sites": sites}
        else:
            rules = []
            for i, (ps, b) in enumerate(body):
                rules.append({"patterns": [pattern(p) for p in ps], "body": term(b, {n: "%s.r%d.%s" % (f, i, n) for p in ps for n in names(p)})})
            out[f] = {"parameters": params, "rules": rules, "sites": sites}
    e, none = label(EMPTY), label(("option", 0, EMPTY)); x = label(value)
    if isinstance(select, str): select = (select.split(".")[0], select.split(".")[1], 1)
    return {"admissions": {"h0": x}, "batch": "R0230", "builtin_pool": [e, none],
            "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
                        "export": "b", "program": "P", "schedule": schedule or "no-external-interruption", "scope": "serial-root"},
            "declarations": [list(c) for c in choices], "grant": {"C": C, "W": W}, "offered": ["h0"], "pool": pool,
            "program": {"definitions": out, "entry": entry}, "selection": list(select), "start": name}
def go(doc, observer="linked-exact", exe=EXE):
    code, rows, err, raw = run(exe, doc, observer)
    return dict(code=code, rows=rows, err=err.strip(), raw=raw, end=rows[-1] if rows else None)
def paid(r):
    """(work, construction) paid, from the last event's own balance; and the number of commits."""
    w = c = n = 0
    for x in r["rows"]:
        if x["kind"] == "private-event" and "commit" in x.get("terminal", {}):
            d = x["terminal"]["commit"]["debit"] if "debit" in x["terminal"]["commit"] else None
            if d is None: d = x["event_debit"]
            w += d[0]; c += d[1]; n += 1
    return w, c, n
def show(r):
    if r["code"]: return "exit %d: %s" % (r["code"], r["err"][:300])
    p = r["end"].get("projection", r["end"]); return "%s paid %s" % (json.dumps({k: p[k] for k in ("result", "stop", "failure") if p.get(k) is not None}, ensure_ascii=False), paid(r))
