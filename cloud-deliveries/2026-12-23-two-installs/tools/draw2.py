"""draw2.py FIRST LAST OLD NEW [NEW...]: own generator. Each start, both observers: exit, record and standard error byte for byte against OLD.
Half of the starts are then cut (a budget one below what a drawn step needs, or a stop from outside), a quarter get one slip in the raw text or the tree."""
import sys, json, random, subprocess, collections, concurrent.futures as cf
A, B, IM = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3:]
LONG = "q" * 180; EVIL = ["", "a", "A", "aa", "p", "x", "\u00df", "e\u0301", "\u00e9", "~0", "/", "~", "\x7f", " ", "\u200b", "\U0001f9f6", LONG, LONG + "a", "main", "order", "0", "00"]
class G:
    def __init__(s, j):
        s.r = random.Random("loom/two-installs/%d" % j); s.pool = {}; s.by = {}; s.c = 0; s.evil = s.r.random() < .5; s.bits = s.r.choice([2, 8, 31, 61, 65, 130, 700])
        s.unit = s.put(["tuple", []]); s.k = [s.put(i) for i in range(4)]
    def put(s, e):
        key = json.dumps(e)
        if key not in s.by: n = "c%d" % len(s.pool); s.pool[n] = e; s.by[key] = n
        return s.by[key]
    def num(s):
        r = s.r; v = r.choice([r.randrange(5), r.getrandbits(s.bits), 2 ** r.randrange(s.bits + 1), 2 ** r.randrange(1, s.bits + 1) - 1, 10 ** r.randrange(0, 30), 2 ** 60 + r.randrange(-2, 3), 2 ** 30 + r.randrange(-1, 2)])
        return s.put(v)
    def value(s, d):
        r = s.r; k = r.random()
        if d == 0 or k < .3: return r.choice([s.num(), s.unit])
        if k < .7: return s.put(["tuple", [s.value(d - 1) for _ in range(r.randrange(0, 4))]])
        c, n = r.choice([("option", 2), ("truth", 2), ("U", 3), ("u", 1)]); return s.put(["case", c, n, r.randrange(n), s.value(d - 1)])
    def deep(s, n):
        v = s.unit
        for i in range(n): v = s.put(["tuple", [v]] if i % 3 else ["case", "u", 1, 0, v])
        return v
    def nm(s, S):
        s.c += 1; n = (s.r.choice(EVIL) + s.r.choice(EVIL) if s.evil else "s")
        while n in S or n in ("", "entry") or "." in n: n += str(s.c)
        return n
    def e(s, S, env, d, D, live=False):
        r = s.r; m = s.nm(S); S[m] = 0; k = r.random() * (.84 if live else 1); op = lambda: s.e(S, env, d - 1, D, True); go = lambda en=env: s.e(S, en, d - 1, D)
        if d <= 0 or k < .13: S[m] = ["local", r.choice(env)] if r.random() < .6 else ["literal", r.choice([s.num(), s.unit, s.value(2)])]
        elif k < .38: S[m] = ["prim", r.choice(["add", "sub", "compare"]), [op(), op()]]
        elif k < .53: S[m] = ["tuple", [go() for _ in range(r.choice([0, 1, 1, 2, 3, 9]) if d < 3 else r.randrange(0, 4))]]
        elif k < .61: S[m] = ["get", op(), op()]
        elif k < .65: S[m] = ["length", op()]
        elif k < .77: i = go(); S[m] = ["let", i, s.e(S, env + [D + "." + m], d - 1, D, live)]
        elif k < .84: c, n = r.choice([("option", 2), ("truth", 2), ("U", 3), ("u", 1)]); S[m] = ["case", c, r.randrange(n), go()]
        elif k < .94:
            c, n = r.choice([("option", 2), ("order", 3), ("U", 3)]); x = op(); bs = r.sample(range(n), r.randrange(1, n + 1)); S[m] = ["case_of", x, c, [[j, go(env + ["%s.%s.b%d" % (D, m, i)])] for i, j in enumerate(bs)], go() if len(bs) < n or r.random() < .5 else None]
        else: f = r.choice(["f", "g"]) if D == "main" else "g" if D == "f" else None; S[m] = ["call", f, [go(), go()]] if f else ["literal", s.unit]
        return m
    def doc(s):
        r = s.r; defs = {}
        for D, ps in (("g", ["x", "y"]), ("f", ["x", "y"]), ("main", ["p"])):
            S = {}
            if D == "g" and r.random() < .5:
                rules = []; 
                for q, pat in enumerate(r.sample([[["con", "option", 1, [["var", "v"]]], ["var", "w"]], [["var", "v"], ["con", "order", 1, []]], [["con", "U", 2, [["var", "v"]]], ["con", "u", 0, [["var", "w"]]]], [["var", "v"], ["var", "w"]]], r.randrange(1, 4))):
                    vs = ["g.r%d.%s" % (q, z) for z in "vw" if '"var", "%s"' % z in json.dumps(pat)]; rules.append(dict(patterns=pat, body=s.e(S, vs, 2, "g")))
                defs[D] = dict(parameters=ps, rules=rules, sites=S)
            else: root = s.e(S, [D + "." + p for p in ps], r.randrange(1, 4 if D != "main" else 6), D); defs[D] = dict(parameters=ps, root=root, sites=S)
        if r.random() < .3:
            S = {"look": ["case_of", "t", "order", [[1, "end"]], "on"], "t": ["prim", "compare", ["i1", "z"]], "i1": ["local", "w.i"], "z": ["literal", s.k[0]], "end": ["local", "w.a"], "on": ["call", "w", ["m", "b"]], "m": ["prim", "sub", ["i2", "o"]], "i2": ["local", "w.i"], "o": ["literal", s.k[1]],
                 "b": r.choice([["prim", "add", ["a1", "a2"]], ["tuple", ["a1", "a2"]]]), "a1": ["local", "w.a"], "a2": ["local", "w.i"]}
            defs["w"] = dict(parameters=["i", "a"], root="look", sites=S); M = defs["main"]["sites"]; n = r.randrange(0, 25); q = next((k for k, p in s.pool.items() if p == n), None) or s.put(n)
            M["W0"] = ["let", "W1", defs["main"]["root"]]; M["W1"] = ["call", "w", ["W2", "W3"]]; M["W2"] = ["literal", q]; M["W3"] = ["literal", s.k[0]]; defs["main"]["root"] = "W0"
        x = s.deep(r.choice([5, 40, 300])) if r.random() < .12 else s.value(3); it = list(defs.items()); s.pool = {k: ["natural", v.bit_length(), bin(v)[:1:-1]] if type(v) is int and v > 3 and r.random() < .3 else v for k, v in s.pool.items()}; r.shuffle(it)
        return dict(batch="d", start="t", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"), pool=s.pool, admissions={"h": x}, offered=["h"],
            grant=dict(W=10 ** 8, C=10 ** 8), declarations=[["U", 3], ["u", 1]], program=dict(entry="main", definitions=dict(it)), selection=["main", r.choice(["entry", defs["main"]["root"]]), 1], builtin_pool=r.choice([[], [s.unit]]))
def ask(im, raw, o):
    p = subprocess.run([im, "d/t", o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60); return p.returncode, p.stdout, p.stderr
def kind(a):
    if a[0]: return "exit %d" % a[0]
    l = json.loads(a[1].splitlines()[-1]); p = l.get("projection") or {}; return "report" if l["kind"] == "pre-entry" else "result" if "result" in p else "no rule" if "failure" in p else "stop " + str(p.get("stop", {}).get("axis", "outside"))
def one(j):
    g = G(j); d = g.doc(); r = g.r; t = collections.Counter(); bad = []; enc = lambda d: json.dumps(d, ensure_ascii=False).encode("utf-8", "surrogatepass")
    def both(raw, what, obs=("ordinary", "linked-exact")):
        for o in obs:
            a = [ask(i, raw, o) for i in IM]; t[what + ": " + kind(a[0])] += 1; t["runs"] += 1; t["bytes"] += len(a[0][1])
            for i, b in zip(IM[1:], a[1:]):
                if a[0][:2] != b[:2]: bad.append((j, o, what, i[-12:], a[0][0], b[0], "RECORD OR EXIT", a[0][2][-150:], b[2][-150:]))
                elif a[0][2] != b[2]: bad.append((j, o, what, i[-12:], "words", a[0][2][-150:].decode(), b[2][-250:].decode()))
        return a[0]
    raw = enc(d); w = both(raw, "whole"); pays = [json.loads(l) for l in w[1].splitlines() if b'"committed_pair"' in l] if w[0] == 0 else []; u = r.random()
    if pays and u < .5:
        x = r.choice(pays); W, C = x["committed_pair"]
        if r.random() < .75: d["grant"] = r.choice([dict(W=max(W - 1, 0), C=C), dict(W=W, C=max(C - 1, 0)), dict(W=W, C=C)]); both(enc(d), "cut")
        else: d["context"]["schedule"] = dict(after=r.choice(["before-quote", "hold", "commit"]), cause="c\u00e9~", selection=[x["definition"], x["occurrence"], x.get("visit", 1)]); both(enc(d), "outside")
    elif u < .75:
        z = r.randrange(6); M = d["program"]["definitions"][r.choice(["main", "f", "g"])]["sites"]; q = r.choice(list(M))
        if z == 0: del M[q]
        elif z == 1: M[q] = ["local", "main.none"]
        elif z == 2: M["extra"] = ["literal", "c0"]
        elif z == 3: M[r.choice(list(M))] = M[q]
        elif z == 4: d["builtin_pool"] = [r.choice(list(d["pool"])) for _ in range(3)]
        raw = enc(d)
        if z == 5: i = r.randrange(len(raw)); raw = raw[:i] + r.choice([b"", b'"', b"}", b"0", b",", b"\xff"]) + raw[i + r.randrange(2):]
        both(raw, "slip")
    return t, bad
if __name__ == "__main__":
    T = collections.Counter(); bad = []; why = collections.Counter()
    with cf.ThreadPoolExecutor(3) as ex:
        for t, b in ex.map(one, range(A, B)): T += t; bad += b
    print(A, B, "starts", dict(sorted(T.items()))); print("DIFFERENT", len(bad), sum("RECORD OR EXIT" in b for b in bad), "of them in record or exit"); [print(b) for b in bad[:4]]
