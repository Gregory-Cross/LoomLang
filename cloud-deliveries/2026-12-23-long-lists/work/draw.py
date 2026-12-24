"""draw.py SEED COUNT: programs drawn at random for the profile x-put-pair, one document in a line."""
import json, random, sys
import kit
from kit import K, L
def program(r):
    names = [f"f{k}" for k in range(r.randrange(1, 4))]; ar = {f: r.randrange(1, 4) for f in names}
    loops = {f for f in names if r.random() < .35 and ar[f] >= 2}
    uid = [0]
    def fresh(): uid[0] += 1; return f"x{uid[0]}"
    def val(d=2):
        c = r.random()
        if d == 0 or c < .55: return r.choice([0, 0, 1, 1, 2, 3, 4, 5, 7, 8, 15, 16, r.randrange(300), 2**r.randrange(70)])
        if c < .85: return tuple(val(d - 1) for _ in range(r.randrange(0, 6)))
        return K(*r.choice([("option", 0), ("option", 1), ("truth", 1), ("order", 2), ("q", 0), ("q", 2)]), val(d - 1))
    def expr(scope, later, d, want):
        """scope: names; want: num, tup or any. One in twelve asks for something else, so wrong kinds arise."""
        if r.random() < .08: want = r.choice(["num", "tup", "any"])
        go = lambda w: expr(scope, later, d - 1, w)
        if d <= 0 or r.random() < .12:
            if scope and r.random() < .7: return r.choice(scope)
            if want == "num": return L(r.choice([0, 1, 2, 3, 4, 6, 7, 9, 31, 2**40]))
            if want == "tup": return L(tuple(val(1) for _ in range(r.choice([0, 1, 2, 3, 3, 4, 7, 8]))))
            return L(val())
        c = r.random()
        if want == "num": opts = ["add", "sub", "len", "len", "get", "let", "call"]
        elif want == "tup": opts = ["put"] * 7 + ["tup", "tup", "cmp", "let", "call", "get"]
        else: opts = ["put"] * 4 + ["tup", "case", "of", "of", "let", "call", "cmp", "add", "get"]
        o = r.choice(opts)
        if o == "put":
            t = go("tup"); i = ("len", go("tup")) if r.random() < .25 else L(r.choice([0, 0, 1, 1, 2, 3, 4, 5, 7, 8, 9])) if r.random() < .6 else go("num")
            return ("put", t, i, go(r.choice(["any", "num", "tup"])))
        if o in ("add", "sub", "cmp"): return (o, go("num"), go("num"))
        if o == "len": return ("len", go("tup"))
        if o == "get": return ("get", go("tup"), go("num"))
        if o == "tup": return ("tup", *[go("any") for _ in range(r.randrange(0, 5))])
        if o == "case": return ("case", *r.choice([("option", 1), ("truth", 0), ("q", 1), ("q", 2)]), go("any"))
        if o == "let": x = fresh(); return ("let", x, go(r.choice(["tup", "any"])), expr(scope + [x], later, d - 1, want))
        if o == "call":
            if not later: return go(want)
            f = r.choice(later)
            args = [L(r.randrange(0, 5)) if f in loops and k == 0 else go(r.choice(["tup", "any"])) for k in range(ar[f])]
            return ("call", f, *args)
        ch, n = r.choice([("option", 2), ("truth", 2), ("order", 3), ("q", 3)])
        js = r.sample(range(n), r.randrange(1, n + 1)); x = fresh()
        arms = {j: (x, expr(scope + [x], later, d - 1, want)) for j in js}
        return ("of", go("any"), ch, arms, None if len(js) == n and r.random() < .7 else go(want))
    defs = {"main": (("p",), expr(["p"], names, r.randrange(2, 6), "tup"))}
    for k, f in enumerate(names):
        ps = tuple(f"a{j}" for j in range(ar[f])); later = names[k + 1:]
        if f in loops:   # counts its first parameter down; the others change on the way
            args = [expr(list(ps), later, 2, "tup") for _ in ps[1:]]
            body = ("of", ("get", L((K("option", 1, ()),)), "a0"), "option", {1: (fresh(), ps[1])}, ("call", f, ("sub", "a0", L(1)), *args))
        else: body = expr(list(ps), later, r.randrange(1, 4), r.choice(["tup", "any", "num"]))
        defs[f] = (ps, body)
    if r.random() < .25:   # versions: each put starts from any earlier one, and all are held and shown at the end
        vs = [fresh() for _ in range(r.randrange(2, 6))]; have = ["p"]; steps = []
        for v in vs:
            i = ("len", r.choice(have)) if r.random() < .3 else L(r.randrange(0, 6))
            steps.append((v, ("put", r.choice(have), i, expr(list(have), names, 1, "any")))); have.append(v)
        body = ("tup", *have)
        for v, e in reversed(steps): body = ("let", v, e, body)
        defs["main"] = (("p",), body)
    return defs, val(3) if r.random() < .3 else tuple(val(2) for _ in range(r.randrange(0, 9)))
def document(seed, W=10**9, C=10**9):
    r = random.Random(seed); defs, x = program(r)
    doc = kit.start(defs, "main", x, W, C, {"q": 3}, "x-put-pair", f"d{seed}"); doc["batch"] = "DR"
    if r.random() < .12:   # the host stops one visit of one site; most often a put
        sites = [(d, s) for d, v in doc["program"]["definitions"].items() for s, n in v["sites"].items() if n[0] not in ("let", "case_of")]
        some = [x for x in sites if doc["program"]["definitions"][x[0]]["sites"][x[1]][0] == "put"]
        d, s = r.choice(some if some and r.random() < .8 else sites)
        doc["context"]["schedule"] = {"selection": [d, s, 1], "after": r.choice(["before-quote", "hold", "commit"]), "cause": "c"}
    if r.random() < .15:   # part of the definitions as rules
        for d, v in doc["program"]["definitions"].items():
            if d != "main" and len(v["parameters"]) == 1:
                name = v["parameters"][0]; root = v.pop("root")
                v["rules"] = [{"patterns": [["con", "option", 1, [["var", name]]]], "body": root}]
                for n in v["sites"].values():
                    if n[0] == "local" and n[1] == f"{d}.{name}": n[1] = f"{d}.r0.{name}"
                v["parameters"] = ["w"]
                if r.random() < .6:
                    v["rules"].append({"patterns": [["var", "z"]], "body": "last"}); v["sites"]["last"] = ["local", f"{d}.r1.z"]
    return doc
if __name__ == "__main__":
    a, n = int(sys.argv[1]), int(sys.argv[2])
    for k in range(a, a + n): sys.stdout.buffer.write(kit.raw(document(k)) + b"\n")
