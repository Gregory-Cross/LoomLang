"""Question 3 on the built reference evaluator of E3. Usage: real.py EVALUATOR STUDY_DIR
Bodies, names, slots and prices are taken from the private events; the start gives the rest."""
import json, math, subprocess, sys, time
sys.path.insert(0, sys.argv[2])
import answer, own
sys.set_int_max_str_digits(0)
EV = sys.argv[1]

def start(name, sites, pool, offer="z", extra=(), decl=(), grant=(10**9, 10**9)):
    pool = {"e": ["tuple", []], "o": ["case", "option", 2, 0, "e"], "z": 0, **pool}
    defs = {"d": {"parameters": ["p"], "root": "r", "sites": sites}, **dict(extra)}
    return {"admissions": {"h": offer}, "batch": "R", "builtin_pool": ["e", "o"],
            "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair"},
                        "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
            "declarations": [list(x) for x in decl], "grant": {"C": grant[1], "W": grant[0]}, "offered": ["h"], "pool": pool,
            "program": {"definitions": defs, "entry": "d"}, "selection": ["d", "entry", 1], "start": name}

def run(doc):
    raw = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    t = time.time()
    p = subprocess.run([EV, "R/" + doc["start"], "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=25)
    if p.returncode: raise SystemExit("%s: exit %d %s" % (doc["start"], p.returncode, p.stderr[:300]))
    lines = p.stdout.split(b"\n")[:-1]
    st = {}; zero = '["canonical","natural-zero"]'; nm = lambda r: r if type(r) is str else json.dumps(r, separators=(",", ":"))
    key = {l: (zero if e == 0 else l) for l, e in doc["pool"].items()}
    for l, e in doc["pool"].items():
        st[key[l]] = ("n", str(e)) if type(e) is int else ("n", str(sum(b << i for i, b in enumerate(e[2])))) if e[0] == "natural" else \
            ("t", [key[x] for x in e[1]]) if e[0] == "tuple" else ("c", e[1], str(e[3]), key[e[4]])
    paid = [0, 0]; last = None; bad = [l for l in lines[:-1] if b'"kind":"private-event"' not in l and b'"kind":"private-structure"' not in l]
    assert not bad
    for l in lines[:-1]:
        x = json.loads(l)
        if x["kind"] == "private-structure":
            if x["transition"] == "rule-selection" and x["selection"] == "unmatched": last = [nm(r) for r in x["failure"]["argument_references"]]
            continue
        paid = x["committed_pair"]
        res = x.get("result_source") or next((v["result_source"] for v in x.values() if type(v) is dict and "result_source" in v), None)
        for f in x["fragments"]:
            if f["phase"] == "Stage" and "slots" in f:
                h = f.get("header", {}); k = [nm(s) for s in f["slots"]]
                st[nm(f["reference"])] = ("t", k) if h["kind"] == "tuple" else ("c", h["choice"], str(h["alternative"]), k[0])
            elif f["phase"] == "Stage" and "natural" in f: st[nm(f["reference"])] = ("n", str(f["natural"]))
    proj = json.loads(lines[-1]); return raw, st, paid, proj, len(lines[-1]) + 1, last, time.time() - t, len(p.stdout)

def count(tags, rows, roots):
    dig = sum(len(r[1]) for r in rows if r[0] == "n"); heads = sum(r[0] != "n" for r in rows)
    slots = sum(len(r) - (1 if r[0] == "t" else 2) for r in rows if r[0] != "n")
    return dig + heads + slots

def judge(name, doc):
    raw, st, (W, C), proj, today, fail, sec, whole = run(doc)
    acc = proj["private_projection_accesses"]
    if "result" in proj["projection"]:
        shown = [proj["projection"]["result"]]; roots = [json.dumps(acc[0]["reference"], separators=(",", ":")) if type(acc[0]["reference"]) is list else acc[0]["reference"]]
    else: shown = proj["projection"]["failure"]["payload"]["arguments"]; roots = fail
    t = own.rows_of(st, roots); b = own.write(*t)
    ids = list(st); at = {k: i for i, k in enumerate(ids)}
    nodes = [["t", [at[c] for c in st[k][1]]] if st[k][0] == "t" else ["c", st[k][1], st[k][2], at[st[k][3]]] if st[k][0] == "c" else list(st[k]) for k in ids]
    assert answer.wire(answer.canonical(nodes, [at[r] for r in roots])) == b and answer.check(b)
    assert own.printed(*t) == [str(s) for s in shown], "table does not unfold to the printed answer"
    pool = len(json.dumps(doc["pool"], ensure_ascii=False, separators=(",", ":")).encode())
    I, L, B, R, N = len(raw), len(b), count(*t), len(roots), len(t[1]); S = I + C + 4; D = len(str(S))
    seen = set(); todo = list(roots); read = 0          # bodies reachable at the end, equal or not: what the writer reads
    while todo:
        x = todo.pop()
        if x in seen: continue
        seen.add(x); v = st[x]; read += len(v[1]) if v[0] == "n" else 1 + (len(v[1]) if v[0] == "t" else 1); todo += [] if v[0] == "n" else v[1] if v[0] == "t" else [v[3]]
    assert read <= pool + C + 3
    study = 116 + 2 * I + (10 + D) * S; mine = 73 + (10 + D) * S
    assert B <= pool + C + 3 and B + R <= S and L <= mine <= study, name
    print("%-9s I=%-7d W=%-7d C=%-6d today=%-9d accesses=%-7d table=%-7d rows=%-5d cells=%-6d read=%-6d study bound=%-9d mine=%-9d L/(S log S)=%.3f" % (
        name, I, W, C, today, len(acc), L, N, B, read, study, mine, L / (S * math.log10(S))))
    return L, S, C, W, I, today, whole

lit = lambda x: ["literal", x]
def doubling(n):  # loop(k,x) = case compare(k,0) of order.1 => x else loop(k-1, <x,x>)
    return start("loop%d" % n, {"r": ["call", "l", ["a", "b"]], "a": lit("k"), "b": lit("one")}, {"k": n, "one": 1}, extra={"l": {"parameters": ["k", "x"], "root": "r", "sites": loop(2)}}.items())
def loop(j):
    s = {"r": ["case_of", "c", "order", [[1, "y"]], "go"], "c": ["prim", "compare", ["c1", "c2"]], "c1": ["local", "l.k"], "c2": lit("z"), "y": ["local", "l.x"],
         "go": ["call", "l", ["m", "t"]], "m": ["prim", "sub", ["m1", "m2"]], "m1": ["local", "l.k"], "m2": lit("one"), "t": ["tuple", ["t%d" % i for i in range(j)]]}
    s.update({"t%d" % i: ["local", "l.x"] for i in range(j)}); return s

def sharp(d, j):
    """The study's growth family. Stopped just before the last read, since today's text could not be printed."""
    doc = start("sharp%d" % d, {"r": ["call", "l", ["a", "b"]], "a": lit("k"), "b": lit("one")}, {"k": d, "one": 1}, extra={"l": {"parameters": ["k", "x"], "root": "r", "sites": loop(j)}}.items())
    doc["context"]["schedule"] = {"selection": ["l", "y", 1], "after": "before-quote", "cause": "stop"}
    raw, st, (W, C), proj, _, _, sec, _ = run(doc)
    cell = {k: 1 if v[0] == "n" else 0 for k, v in st.items()}
    top = [k for k, v in st.items() if v[0] == "t" and len(v[1]) == j][-1]
    L = len(own.table(st, [top])); assert C == d * (j + 3) + 2 + sum(max(1, k.bit_length()) for k in range(d))
    N = d + 1; assert L == 16 + 9 + N - 1 + sum(7 + j + j * len(str(i)) for i in range(d)) + len(str(d))
    S = len(raw) + C + 4
    print("sharp d=%d j=%d: I=%d W=%d C=%d table=%d bound=%d L/(S log S)=%.3f; today's text would have %d digits of length" % (
        d, j, len(raw), W + 1, C, L, 73 + (10 + len(str(S))) * S, L / (S * math.log10(S)), len(str(j ** d))))

if __name__ == "__main__":
    P = {"r": ["local", "d.p"]}
    judge("nat", start("nat", P, {})); judge("empty", start("empty", P, {}, "e")); judge("none", start("none", P, {}, "o"))
    judge("bignat", start("bignat", P, {"b": 10**5000}, "b"))
    for d in (4, 8, 14):    # shared doubling in the pool, price 2 / 0
        pool = {"x0": 1, **{"x%d" % (i + 1): ["tuple", ["x%d" % i] * 2] for i in range(d)}}
        judge("pool%d" % d, start("pool%d" % d, P, pool, "x%d" % d))
    long = "n" * 20000
    judge("name1", start("name1", {"r": ["case", long, 0, "q"], "q": ["local", "d.p"]}, {}, decl=[(long, 1)]))
    s = {"r": ["tuple", ["c%d" % i for i in range(300)]]}
    for i in range(300): s["c%d" % i] = ["case", long, i, "p%d" % i]; s["p%d" % i] = ["local", "d.p"]
    judge("name300", start("name300", s, {}, decl=[(long, 300)]))                          # 300 tags, one long name
    s = {"c%d" % i: ["case", long, 0, "c%d" % (i + 1)] for i in range(60)}; s["r"] = s.pop("c0"); s["c60"] = ["local", "d.p"]
    judge("chain60", start("chain60", s, {}, decl=[(long, 1)]))
    wide = {"v%d" % i: i for i in range(1, 2000)}
    s = {"r": ["tuple", ["l%d" % i for i in range(1, 2000)]], **{"l%d" % i: lit("v%d" % i) for i in range(1, 2000)}}
    judge("wide", start("wide", s, wide))
    judge("wideread", start("wideread", P, {**wide, "w": ["tuple", list(wide)]}, "w"))      # C = 0
    judge("dead", start("dead", {"r": ["let", "t", "b"], "t": ["tuple", ["u"]], "u": lit("w"), "b": ["local", "d.p"]}, {**wide, "w": ["tuple", list(wide)]}))
    s = {"r": ["tuple", ["f%d" % i for i in range(200)]]}
    for i in range(200): s["f%d" % i] = ["tuple", ["g%d" % i, "h%d" % i]]; s["g%d" % i] = s["h%d" % i] = ["local", "d.p"]; s["h%d" % i] = lit("e")
    judge("equal200", start("equal200", s, {}))
    s = {"r": ["tuple", ["f%d" % i for i in range(200)]], **{"f%d" % i: ["tuple", []] for i in range(200)}}
    judge("empties", start("empties", s, {}))
    for d in (4, 8, 12, 14): judge("loop%d" % d, doubling(d))
    x14 = {"x0": 1, **{"x%d" % (i + 1): ["tuple", ["x%d" % i] * 2] for i in range(11)}}
    judge("fail40", start("fail40", {"r": ["call", "f", ["a%d" % i for i in range(40)]], **{"a%d" % i: ["local", "d.p"] for i in range(40)}}, x14, "x11",
          extra={"f": {"parameters": ["q%d" % i for i in range(40)], "rules": [{"patterns": [["con", "option", 1, []]] + [["var", "y%d" % i] for i in range(39)], "body": "b"}], "sites": {"b": lit("z")}}}.items()))
    sharp(8, 12); sharp(30, 30); sharp(100, 49)
    # planted: the bound with W, or with C, in the place of I + C; and today's text against it
    L, S, C, W, I, today, _ = judge("bignat", start("bignat", P, {"b": 10**5000}, "b"))
    print("planted: price alone,", "caught" if L > 73 + (10 + len(str(W + C + 4))) * (W + C + 4) else "NOT caught", "(W+C=%d, table %d bytes)" % (W + C, L))
    L, S, C, W, I, today, _ = judge("loop14", doubling(14)); print("planted: today's line,", "caught" if today > 73 + (10 + len(str(S))) * S else "NOT caught")
    for name, doc in (("pool17", start("pool17", P, {"x0": 1, **{"x%d" % (i + 1): ["tuple", ["x%d" % i] * 2] for i in range(17)}}, "x17")), ("loop40", doubling(40))):
        try: run(doc); print(name, "finished")
        except (SystemExit, subprocess.TimeoutExpired) as e: print(name, "today:", str(e)[:170])
