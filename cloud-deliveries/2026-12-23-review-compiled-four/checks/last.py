"""Calls in last place, written by hand: long runs in one frame, the bound on open calls, permutations, repetitions, 1 to 14 arguments. A stack of 2 MB, as the image has on Windows."""
import json, resource, sys, rc
from progs import judge
if __name__ == "__main__": resource.setrlimit(resource.RLIMIT_STACK, (2 << 20, 2 << 20))
def program(defs, pool=None, n=5, W=10**7, C=10**7, stop="no-external-interruption"):
    """defs: name -> (parameters, expression). An expression is a name with a dot, a number, or [op, ...]; let: ["let", e, lambda binder: e]."""
    pool = {"e": ["tuple", []], "none": ["case", "option", 2, 0, "e"], **(pool or {})}; out = {}
    def lit(v): pool.setdefault(f"n{v}", v); return ["literal", f"n{v}"]
    for f, (ps, body) in defs.items():
        sites = {}
        def put(e):
            s = f"s{len(sites)}"; sites[s] = None
            if isinstance(e, int): sites[s] = lit(e)
            elif isinstance(e, str): sites[s] = ["local", f"{f}.{e}"] if e not in pool else ["literal", e]
            elif e[0] == "let": a = put(e[1]); sites[s] = ["let", a, put(e[2](s))]
            elif e[0] == "if0": t = put(["compare", e[1], 0]); sites[s] = ["case_of", t, "order", [[1, put(e[2])]], put(e[3])]
            elif e[0] == "opt": t = put(e[1]); sites[s] = ["case_of", t, "option", [[1, put(e[2])]], None if e[3] is None else put(e[3])]
            elif e[0] in ("get", "length"): sites[s] = [e[0], *map(put, e[1:])]
            elif e[0] == "tuple": sites[s] = ["tuple", list(map(put, e[1:]))]
            elif e[0] == "call": sites[s] = ["call", e[1], list(map(put, e[2:]))]
            else: sites[s] = ["prim", e[0], list(map(put, e[1:]))]
            return s
        out[f] = dict(parameters=ps, root=put(body), sites=sites)
    v = next((k for k, x in pool.items() if x == n and not isinstance(x, list)), None)
    if v is None: v = "in"; pool[v] = n
    return json.dumps(dict(batch="RL", start="s", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule=stop, scope="serial-root"),
        pool=pool, admissions=dict(h=v), offered=["h"], builtin_pool=[], grant=dict(W=W, C=C), declarations=[], program=dict(entry="d", definitions=out), selection=["d", "entry", 1]), separators=(",", ":")).encode()
less = lambda x: ["sub", x, 1]
P = dict(
  turns=lambda n: program(dict(d=(["p"], ["tuple", ["call", "f", "p", 1, 2, 3]]), f=(["n", "a", "b", "c"], ["if0", "n", ["tuple", "a", "b", "c"], ["call", "g", "c", "a", "b", less("n")]]), g=(["c", "a", "b", "n"], ["let", ["xor", "a", "n"], lambda t: ["call", "f", "n", t, "c", "b"]])), n=n),
  same_twice=lambda n: program(dict(d=(["p"], ["call", "f", "p", 7]), f=(["n", "a"], ["if0", "n", "a", ["call", "g", less("n"), "a", "a", "n", "a"]]), g=(["n", "a", "b", "m", "c"], ["call", "f", "n", ["tuple", "a", "b"]])), n=n),
  widths=lambda n: program(dict(d=(["p"], ["add", 0, ["call", "f", "p"]]), f=(["n"], ["if0", "n", 9, ["call", "w", less("n"), *(["n"] * 13)]]), w=(["n"] + [f"q{i}" for i in range(13)], ["let", ["add", "q0", "q12"], lambda t: ["call", "h", "q3", "n", t]]), h=(["x", "n", "y"], ["call", "f", "n"])), n=n),
  grows=lambda n: program(dict(d=(["p"], ["call", "f", "p"]), f=(["n"], ["if0", "n", 0, ["add", 1, ["call", "g", less("n")]]]), g=(["n"], ["call", "h", "n", "n"]), h=(["n", "m"], ["call", "f", "m"])), n=n),
  grows_and_ends_handed=lambda n: program(dict(d=(["p"], ["add", 1, ["call", "f", "p"]]), f=(["n"], ["if0", "n", ["call", "z", 40, 1], ["add", 1, ["call", "f", less("n")]]]), z=(["k", "s"], ["if0", "k", "s", ["call", "y", "s", less("k")]]), y=(["s", "k"], ["call", "z", "k", ["add", "s", "k"]])), n=n),
  entry_again=lambda n: program(dict(d=(["p"], ["if0", "p", 5, ["call", "f", less("p"), "p"]]), f=(["n", "m"], ["call", "d", "n"])), n=n),
  entry_inside=lambda n: program(dict(d=(["p"], ["if0", "p", 5, ["add", 1, ["call", "f", less("p"), "p"]]]), f=(["n", "m"], ["call", "d", "n"])), n=n),
  bare=lambda n: program(dict(d=(["p"], ["tuple", ["call", "f", "p", "p"]]), f=(["n", "x"], ["if0", "n", "x", ["call", "g", less("n"), ["opt", "n", 1, "none"]]]), g=(["n", "x"], ["opt", "x", ["call", "f", "n", 3], ["call", "f", "n", ["let", "x", lambda t: t]]])), n=n),
  open_around=lambda n: program(dict(d=(["p"], ["tuple", "p", ["get", ["tuple", ["call", "f", "p", 0], "p"], 0], ["opt", ["call", "f", "p", 1], 1, 2]]), f=(["n", "x"], ["if0", "n", ["divmod", 100, "x"], ["call", "g", "x", less("n")]]), g=(["x", "n"], ["let", ["call", "k", "x"], lambda t: ["call", "f", "n", t]]), k=(["x"], ["call", "l", "x", "x"]), l=(["a", "b"], ["add", "a", "b"])), n=n))
if __name__ == "__main__":
    for mode in ("production", "development"):
        for name, make in P.items():
            for n in (0, 1, 2, 7, 33, 63, 64, 65, 200, 500) if name[:5] != "same_" else (0, 1, 2, 7, 12):
                raw = make(n)
                image, meta = rc.build(raw, mode); said, bad, eo = judge(image, raw, "ordinary" if n % 2 else "linked-exact")
                if n in (0, 7, 65, 500) or bad: print(mode, name, n, said, "lines", len(eo.splitlines()), "D", meta["stack"]["D"], "B", meta["B"], "hands", len(meta["hands"]), bad, flush=True)
