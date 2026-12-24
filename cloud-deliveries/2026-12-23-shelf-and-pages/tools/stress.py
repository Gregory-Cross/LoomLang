"""stress.py TREE RUST REF: program 14 of the tree against a plain Python table; ways of a wrong length; planted faults"""
import copy, importlib.util as u, json, pathlib, random, sys, concurrent.futures as cf, collections
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import table
ex = pathlib.Path(sys.argv[1])/"examples"; s = u.spec_from_file_location("r", ex/"run.py"); run = u.module_from_spec(s); s.loader.exec_module(run)
prog = json.loads((ex/"14-changing-table/program.json").read_text()); G = {"W": 10**7, "C": 10**7}
def case(seed):
    r = random.Random(seed); n = r.choice([1, 2, 3, 4, 5, 15, 16, 17, 63, 64, 65, 200]); return [n, [[r.randrange(n), r.choice([0, 1, r.randrange(10**6), 2**70])] for _ in range(r.randrange(12))], [r.randrange(n) for _ in range(r.randrange(12))]]
def want(x):
    t = [0] * x[0]
    for p, v in x[1]: t[p] = v
    return sum(t[q] for q in x[2])
def right(p, seed, ref=False):
    x = case(seed); d, _, _ = run.make_start(p, "table", {"data": x, "grant": G}); a = table.rust(sys.argv[2], d); ok = a.get("result") == want(x)
    if ref:
        d["batch"], d["start"] = "shelf", "t"; q = table.reference(sys.argv[3], d); ok = ok and q[0] == a["result"] and q[1] == [a["paid"]["work"], a["paid"]["construction"]]
    return ok
with cf.ThreadPoolExecutor(4) as pool:
    print("2000 tables on the Rust evaluator:", collections.Counter(pool.map(lambda k: right(prog, k), range(2000))), "; 200 of them on the reference too:", collections.Counter(pool.map(lambda k: right(prog, k, True), range(200))))
    ends = collections.Counter()
    for lev in range(4):                                  # each combination of tree height and length of the way
        for ln in range(5):
            for write in (0, 1):
                w = table.way(4, ln, 1) if ln else ("way", 0, ()); v = (lev, table.chain([(w, 7)] if write else []), table.chain([] if write else [(w,)]))
                a = table.rust(sys.argv[2], table.start(prog, v)); ends["fits" if ln == lev else "doesn't fit", a["end"]] += 1
    print("ways of each length in trees of each height:", dict(ends))
    def fault(f): p = copy.deepcopy(prog); f(p["program"]["definitions"]); return p
    F = {"a kept branch is another": lambda D: D["change"]["sites"].update(keep2_1_at=["literal", "zero"]), "read takes a neighbour": lambda D: D["read"]["sites"].update(branch3_at=["literal", "two"]),
         "old number kept": lambda D: D["change"]["rules"][0].update(patterns=[["con", "leaf", 0, [["var", "number"]]], ["con", "way", 0, []], ["var", "new"]]), "one level too few": lambda D: D["zeros"]["sites"].update(none_left=["literal", "one"])}
    for n, f in F.items(): p = fault(f); print("planted:", n, collections.Counter(pool.map(lambda k: right(p, k), range(300))))
for bad in ([4, [[4, 1]], []], [4, [], [4]], [0, [], []], [4, [[1]], []]):
    try: run.make_start(prog, "table", {"data": bad, "grant": G}); print("NOT REFUSED", bad)
    except ValueError as e: print("refused", bad, "-", e)
