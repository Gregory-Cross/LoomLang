"""usage: nets_try.py EVALUATOR COUNT MEASUREMENT_FOLDER_OF_0600. Random networks, sorters and nearly sorters, against all 2^n inputs run in Python."""
import sys, json, random, collections; sys.path.insert(1, sys.argv[3])
from concurrent.futures import ThreadPoolExecutor
from loomkit import start, run
import nets, networks
ev = sys.argv[1]; OLD = json.load(open(sys.argv[3] + "/program.json"))
ARMS = {"cases E3": (nets.doc(nets.CASES), "a3b-pair"), "masks E4": (nets.doc(nets.MASKS), "a4-pair"), "long E4": (nets.doc(nets.LONG), "a4-pair"), "0600": (OLD, "a4-pair")}
def value(n, net): return (n, tuple(tuple(c) for c in net))
def judge(n, net, a):
    ok = all(len(c) == 2 and c[0] < c[1] < n for c in net)
    if not ok: return a == "truth.0(⟨⟩)", "refused"
    good = not any(networks.fails(n, net, x) for x in range(1 << n))
    if good: return a == "sorting.0(⟨⟩)", "yes"
    try: x = int(a.removeprefix("sorting.1(").removesuffix(")"))
    except ValueError: return False, "no"
    return a.startswith("sorting.1(") and x < 1 << n and networks.fails(n, net, x), "no"
if __name__ == "__main__":
    r = random.Random(7); I = [(n, []) for n in range(4)]
    for _ in range(int(sys.argv[2])):
        n = r.randrange(2, 8); k = r.randrange(4); net = [tuple(c) for c in networks.network(n)]
        if k == 1: del net[r.randrange(len(net))]
        if k == 2: net = [tuple(sorted(r.sample(range(n), 2))) for _ in range(r.randrange(1, 25))]
        if k == 3 and r.random() < .5: net.insert(r.randrange(len(net)+1), r.choice([(1, 0), (0, 0), (0, n), (0, 1, 1), (n, n+20)]))
        I.append((n, net))
    def one(t): a, (n, net) = t; g = run(ev, start(ARMS[a][0], value(n, net), ARMS[a][1])); return a, judge(n, net, str(g["answer"])), g["answer"], n, net
    seen = collections.Counter(); bad = 0
    with ThreadPoolExecutor(3) as ex:
        for a, (ok, kind), ans, n, net in ex.map(one, [(a, i) for a in ARMS for i in I]):
            seen[a, kind, ok] += 1
            if not ok and bad < 6: bad += 1; print("WRONG", a, ans, n, net)
    for k, v in sorted(seen.items()): print(*k, v)
