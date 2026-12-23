"""python3 -B evaluate.py REF SELFCHECK-start.json few_fours.out PART SEED COUNT [DOC-B] > evaluate_PART.out
Runs on the reference evaluator (output streamed, only the last records kept). PART: named (all named tables, single-four tables, other entries,
grants, refused documents; SEED = short: the tables only), random (COUNT random mutants), plant (a program with a fault: the comparison must fail)."""
import collections, copy, json, os, subprocess, sys, tempfile
from tables import *
REF, START, FEW, PART, SEED, COUNT = sys.argv[1:7]; doc = json.load(open(START))
def go(d, observer="ordinary"):
    b = d if type(d) is bytes else json.dumps(d, separators=(",", ":")).encode(); name = "%s/%s" % (doc["batch"], "t"); err = tempfile.TemporaryFile()
    p = subprocess.Popen(["timeout", "240", REF, name, observer, "program-stdin", str(len(b))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=err)
    try: p.stdin.write(b); p.stdin.close()
    except BrokenPipeError: pass
    paid = pair = None; last = b""; n = 0
    for l in p.stdout:
        n += 1; last = l
        if b'"kind":"private-event"' in l[:20000]: ev = l
    code = p.wait(); err.seek(0); e = err.read(300).decode("utf-8", "replace")
    if not last: return code, "no record", e.strip()[:160]
    q = json.loads(last); pr = q.get("projection")
    if pr is None: return code, "report", json.dumps({k: v for k, v in q.items() if k not in ("start_context", "batch", "start")})[:260]
    v = json.loads(ev); r = ("return", pr["result"]) if "result" in pr else (json.dumps({k: v for k, v in pr.items() if k not in ("later_readable_state", "public_actions")})[:120], None)
    return (code,) + r + tuple(v["committed_pair"]) + (v["committed_prefix_after"],)
def same(got, want, model): return got[:3] == (0, "return", want) and got[1:] == model
def table(d, k, t, M, show=True):
    w, m, g = right(t), M.run(t), go(with_table(d, t)); ok = same(g, w, m)
    if show or not ok: print("%-5s %-60s expected %d got %s" % ("ok" if ok else "DIFF", k, w, g), flush=True)
    return ok, w, g
few = [(l.split()[1:3], tuple(tuple(map(int, r)) for r in l.split()[3].split("/"))) for l in open(FEW) if l.startswith("T ")]
if PART == "named":
    M = Model(doc); c = collections.Counter()
    for k, t in list(named().items()) + [("sums 8; blue, red fours = %s" % n, t) for n, t in few]: c[table(doc, k, t, M)[0]] += 1
    print("compared:", dict(c)); base = with_table(doc, P)
    if SEED == "short": sys.exit()
    print("-- a huge natural in a cell")
    for e in (1000, 30000, 100000, 1000000):
        n = 2 ** e; t = edit(P, [(0, 1, n)]); m = M.run(t); g = go(with_table(doc, t)) if e < 14000 else None
        if g is None:
            d = with_table(doc, edit(P, [(0, 1, 99)])); d["pool"] = {k: (["natural", e + 1, "0" * e + "1"] if v == 99 else v) for k, v in d["pool"].items()}; g = go(d)
        print("2^%d: model %s evaluator %s" % (e, m, g))
    print("-- grants"); 
    for W, C in ((667607, 44718), (667606, 44718), (667607, 44717), (0, 0), (100, 10 ** 6)):
        d = with_table(doc, P); d["grant"] = dict(W=W, C=C); print((W, C), "model", Model(d).run(P), "evaluator", go(d))
    for g in ({}, dict(W=10 ** 7), dict(C=10 ** 6)): d = with_table(doc, P); d["grant"] = g; print("grant", g, go(d))
    print("-- other entries of the same program, with the right table and with all 0")
    for f in doc["program"]["definitions"]:
        for k, t in (("right", P), ("all 0", ((0,) * 17,) * 17)):
            d = with_table(doc, t); d["program"] = {**d["program"], "entry": f}; d["selection"] = [f, "entry", 1]; print(f, k, go(d))
    print("-- documents")
    d = with_table(doc, P); d["pool"]["again"] = d["pool"][d["admissions"]["input"]]; d["admissions"] = {"input": "again"}; print("the table twice in the pool", go(d))
    for k, v in (("cell -1", b"-1"), ("cell 1.0", b"1.0"), ("cell 01", b"01"), ("cell true", b"true"), ("cell null", b"null"), ("cell text", b'"1"')):
        b = json.dumps(with_table(doc, edit(P, [(0, 1, 99)])), separators=(",", ":")).encode(); assert b.count(b":99,") == 1; print(k, go(b.replace(b":99,", b":" + v + b",")))
    r = next(k for k, v in with_table(doc, P)["pool"].items() if type(v) is list and v[0] == "tuple" and len(v[1]) == 17)
    d = with_table(doc, P); d["pool"][r] = ["tuple", d["pool"][r][1][:-1] + ["nowhere"]]; print("cell names nothing", go(d))
    d = with_table(doc, P); d["pool"][r] = ["tuple", d["pool"][r][1][:-1] + [r]]; print("row contains itself", go(d))
    d = with_table(doc, P); d["admissions"] = {}; print("no table admitted", go(d)); d = with_table(doc, P); d["offered"] = ["input", "input"]; print("two tables offered", go(d))
    d = with_table(doc, edit(P, [(0, 1, 98)])); d["pool"] = {k: (["natural", 2, "10"] if v == 98 else v) for k, v in d["pool"].items()}; print("cell written with a leading zero", go(d))
    print("linked-exact, right table", go(with_table(doc, P), "linked-exact"))
if PART == "random":
    rng = random.Random(int(SEED)); M = Model(doc); c = collections.Counter(); bad = 0; ev = 0
    for _ in range(int(COUNT)):
        k, t = mutant(rng); ok, w, g = table(doc, k, t, M, False); c[k, "right" if w else "wrong table", g[2]] += 1; bad += not ok; ev += g[-1]
    for k, v in sorted(c.items()): print(*k, v)
    print("runs", COUNT, "seed", SEED, "differences", bad, "paid events compared", ev)
if PART == "plant":                                        # the symmetry test answers yes: the comparison has to report it
    d = copy.deepcopy(doc); s = d["program"]["definitions"]["validate_row"]["sites"]; assert s["s38"][0] == "case_of"; s["s38"] = s["s48"]
    for k in ("s39", "s40", "s41", "s42", "s43", "s44", "s45", "s46", "s47", "s48", "s55"): s.pop(k)
    M = Model(doc); print("planted: validate_row without the comparison with the transposed cell; judged against the unchanged program")
    for k in ("right", "sums 8: only below the diagonal, row 16", "sums 8: rows 3 and 4 exchanged"): table(d, k, named()[k], M)
