"""starts.py EVALUATOR SECOND_DIR [N] [SEED] : N starts of a4-pair drawn here, each run by the reference evaluator (both observers) and by the second
evaluator of `edition-four-whole/second/zero` (ev4.py, variant c12). Whole answers must agree. Besides, each event of the seven operations must cost what
freeze/myprice.py says, which was written from the page before the patch was opened. A first run with a large grant gives the costs; the
grant of the start is then laid at an edge of one event (exact, one short in work, in construction, in both) or left large, and a schedule may stop it.
Written for this review. Nothing of the author's checks is used."""
import sys, os, json, random, subprocess, collections, time
from concurrent.futures import ProcessPoolExecutor
sys.set_int_max_str_digits(0)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + "/../freeze")
import myprice
EXE, SECOND = sys.argv[1:3]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 2000; SEED = sys.argv[4] if len(sys.argv) > 4 else "judges-four"
sys.path.insert(0, SECOND)
OBS = ("ordinary", "linked-exact"); SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor"); OLD = ("add", "sub", "compare")
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))

def number(R):
    k = R.random()
    if k < .16: return 0
    if k < .30: return R.choice([1, 1, 2, 3])
    if k < .62: return R.randrange(2, 70)
    if k < .86: n = R.choice([31, 32, 33, 63, 64, 65, 127, 128, 129, R.randrange(7, 200)]); return max(0, 2**n + R.choice([-1, 0, 1]))
    return R.getrandbits(R.randrange(1, 260))

class Draw:
    """A program with typed holes: n number, t pair of numbers, o an option, x anything. Definitions f (root), g (rules over an option), and the entry d."""
    def __init__(s, R):
        s.R, s.pool, s.k, s.defs = R, {}, 0, {}
    def label(s, v):
        for l, w in s.pool.items():
            if w == v: return l
        l = "v%d" % len(s.pool); s.pool[l] = v; return l
    def num(s, R=None): return s.label(number(s.R))
    def site(s, node): s.k += 1; n = "s%d" % s.k; s.sites[n] = node; return n
    def leaf(s, want, env):
        R = s.R; have = [b for b, t in env if t == want or want == "x"]
        if have and R.random() < .55: return s.site(["local", R.choice(have)])
        if want in "nx": return s.site(["literal", s.num()])
        if want == "t": return s.site(["tuple", [s.site(["literal", s.num()]) for _ in range(2)]])
        return s.site(["case", "option", 1, s.site(["literal", s.num()])]) if R.random() < .6 else s.site(["case", "option", 0, s.site(["tuple", []])])
    def tree(s, want, depth, env):
        R = s.R
        if depth <= 0 or R.random() < .08: return s.leaf(want, env)
        sub = lambda w, e=env: s.tree(w, depth - 1, e)
        r = R.random()
        if r < .10:
            me = "s%d" % (s.k + 1); s.k += 1; t = R.choice("nnto"); a = sub(t); s.sites[me] = None
            s.sites[me] = ["let", a, sub(want, env + [(s.d + "." + me, t)])]; return me
        if r < .17 and s.name_ok("f") and want in "nx": return s.site(["call", "f", [sub("n"), sub("n")]])
        if r < .23 and s.name_ok("g") and want in "nx": return s.site(["call", "g", [sub("o")]])
        if r < .29:
            me = "s%d" % (s.k + 1); s.k += 1; a = sub("o"); s.sites[me] = None
            s.sites[me] = ["case_of", a, "option", [[1, sub(want, env + [(s.d + "." + me + ".b0", "n")])]], sub(want)]; return me
        if want == "x": want = R.choice("nnto")
        if want == "t": return s.site(["prim", "divmod", s.pair(sub)]) if R.random() < .7 else s.site(["tuple", [sub("n"), sub("n")]])
        if want == "o":
            return s.site(["get", sub("t"), sub("n")]) if R.random() < .6 else s.site(["case", "option", 1, sub("n")])
        r = R.random()
        if r < .8: return s.site(["prim", R.choice(SEVEN[:1] + SEVEN[2:] + ("shl", "shr", "add", "sub")), s.pair(sub)])
        if r < .9: return s.site(["length", sub("t")])
        return s.site(["prim", R.choice(SEVEN), [sub("t" if R.random() < .5 else "o"), sub("n")][::R.choice([1, -1])]])     # a wrong kind
    def pair(s, sub):
        a = sub("n"); return [a, a] if s.R.random() < .06 else [a, sub("n")]
    def name_ok(s, n): return s.d == "d" or (s.d == "f" and n == "g")
    def define(s, d, params, want, depth):
        s.d, s.sites = d, {}; root = s.tree(want, depth, [(d + "." + p, t) for p, t in params]); s.defs[d] = dict(parameters=[p for p, _ in params], root=root, sites=s.sites)
    def rules(s):
        s.d, s.sites = "g", {}; one = s.tree("n", 1, [("g.r0.y", "n")]); out = [dict(patterns=[["con", "option", 1, [["var", "y"]]]], body=one)]
        k = s.R.random()
        if k < .4: out.append(dict(patterns=[["var", "z"]], body=s.tree("n", 1, [])))
        elif k < .8: out.append(dict(patterns=[["con", "option", 0, [["var", "z"]]]], body=s.tree("n", 1, [])))
        s.defs["g"] = dict(parameters=["q"], rules=out, sites=s.sites)

def screened(doc):
    """a live primitive operand that is an analysis, through lets: redraw most of them"""
    for d in doc["program"]["definitions"].values():
        S = d["sites"]
        for n in S.values():
            ops = n[2] if n[0] == "prim" else n[1:] if n[0] in ("get", "length") else []
            for o in ops:
                while S[o][0] == "let": o = S[o][2]
                if S[o][0] == "case_of": return True
    return False

def draw(i):
    R = random.Random("%s/%d" % (SEED, i))
    for _ in range(60):
        D = Draw(R); D.rules(); D.define("f", [("a", "n"), ("b", "n")], "n", R.choice([1, 2]))
        arg = D.label(number(R)); D.define("d", [("p", "n")], R.choice("nnnttox"), R.choice([1, 1, 2, 2, 3, 4]))
        doc = dict(batch="R", start="r%d" % i, context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P",
                   schedule="no-external-interruption", scope="serial-root"), pool=D.pool, admissions=dict(h=arg), offered=["h"], builtin_pool=[], grant=dict(W=60000, C=40000),
                   declarations=[], program=dict(entry="d", definitions=D.defs), selection=["d", D.defs["d"]["root"], 1])
        if R.random() < .5:                                          # a definition that nobody calls need not be there
            t = json.dumps(D.defs["d"]["sites"])
            if '"call"' not in t: doc["program"]["definitions"] = {"d": D.defs["d"]}
        if not screened(doc) or R.random() < .03: return R, doc
    return R, doc

def run(doc, o):
    b = dump(doc).encode() + b"\n"
    p = subprocess.run([EXE, doc["batch"] + "/" + doc["start"], o, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=20)
    return p.returncode, p.stdout.decode(), p.stderr.decode()

def numbers(lines, doc):
    """what each name of a number stands for"""
    v = {l: x for l, x in doc["pool"].items() if type(x) is int}; v = {json.dumps(k): x for k, x in v.items()}; v['["canonical", "natural-zero"]'] = 0
    for L in lines:
        for f in L.get("fragments", ()):
            if f["phase"] == "Stage":
                for n in f.get("natural_stages", ()): v[json.dumps(n["reference"])] = n["natural"]
                if f.get("result_source", {}).get("kind") == "arity": v[json.dumps(f["reference"])] = f["arity"]
                if "natural" in f: v[json.dumps(f["reference"])] = f["natural"]
    return v

def priced(lines, doc, count):
    """each paid or refused event of the seven against myprice"""
    v = numbers(lines, doc); bad = []
    for L in lines:
        if L.get("event") not in SEVEN or L.get("requested") is None: continue
        x, y = (v.get(json.dumps(o["reference"])) for o in L["source"]["operands"]); W, C = L["balances_before"]
        row, w, c, res, kind = myprice.price(L["event"], x, y, W); count["row " + row + (" near" if row == "shr.natural" and myprice.bits(y) <= myprice.bits(myprice.bits(x)) else "")] += 1
        end = "certified" if w is None else "work" if w > W else "construction" if c > C else "paid"; stop = L["terminal"].get("stop", {})
        seen = "certified" if L["requested"][0] is None else stop.get("axis") or "paid"; count["end " + end] += 1
        if seen != end or w is not None and L["requested"][0] != w or end == "paid" and "commit" in L["terminal"] and L["event_debit"] != [w, c]: bad.append((L["site"], row, w, c, end, seen, L["requested"]))
        if end == "paid" and "commit" in L["terminal"] and row.endswith(("natural", "shl.zero")) and L["fragments"][-2]["natural"] != res: bad.append((L["site"], "result"))
        if row in ("divmod.short", "divmod.funded") and end == "paid" and "commit" in L["terminal"] and tuple(n["natural"] for n in L["fragments"][-2]["natural_stages"]) != tuple(res): bad.append((L["site"], "result"))
    return bad

def one(i):
    import ev4; ev4.use("c12")
    count = collections.Counter(); bad = []
    R, doc = draw(i); code, out, err = run(doc, "ordinary")
    if code == 0 and out.count("\n") > 1:
        ev = [L for L in map(json.loads, out.splitlines()) if L["kind"] == "private-event"]; seven = [L for L in ev if L["event"] in SEVEN and L["event_debit"] != [0, 0]] or [L for L in ev if L["event_debit"] != [0, 0]]
        how = R.choice(["large", "large", "exact", "w-1", "c-1", "both-1", "small"]) if seven else "large"
        if seven:
            L = R.choice(seven); w, c = L["event_debit"]; bw, bc = (a - b for a, b in zip(L["committed_pair"], L["event_debit"])); sp = lambda W, C: dict(W=max(0, W), C=max(0, C))
            if how == "exact": doc["grant"] = sp(bw + w, bc + c)
            if how == "w-1": doc["grant"] = sp(bw + w - 1, bc + c + R.choice([0, 5, -1]))
            if how == "c-1": doc["grant"] = sp(bw + w + R.choice([0, 7]), bc + c - 1)
            if how == "both-1": doc["grant"] = sp(bw + w - 1, bc + c - 1)
            if how == "small": doc["grant"] = sp(bw + R.randrange(0, w + 1), bc + R.randrange(0, c + 2))
        count["grant " + how] += 1
        if R.random() < .3:
            L = R.choice(seven if seven and R.random() < .8 else ev); after = R.choice(["before-quote", "hold", "commit"]); d = L["definition"]
            if L["event"] != "entry": doc["context"]["schedule"] = dict(selection=[d, L["occurrence"], L["visit"]], after=after, cause=R.choice(["tea", "memory guard", "stack guard", ""])); count["schedule " + after] += 1
    for o in OBS:
        a = run(doc, o); b = ev4.judge(dump(doc) + "\n", o); count["exit %d" % a[0]] += 1
        if a[:2] != tuple(b): bad.append(("differs", doc["start"], o, a[0], b[0], a[2][:200]))
        if a[0] == 0:
            Ls = [json.loads(l) for l in a[1].splitlines()]
            if Ls[-1]["kind"] == "public-projection": count["ends in " + ("+".join(sorted({"result", "stop", "failure"} & set(Ls[-1]["projection"]))))] += 1
            bad += [("price", doc["start"], o) + x for x in priced(Ls, doc, count)]
        elif not a[2].strip(): bad.append(("silent", doc["start"], o))
    return count, bad, dump(doc)

if __name__ == "__main__":
    t = time.time(); c = collections.Counter(); bad = []; docs = []
    with ProcessPoolExecutor(4) as ex:
        for a, b, d in ex.map(one, range(N), chunksize=20): c += a; bad += b; docs.append(d)
    if len(sys.argv) > 5: open(sys.argv[5], "w").write("\n".join(docs) + "\n")
    for k, v in sorted(c.items()): print("%-34s %d" % (k, v))
    print(N, "starts,", 2 * N, "runs,", len(bad), "faults, seed", SEED); [print(b) for b in bad[:12]]; print("%.0f s" % (time.time() - t), file=sys.stderr); sys.exit(bool(bad))
