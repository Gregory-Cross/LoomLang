"""Planted faults: each rival's test must notice one. usage: plant.py EVALUATOR MEASUREMENT_0600"""
import sys, json, copy, random; sys.set_int_max_str_digits(0); sys.path.insert(1, sys.argv[2]); ev = sys.argv[1]
from loomkit import start, run
import rivals, jobs12, mont, networks, nets
sys.argv.append(sys.argv[2]); from nets_try import value, judge
def variants(doc):      # one site changed: and<->or, add<->sub, one case number, first branch of a choice
    for d, x in doc["program"]["definitions"].items():
        for s, r in x["sites"].items():
            q = copy.deepcopy(doc); t = q["program"]["definitions"][d]["sites"][s]
            if r[0] == "prim" and r[1] in ("add", "sub", "and", "or", "xor", "shl", "shr", "mul"): t[1] = {"add": "sub", "sub": "add", "and": "or", "or": "and", "xor": "or", "shl": "shr", "shr": "shl", "mul": "add"}[r[1]]
            elif r[0] == "case" and dict(doc["declarations"]).get(r[1], 2) > 1: t[2] = (r[2] + 1) % (dict(doc["declarations"]).get(r[1]) or {"truth": 2, "option": 2, "order": 3}[r[1]])
            else: continue
            yield d, s, r[:2], q
def few(doc, k, seed):
    v = list(variants(doc)); random.Random(seed).shuffle(v); return v[:k]
tot = hit = 0
def tell(name, res):
    global tot, hit; tot += len(res); hit += sum(r[1] for r in res); print(f"{name:60} planted {len(res)}, noticed {sum(r[1] for r in res)}", "silent: " + str([r[0] for r in res if not r[1]]) if not all(r[1] for r in res) else "", flush=True)
for ed, R, prof in ((3, rivals.R3, "a3b-pair"), (4, rivals.R4, "a4-pair")):
    for job, rows in R.items():
        for name, doc, f in rows:
            if ed == 4 and any(doc is r[1] for r in rivals.R3[job]): continue
            r = random.Random(job); ds = [jobs12.rnd(job, r) for _ in range(12)]; res = []
            for d, s, what, q in few(doc, 2, name):
                res.append(((d, s, what), any(str(run(ev, start(q, jobs12.form(job, f, x), prof, W=10**6, C=10**6), 5)["answer"]) != jobs12.show(jobs12.reader(job, name)(x)) for x in ds)))
            tell(f"E{ed} {job}: {name}", res)
r = random.Random(3); I = [(n, [tuple(c) for c in networks.network(n)][drop:]) for n in (2, 3, 4, 5, 6) for drop in (0, 1)] + [(3, [(1, 0)]), (3, [(0, 3)])]
for name, D, prof in (("cases", nets.CASES, "a3b-pair"), ("long", nets.LONG, "a4-pair"), ("masks", nets.MASKS, "a4-pair")):
    tell("networks: " + name, [((d, s, w), any(not judge(n, net, str(run(ev, start(q, value(n, net), prof, W=10**6, C=10**6), 5)["answer"]))[0] for n, net in I)) for d, s, w, q in few(nets.doc(D), 8, name)])
r = random.Random(5); T = [(r.randrange(1, m), r.randrange(1, 200), m) for m in (3, 5, 7, 13, 21, 55)]
tell("powers on chains, base 2", [((d, s, w), any(str(run(ev, start(q, t, "a3b-pair", W=10**6, C=10**6), 5)["answer"]) != str(pow(*t)) for t in T)) for d, s, w, q in few(mont.P2, 8, "m")])
print("planted", tot, "noticed", hit)
