#!/usr/bin/env python3
"""Drawn starts of a4-pair: the blind evaluator (../blind/ev4.py) against the evaluator of the repository, every byte and the exit, both observers.
    python3 drawn.py EVALUATOR COUNT SEED [STARTS_OUT.jsonl]
Two kinds. One operation on two operands at an edge, with the grant exactly at, one below or far from what the operation needs. And programs of two to seven
operations with lets, rules, analyses, tuples, shared operands and stops from outside; the grant is set to what an event in the middle of the run needs, or one less,
so that something else would have run after it. Counts the outcomes by kind, since two sides can agree by both doing nothing."""
import collections, json, os, random, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../blind")); import ev4
sys.setrecursionlimit(100000); sys.set_int_max_str_digits(0)
OPS = ("mul", "divmod", "shl", "shr", "and", "or", "xor"); OLD = ("add", "sub", "compare")
R = random.Random(int(sys.argv[3])) if __name__ == "__main__" else random.Random(0)
def edge():
    k = R.choice((0, 1, 1, 2, 2, 3, 3, 4, 5, 6, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65, 95, 96, 97, 127, 128, 129, R.randrange(1, 140)))
    n = R.choice(((1 << k) - 1, 1 << k, (1 << k) + 1, (1 << k) + (1 << (k // 2)), (1 << k) ^ R.getrandbits(k + 1), R.getrandbits(k + 1), (1 << k + 1) - 1 - (1 << k // 2)))
    return max(0, n)
def pairs(op):
    x = edge(); y = R.choice((x, x + 1, max(0, x - 1), 0, 1, edge(), edge(), edge(), 2 * x, x // 2))
    if op == "shl": y = R.choice((0, 1, 2, 3, 4, 7, 8, 31, 32, 33, 63, 64, 65, R.randrange(200), R.randrange(200), 1 << R.randrange(8, 300)))
    if op == "shr": y = R.choice((0, 1, max(0, x.bit_length() + R.choice((-2, -1, 0, 1))), R.randrange(150), 32, 64, 1 << max(0, x.bit_length()).bit_length(), (1 << max(1, x.bit_length()).bit_length()) - 1, 1 << R.randrange(300)))
    if op == "divmod" and y and R.random() < .4: q = R.choice((0, 1, 2, edge())); x = y * q + R.choice((0, y - 1, y // 2, R.randrange(y)))
    if op == "xor" and R.random() < .3: y = x ^ R.getrandbits(R.choice((1, 1, 32, 33)))
    if op == "mul" and R.random() < .3: x, y = (1 << R.choice((16, 32, 64))) - 1, (1 << R.choice((16, 32, 64))) + R.choice((-1, 0, 1))
    return x, y
def doc(name, pool, sites, root, x, defs=(), sched="no-external-interruption", sel=None, decl=(), builtin=()):
    d = {"d": dict(parameters=["p"], root=root, sites=sites)}; d.update(defs)
    return dict(batch="D", start=name, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule=sched, scope="serial-root"),
        pool=pool, admissions=dict(h=x), offered=["h"], builtin_pool=list(builtin), grant=dict(W=1, C=1), declarations=list(decl), program=dict(entry="d", definitions=d), selection=sel or ["d", root, 1])
class Pool:
    def __init__(s): s.v, s.n = {}, {}
    def num(s, n):
        if n not in s.n: s.n[n] = "n%d" % len(s.v); w = max(1, n.bit_length()); s.v[s.n[n]] = n if R.random() < .8 else ["natural", w, bin(n)[2:][::-1]]
        return s.n[n]
    def tup(s, ls):
        t = ["tuple", ls]
        for k, v in s.v.items():
            if v == t: return k
        k = "t%d" % len(s.v); s.v[k] = t; return k
def one(name):
    op = R.choice(OPS); x, y = pairs(op); p = Pool(); a, b = p.num(x), p.num(y)
    s = dict(r=["prim", op, ["a", "b"]], a=["local", "d.p"], b=["literal", b]); 
    if R.random() < .08:
        t = p.tup([a, b]); s["a" if R.random() < .5 else "b"] = ["literal", t]
    if R.random() < .1: s["r"][2] = ["a", "a"]; del s["b"]
    return doc(name, p.v, s, "r", a)
def program(name):
    p = Pool(); sites = {}; count = [0]; env = ["d.p"]; ops = [R.randrange(2, 8)]
    def new(node): count[0] += 1; k = "s%d" % count[0]; sites[k] = node; return k
    def small(): return new(["literal", p.num(R.choice((0, 0, 1, 1, 2, 3, 5, 31, 32, 33)))])
    def atom(env):
        r = R.random()
        if r < .45: return new(["local", R.choice(env)])
        if r < .97: return new(["literal", p.num(edge())])
        return new(["literal", p.tup([p.num(edge()), p.num(R.choice((0, 1, 2)))])])
    def term(env, d):
        if d == 0 or ops[0] <= 0: return atom(env)
        r = R.random()
        if r < .62:
            ops[0] -= 1; op = R.choice(OPS + OPS + OLD); left = term(env, d - 1)
            if R.random() < .1: return new(["prim", op, [left, left]])
            right = small() if op in ("shl", "shr") and R.random() < .7 else term(env, d - 1)
            k = new(["prim", op, [left, right]])
            if op == "divmod" and R.random() < .75: return new(["get", k, new(["literal", p.num(R.choice((0, 1, 1, 2)))])])
            return k
        if r < .78:
            k = new(None); init = term(env, d - 1); body = term(env + ["d." + k, "d." + k], d - 1); sites[k] = ["let", init, body]; return k
        if r < .84: return new(["tuple", [term(env, d - 1) for _ in range(R.randrange(0, 3))]])
        if r < .87: return new(["length", term(env, d - 1)])
        if r < .93: return new(["call", "f", [term(env, d - 1)]])
        if r < .96: return new(["case", "option", 1, term(env, d - 1)])
        return new(["call", "g", [term(env, d - 1)]])
    x = edge(); offered = p.num(x); root = term(env, R.randrange(2, 5)); o = R.choice(OPS); one = p.num(R.choice((1, 3, 32)))
    defs = {"f": dict(parameters=["u"], rules=[dict(patterns=[["con", "option", 1, [["var", "w"]]]], body="i"), dict(patterns=[["var", "v"]], body="j")], sites=dict(i=["prim", o, ["k", "l"]], k=["local", "f.r0.w"], l=["literal", one], j=["prim", R.choice(OPS), ["m", "n"]], m=["local", "f.r1.v"], n=["literal", one])),
            "g": dict(parameters=["u"], root="i", sites=dict(i=["case_of", "k", "order", [[0, "x0"], [2, "x2"]], "z"], k=["prim", "compare", ["m", "n"]], m=["local", "g.u"], n=["literal", one], x0=["prim", o, ["y0", "y1"]], y0=["local", "g.u"], y1=["local", "g.u"], x2=["local", "g.i.b1"], z=["local", "g.u"]))}
    return doc(name, p.v, sites, root, offered, defs)
def balances(lines):
    """For each event what the grant has to be for it to fit exactly: (work, construction)."""
    out = []
    for l in lines:
        j = json.loads(l)
        if j["kind"] == "private-event" and j["debit_attempted"]: out.append((j["committed_pair"][0], j["committed_pair"][1], j))
    return out
def grants(d):
    big = 10 ** 9; d["grant"] = dict(W=big, C=big)
    ev = balances(ev4.run(d, "ordinary")); w, c, j = R.choice(ev[1:] or ev); W, C, _ = ev[-1]
    sites = [e for e in ev if e[2]["event"] in OPS]
    if sites and R.random() < .8: w, c, j = R.choice(sites)
    # a selection at a let or an analysis is a ground (E3-d, structural-selection), so only priced sites are chosen, also some that no run reaches
    priced = [[k, s, R.choice((1, 1, 2))] for k, f in d["program"]["definitions"].items() for s, n in f["sites"].items() if n[0] not in ("let", "case_of")]
    d["selection"] = [j["definition"], j["occurrence"], j["visit"]] if R.random() < .8 else R.choice(priced)
    before = [e for e in ev if e[0] < w]; spent = before[-1][0] if before else 0
    kind = R.choice(("whole", "whole", "at", "work -1", "work -1", "construction -1", "construction -1", "both -1", "C=0 there", "little work", "certified edge"))
    g = dict(whole=(W, C), at=(w, c)).get(kind) or {"work -1": (w - 1, C + 5), "construction -1": (W + 5, max(0, c - 1)), "both -1": (w - 1, max(0, c - 1)), "C=0 there": (W, before[-1][1] if before else 0), "little work": (spent + R.randrange(1, 60), R.randrange(0, 80)), "certified edge": (spent + max(0, (1 << R.randrange(1, 9)) + R.choice((-1, 0))), R.randrange(0, 40))}[kind]
    d["grant"] = dict(W=g[0], C=g[1])
    if R.random() < .12: d["context"]["schedule"] = dict(selection=[j["definition"], j["occurrence"], j["visit"]], after=R.choice(("before-quote", "hold", "commit")), cause="host"); kind += ", stop from outside"
    return kind
def main():
    evaluator, count = sys.argv[1], int(sys.argv[2]); seen = collections.Counter(); kinds = collections.Counter(); ops = collections.Counter(); bad = 0; out = open(sys.argv[4], "w") if len(sys.argv) > 4 else None
    for i in range(count):
        d = (one if i % 2 else program)("s%d" % i)
        try: kind = grants(d)
        except (ev4.Incomplete, IndexError): seen["not judged: beyond the blind evaluator's own limit"] += 1; continue
        raw = (json.dumps(d, separators=(",", ":")) + "\n").encode()
        if out: out.write(raw.decode())
        for o in ("ordinary", "linked-exact"):
            q = subprocess.run([evaluator, "D/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
            if q.returncode == 2 and b"live primitive operand" in q.stderr: seen["screen"] += 1; continue
            try: mine = "".join(l + "\n" for l in ev4.run(d, o)).encode()
            except ev4.Incomplete: seen["incomplete here"] += 1; continue
            if q.returncode or mine != q.stdout:
                bad += 1; print("DIFFERENT", d["start"], o, q.returncode, q.stderr[:200], raw.decode()[:3000] if bad < 4 else ""); continue
            last = json.loads(q.stdout.splitlines()[-1])["projection"]; lines = q.stdout.splitlines(); j = json.loads(next(l for l in reversed(lines) if b'"private-event"' in l)) 
            stop = j["terminal"].get("stop"); seen["equal"] += 1
            kinds[("refused for " + stop["axis"] + " at " + j["phase"] if stop and "axis" in stop else "stop from outside, " + j["phase"] if stop else "ended") + (" at one of the seven" if stop and j["event"] in OPS else "")] += 1
            for l in lines:
                if b'"route":"' in l and b'"primitive"' in l:
                    e = json.loads(l)
                    if e["debit_attempted"]: ops[e["primitive"]["route"]] += 1
    print(json.dumps(dict(starts=count, seen=seen, ends=kinds, paid=ops, different=bad), indent=1, sort_keys=True)); return 1 if bad else 0
if __name__ == "__main__": sys.exit(main())
