"""The examples of PAGE.md E5-f, typed by hand before the evaluator ran. `python3 examples.py EVALUATOR` runs them."""
import json, subprocess, sys
def start(name, defs, pool, x, L=10**6, W=10**6, C=10**5, profile="a5-live", schedule="no-external-interruption", decl=()):
    """defs: {name: (parameters, body)} or {name: [(patterns, body), ..] with 'rules'}. A body is a nested tuple; a let or case may be named by ('as', name, e)."""
    out = {}
    for d, (params, body) in defs.items():
        sites = {}
        def put(e):
            s = None
            if e[0] == "as": _, s, e = e
            s = s or f"n{len(sites)}"; sites[s] = None; k = e[0]
            if k in ("local", "literal"): v = [k, e[1]]
            elif k == "prim": v = ["prim", e[1], [put(q) for q in e[2:]]]
            elif k == "tuple": v = ["tuple", [put(q) for q in e[1:]]]
            elif k == "call": v = ["call", e[1], [put(q) for q in e[2:]]]
            elif k == "let": a = put(e[1]); v = ["let", a, put(e[2])]
            elif k == "length": v = ["length", put(e[1])]
            elif k == "get": a = put(e[1]); v = ["get", a, put(e[2])]
            elif k == "case": v = ["case", e[1], e[2], put(e[3])]
            elif k == "case_of": a = put(e[1]); br = [[j, put(b)] for j, b in e[3]]; v = ["case_of", a, e[2], br, None if e[4] is None else put(e[4])]
            sites[s] = v; return s
        if isinstance(body, list):
            rules = [{"patterns": p, "body": put(b)} for p, b in body]; out[d] = {"parameters": params, "rules": rules, "sites": sites}
        else: root = put(body); out[d] = {"parameters": params, "root": root, "sites": sites}
    m = out["main"]; sel = ["main", m["root"], 1]
    g = {"W": W, "C": C}; g.update({"L": L} if profile == "a5-live" else {})
    return {"batch": "five", "start": name, "context": {"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
        "export": "b", "program": "P0", "schedule": schedule, "scope": "serial-root"}, "pool": pool, "admissions": {"input": x}, "offered": ["input"], "builtin_pool": [],
        "grant": g, "declarations": list(decl), "program": {"entry": "main", "definitions": out}, "selection": sel}
def run(ev, d, observer="ordinary"):
    raw = json.dumps(d, separators=(",", ":")).encode()
    p = subprocess.run([ev, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    return p.returncode, p.stdout, p.stderr
def checks(rows): return [[f["values"], f["calls"], f["names"], f["growth"]] for r in rows for f in r.get("fragments", []) if f["phase"] == "LiveCheck"]
v = lambda n: ("local", n); lit = lambda n: ("literal", n); X = v("main.x"); I = (["y"], v("i.y")); T = lambda *a: ("tuple", *a); N = {"seven": 7}
turn = lambda me, other: (["n"], ("case_of", ("call", "cmp", v(me + ".n")), "order", [(1, lit("zero"))], ("call", other, ("prim", "sub", v(me + ".n"), lit("one")))))
def turns(me, other): return (["n"], ("case_of", ("prim", "compare", v(me + ".n"), lit("zero")), "order", [(1, lit("zero"))], ("call", other, ("prim", "sub", v(me + ".n"), lit("one")))))
P = {"zero": 0, "one": 1, "two": 2, "seven": 7}
E = [
 ("1a", start("1a", {"main": (["x"], ("as", "t", ("let", T(X), ("call", "i", X)))), "i": I}, N, "seven"), [[0,0,0,1],[0,1,0,2]], 3),
 ("1b", start("1b", {"main": (["x"], ("as", "t", ("let", T(X), T(("call", "i", X))))), "i": I}, N, "seven"), [[0,0,0,1],[0,1,0,2],[2,1,0,3],[2,1,0,2]], 6),
 ("2", start("2", {"main": (["x"], ("call", "ping", X)), "ping": turns("ping", "pong"), "pong": turns("pong", "ping")}, P, "two"), [[0,0,0,1],[0,1,0,2],[0,1,0,1],[1,1,0,2],[1,1,0,1],[1,1,0,2]], 4),
 ("3", start("3", {"main": (["x"], ("call", "f", X)), "f": (["n"], ("case_of", ("prim", "compare", v("f.n"), lit("zero")), "order", [(1, lit("zero"))],
        ("prim", "add", v("f.n"), ("call", "f", ("prim", "sub", v("f.n"), lit("one"))))))}, P, "two"),
        [[0,0,0,1],[0,1,0,2],[0,1,0,1],[1,1,0,3],[1,2,2,2],[1,2,2,1],[2,2,2,3],[2,3,4,2],[1,2,2,1],[1,1,0,2]], 11),
 ("4a", start("4a", {"main": (["x"], ("as", "t", ("let", T(X, X), T(v("main.t"), v("main.t")))))}, N, "seven"), [[0,0,0,1],[0,1,0,3],[3,1,0,3]], 7),
 ("4b", start("4b", {"main": (["x"], T(T(X, X), T(X, X)))}, N, "seven"), [[0,0,0,1],[0,1,0,3],[3,1,0,3],[6,1,0,3]], 10),
 ("5a", start("5a", {"main": (["x"], ("get", ("prim", "divmod", X, lit("two")), lit("zero")))}, P, "seven"), [[0,0,0,1],[0,1,0,6]], 7),
 ("5b", start("5b", {"main": (["x"], ("as", "d", ("let", ("prim", "divmod", ("prim", "add", X, lit("one")), lit("zero")), T())))}, P, "seven"), [[0,0,0,1],[0,1,0,4],[4,1,0,3],[7,1,0,1]], 9),
 ("6a", start("6a", {"main": (["x"], ("length", T(X)))}, N, "seven", L=4), [[0,0,0,1],[0,1,0,2],[2,1,0,1]], 4),
 ("6b", start("6b", {"main": (["x"], ("length", T(X)))}, N, "seven", L=3), [[0,0,0,1],[0,1,0,2],[2,1,0,1]], 3)]
if __name__ == "__main__":
    bad = 0
    for name, d, want, most in E:
        code, out, err = run(sys.argv[1], d); rows = [json.loads(l) for l in out.splitlines()]
        if code or not rows: print(name, "BROKE", err[:200]); bad += 1; continue
        got, m = checks(rows), rows[-1].get("largest_alive"); ok = got == want and m == most; bad += not ok
        print(f"{name:<3} {'as by hand' if ok else 'DIFFERS'}  largest {m}" + ("" if ok else f"\n   got  {got}\n   hand {want}, {most}"))
        if name == "6b": print("   " + json.dumps(rows[-2]["fragments"][-1], separators=(",", ":")), rows[-2]["requested"], rows[-2]["deficits"], json.dumps(rows[-1]["projection"], separators=(",", ":")))
    sys.exit(bad > 0)
