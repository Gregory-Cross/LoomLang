"""Checks of ev4.py against the pages' examples, plus independent checks of the tables."""
import copy, json, os, re, itertools
import ev4
HERE = os.path.dirname(os.path.abspath(__file__))
E = os.path.join(HERE, "compiler/m2/editions")
def blocks(p):
    return re.findall(r"~~~json\n(.*?)\n~~~", open(p, encoding="utf8").read(), re.S)
e4, e3 = blocks(E + "/E4/EDITION.md"), blocks(E + "/E3/EDITION.md")
start = json.loads(e4[0])
rec = ev4.run(start, "ordinary")
assert len(rec) == 5 and rec[3] == e4[1]; print("E4-i division line equal")

def mk(sites, pool, W=10**6, C=10**4, root="n", defs=None, sched=None, decl=(), sel=None, offered=None):
    s = copy.deepcopy(start)
    s["pool"] = pool; s["admissions"] = {"h": offered or next(iter(pool))}
    s["grant"] = {"W": W, "C": C}; s["declarations"] = list(decl)
    s["program"]["definitions"] = {"d": {"parameters": ["p"], "root": root, "sites": sites}, **(defs or {})}
    if sched: s["context"]["schedule"] = sched
    s["selection"] = sel or ["d", "entry", 1]
    return s
def P(doc, obs="linked-exact"): return [json.loads(x) for x in ev4.run(doc, obs)]
two = {"n": ["prim", "shl", ["a", "b"]], "a": ["literal", "x"], "b": ["literal", "y"]}
r = P(mk(two, {"x": 1, "y": 9}, 6, 1))
assert ev4.dumps(r[3]["fragments"]) == e4[2]; print("E4-i shift fragments equal")

# the E3 example: line 5 but for the profile, line 9 likewise, line 8 also but for its digits
ex = json.loads(e3[0]); ex["context"]["descriptors"]["profile"] = "a4-pair"
got = ev4.run(ex, "ordinary"); assert len(got) == 10
want = [b.replace("a3b-pair", "a4-pair") for b in e3[1:4]]
assert got[4] == want[0] and got[8] == want[2]
g, w = json.loads(got[7]), json.loads(want[1])
for o in (g, w):
    for f in o["fragments"]:
        for q in (f, f.get("publication", {})):
            for k in ("accesses", "digit_reads", "digit_ranges"): q.pop(k, None)
assert g == w; print("E3-h example equal")

# prices named in the pages
for op, x, y, w, c in [("mul",2,2,56,3),("mul",3,3,56,4),("divmod",1,2,45,5),("and",13,6,34,3),
        ("mul",6,7,82,6),("divmod",17,5,156,7),("divmod",7,0,8,3),("divmod",2,9,58,6),
        ("shl",5,3,40,6),("shr",40,3,38,3),("xor",12,5,36,4),("divmod",13,3,130,7)]:
    q = ev4.price(op, x, y, 10**9); assert (q["w"], q["c"]) == (w, c), (op, x, y, q)
print("prices of the pages equal")

# table against the descriptor, evaluated with its own formulas
D = json.load(open(E + "/E4/descriptor.json"))
bits = ev4.bits
def env(x, y):
    a, b = bits(x), bits(y)
    e = dict(x=x, y=y, a=a, b=b, m=max(a,b), u=2**b-1, l=0 if b==1 else 2**(b-1), bits=bits, max=max, min=min)
    e["f"] = (x ^ y).bit_length()-1 if x != y else 0
    return e
def member(S, n):
    if S["kind"] == "set": return n in S["members"]
    return S["lower"] <= n <= S["upper"] or n == S.get("point")
n = 0
occurring = {}
for x, y in itertools.product(range(40), range(40)):
    for op in ev4.SEVEN:
        q = ev4.price(op, x, y, 10**9); row = D["rows"][q["row"]]; e = env(x, y)
        e["p"] = 0
        e["R"] = eval(row["R"], e); e["p"] = eval(row["p"], e); e["T"] = eval(row["T"], e)
        e["gamma"] = eval(row["gamma"], e); wk = eval(row["work"], e)
        assert [q[k] for k in ("R","p","T","gamma","w","c")] == [e["R"],e["p"],e["T"],e["gamma"],wk,eval(row["c"], e)], (op,x,y)
        if q["S"]:
            assert member(q["S"], q["c"]); assert q["c"] <= q["R"]
            occurring.setdefault((q["row"], q["a"], q["b"]), (q["S"], set()))[1].add(q["c"])
        n += 1
        # ranges
        r = D["digit_ranges"].get(q["row"])
        if r and row["steps"] == "sized":
            e["c"] = q["c"]; e["t"] = min(e["a"],e["b"]) if op == "and" else e["m"]
            for phase, f in (("size", ev4.size_ranges), ("stage", ev4.stage_ranges)):
                if phase == "size" and op == "shr" and e["b"] > bits(e["a"]): continue  # far: no size pass
                want = [(i["position"], eval(i["first"], e), eval(i["last"], e), i["sweep"]) for i in r[phase]
                        if eval(i.get("if", "True").replace("a=1", "a==1"), e)]
                assert f(op, x, y, q["c"]) == want, (op, x, y, phase)
print("descriptor agrees on", n, "prices")
for (row, a, b), (S, seen) in occurring.items():
    if max(a, b) <= 5:
        full = set(S["members"]) if S["kind"] == "set" else set(range(S["lower"], S["upper"]+1)) | {S.get("point", S["lower"])}
        if row in ("mul.natural",) or True:
            miss = full - seen
            assert not miss or (row, a, b) == ("divmod.funded", 3, 2) and miss == {7}, (row, a, b, miss)
print("S is exactly what occurs, up to width 5")

# every op at every boundary, every schedule: invariants
cases = 0
vals = {"x": 13, "y": 3, "z": 0, "t": ["tuple", ["x"]], "big": 2**40}
for op in ("add", "sub", "compare") + ev4.SEVEN:
    for l, r in itertools.product(vals, vals):
        if op == "shl" and r == "big": pass
        sites = {"n": ["prim", op, ["a", "b"]], "a": ["literal", l], "b": ["literal", r]}
        for sched in (None, "before-quote", "hold", "commit"):
            sc = sched and {"selection": ["d", "n", 1], "after": sched, "cause": "c"}
            top = P(mk(sites, vals, 10**6, 10**4, sched=sc))[3]
            grants = [(10**6, 10**4)]
            if sched is None and top["requested"] and None not in top["requested"]:
                w, c = top["requested"]
                grants += [(w + 3, c), (w + 2, c), (w + 2, 0)] + ([(w + 3, c - 1)] if c else [])
            for W, C in grants:
                for line in P(mk(sites, vals, W, C, sched=sc)):
                    if line["kind"] != "private-event": continue
                    cases += 1
                    paid = "commit" in line["terminal"]
                    assert paid == (line["phase"] == "Commit") == line["debit_attempted"]
                    if line["phase"] == "Commit" and line["event"] == op:
                        assert line["settled"][0] >= 0 <= line["settled"][1]
print("boundary runs:", cases, "events")

# a huge refused shift, deep recursion, a long loop
r = P(mk(two, {"x": 5, "y": 10**3000}, 10**6, 10)); assert r[3]["requested"] == [None, None]
r = P(mk(two, {"x": 5, "y": 10**18}, 10**30, 10)); assert r[3]["phase"] == "ConstructionCheck"
rec = {"f": {"parameters": ["q"], "root": "c", "sites": {
    "c": ["case_of", "cmp", "order", [[1, "z"]], "s"], "cmp": ["prim", "compare", ["l", "k0"]],
    "l": ["local", "f.q"], "k0": ["literal", "zero"], "z": ["literal", "zero"],
    "s": ["prim", "add", ["o", "g"]], "o": ["literal", "one"], "g": ["call", "f", ["m"]],
    "m": ["prim", "sub", ["l2", "o2"]], "l2": ["local", "f.q"], "o2": ["literal", "one"]}}}
main = {"n": ["call", "f", ["a"]], "a": ["local", "d.p"]}
r = P(mk(main, {"n": 150, "zero": 0, "one": 1}, 10**9, 10**9, defs=rec), "ordinary")
assert r[-1]["projection"]["result"] == 150
loop = copy.deepcopy(rec); loop["f"]["sites"]["s"] = ["call", "f", ["m"]]
for k in "og": del loop["f"]["sites"][k]
r = P(mk(main, {"n": 5000, "zero": 0, "one": 1}, 10**9, 10**9, defs=loop), "ordinary")
assert r[-1]["projection"]["result"] == 0 and r[-2]["activation"] == 5002
nest = copy.deepcopy(rec); nest["f"]["sites"].update(s=["let", "g", "o"], o=["local", "f.s"])
r = P(mk(main, {"n": 3000, "zero": 0, "one": 1}, 10**9, 10**9, defs=nest), "ordinary")
assert r[-1]["projection"]["result"] == 0 and r[-2]["activation"] == 2
print("deep and long runs fine")

# structure: bare nones, unmatched call, cuts
sites = {"n": ["tuple", ["l", "g"]], "l": ["let", "an", "rd"], "an": ["case_of", "p1", "a", [[0, "k"], [1, "k2"]], None],
  "p1": ["local", "d.p"], "k": ["local", "d.an.b0"], "k2": ["local", "d.an.b1"], "rd": ["case_of", "rl", "a", [], "e"], "rl": ["local", "d.l"],
  "e": ["literal", "x"], "g": ["call", "f", ["b", "x2"]], "b": ["case_of", "p2", "a", [], "e2"], "p2": ["local", "d.p"], "e2": ["literal", "x"], "x2": ["literal", "x"]}
f = {"f": {"parameters": ["u", "v"], "rules": [{"patterns": [["var", "w"], ["con", "a", 0, []]], "body": "r"}], "sites": {"r": ["local", "f.r0.w"]}}}
r = P(mk(sites, {"x": 7}, decl=[["a", 2]], defs=f))
assert r[-1]["projection"]["failure"]["payload"] == {"arguments": ["option.0(\u27e8\u27e9)", 7], "definition": "f"}
sel = [l for l in r if l.get("transition") == "rule-selection"][0]
assert sel["rejected"][0]["discarded_bindings"][0]["argument_origin"]["occurrence"] == "b"
assert set(sel["ready_arguments"][0]) == {"origin", "paid_event", "position", "reference"}
W = r[-1]["projection"]["available"][0]
print(ev4.dumps(sel["ready_arguments"]))
sites = {"n": ["case_of", "m", "option", [], "e"], "m": ["case_of", "g", "option", [], "e1"], "g": ["call", "f", ["b", "x2"]], "b": ["literal", "x"], "x2": ["literal", "x"], "e": ["literal", "x"], "e1": ["literal", "x"]}
r = P(mk(sites, {"x": 7}, W=3, decl=[["a", 2]], defs=f))
assert [l.get("transition", l.get("event", l["kind"])) for l in r] == ["entry", "analysis-enter", "analysis-enter", "literal", "literal", "call", "rule-selection", "analysis-subject-cut", "analysis-subject-cut", "public-projection"]
assert r[7]["occurrence"] == "m"
r = P(mk(sites, {"x": 7}, decl=[["a", 2]], defs=f, sched={"selection": ["d", "g", 1], "after": "commit", "cause": "c"}))
assert [l.get("transition") for l in r][6:] == ["analysis-subject-cut", "analysis-subject-cut", None]
print("all good")

# every object of every record above has the member names of some table of MEMBERS
tables, cur = [], None
for ln in open(E + "/E4/MEMBERS.md", encoding="utf8"):
    if ln.startswith("| Member | When"): cur = (set(), set()); tables.append(cur)
    elif cur and (m := re.match(r"\| `(\w+)` \| ([^|]*) \|", ln)):
        cur[1].add(m[1]); (cur[0].add(m[1]) if not m[2].strip() else None)
    elif not ln.startswith("|"): cur = None
common = {"activation","available","batch","committed_prefix","definition","kind","observer","occurrence","site","start","start_context","transition"}
free = {"choices","descriptors","grant","schedule","head_coverage"}
seen = set()
def walk(o, name, stage=False):
    if isinstance(o, list):
        for x in o: walk(x, name)
    elif isinstance(o, dict):
        k = set(o)
        if name == "" and o["kind"] == "private-structure": assert common <= k; k -= common
        kk = [k] + ([k - {"phase"}] if o.get("phase") == "Stage" else [])
        ok = any(req <= q <= al for q in kk for req, al in tables)
        assert ok or name in free or (name == "later_readable_state" and not o) , (name, sorted(k))
        seen.add((name, tuple(sorted(k))))
        for n, x in o.items():
            if name not in free: walk(x, n)
def audit(doc):
    for obs in ("ordinary", "linked-exact"):
        for l in P(doc, obs): walk(l, "")
for op in ("add", "sub", "compare") + ev4.SEVEN:
    for l, r in itertools.product(vals, vals):
        st = {"n": ["prim", op, ["a", "b"]], "a": ["literal", l], "b": ["literal", r]}
        for W, C in ((10**6, 10**4), (10**6, 0), (3, 1), (20, 0), (2, 0)): audit(mk(st, vals, W, C))
        for a in ("before-quote", "hold", "commit"):
            audit(mk(st, vals, sched={"selection": ["d", "n", 1], "after": a, "cause": "c"}))
for W in range(0, 12):
    audit(mk(sites, {"x": 7}, W=W, decl=[["a", 2]], defs=f))
audit(ex)
for t in (["tuple", ["x", "o"]], ["tuple", []], 5):
    for i in (0, 1, 2, 9, ["tuple", []]):
        for W in range(1, 9):
            if t == i: continue
            pool = {"T": t, "x": 77, "o": ["case", "option", 2, 0, "em"], "em": ["tuple", []], "I": i}
            if t == ["tuple", []]: pool["o"][4] = "T"; del pool["em"]
            if i == ["tuple", []]: pool.pop("em", None); pool["o"][4] = "I"
            q = {"n": ["tuple", ["g", "ln", "cs"]], "g": ["get", "a", "b"], "a": ["literal", "T"], "b": ["literal", "I"], "ln": ["length", "a2"], "a2": ["literal", "T"], "cs": ["case", "option", 0, "z"], "z": ["tuple", []]}
            audit(mk(q, pool, W=W if W < 8 else 99, C=9))
pats = {"f": {"parameters": ["u"], "rules": [{"patterns": [["con", "a", 0, [["con", "a", 1, []]]]], "body": "r"}, {"patterns": [["con", "a", 0, [["var", "v"]]]], "body": "r1"}],
   "sites": {"r": ["local", "d.p"], "r1": ["let", "q", "q1"], "q": ["local", "f.r1.v"], "q1": ["case_of", "q2", "a", [[1, "q3"]], "q4"], "q2": ["local", "f.r1.q" if 0 else "f.r1"], "q3": ["local", "f.q1.b0"], "q4": ["literal", "x"]}}}
pats["f"]["sites"]["r"] = ["literal", "x"]
for inner in (["case", "a", 2, 1, "x"], ["case", "a", 2, 1, "em"], ["case", "a", 2, 0, "x"], 8):
    audit(mk({"n": ["call", "f", ["c"]], "c": ["case", "a", 0, "l"], "l": ["literal", "in"]}, {"x": 7, "in": inner, "em": ["tuple", []]}, decl=[["a", 2]], defs=pats))
print("member names fit the tables;", len(seen), "shapes")
