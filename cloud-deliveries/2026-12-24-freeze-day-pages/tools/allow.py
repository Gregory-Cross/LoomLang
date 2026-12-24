"""Does an input that bring.py takes ever need more than bring.py grants? The evaluator's record is streamed, never kept. usage: allow.py CLONE EVALUATOR"""
import json, random, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
R, EV = Path(sys.argv[1]), sys.argv[2]; sys.path.insert(0, str(R/"examples")); sys.dont_write_bytecode = True
import bring, run
row = [r for r in json.loads((R/"examples/catalogue.json").read_text()) if r["name"] == "09-shortest-walk"][0]; T = json.loads((R/"examples/09-shortest-walk/program.json").read_text())
def txt(n, s, t, E): return f"p sp {n} {len(E)}\nn {s} s\nn {t} t\n" + "".join("a %d %d %d\n" % e for e in E)
def chain(n, c, neg=False, extra=()):
    E = [(i, i+1, -c if neg else c) for i in range(1, n)] + list(extra); d = [(-c if neg else c)*i for i in range(n)]
    return txt(n, 1, n, E), dict(distance=d[-1], from_start=d, path=list(range(1, n+1)))
B = 10**299; rnd = random.Random(1); J = {}
J["one point, no edge"] = (txt(1,1,1,[]), dict(distance=0, from_start=[0], path=[1]))
J["one point, 5 loops"] = (txt(1,1,1,[(1,1,1)]*5), dict(distance=0, from_start=[0], path=[1]))
J["two points, one edge"] = chain(2, 1)
for n in (10, 100, 400): J[f"chain {n}"] = chain(n, 1); J[f"chain {n}, big costs"] = chain(n, 2**20-1)
J["chain 30, 297 digits"] = chain(30, 10**297); J["chain 30, 297 digits, negative"] = chain(30, 10**297, True); J["chain 3, 299 digits"] = chain(3, B)
J["mixed signs, 299 digits"] = (txt(4,1,4,[(1,2,B),(2,3,-B),(3,4,B),(1,4,B),(4,1,-B+1)]), dict(distance=B, from_start=[0,B,0,B], path=[1,2,3,4]))
J["300 points, none reached"] = (txt(300,1,1,[]), dict(distance=0, from_start=[0]+[None]*299, path=[1]))
J["3000 points, none reached"] = (txt(3000,1,1,[]), dict(distance=0, from_start=[0]+[None]*2999, path=[1]))
J["2 points, 1000 loops"] = (txt(2,1,2,[(1,2,1)]+[(1,1,0)]*1000), dict(distance=1, from_start=[0,1], path=[1,2]))
J["2 points, 2000 back"] = (txt(2,1,2,[(1,2,1)]+[(2,1,-1+i%3) for i in range(2000)]), dict(distance=1, from_start=[0,1], path=[1,2]))
J["path round and round, 400"] = (txt(2,1,1,[(1,2,1),(2,1,-1)]), dict(distance=0, from_start=[0,1], path=[1,2]*200+[1]))
J["path round, 3000 steps"] = (txt(2,1,1,[(1,2,1),(2,1,-1)]), dict(distance=0, from_start=[0,1], path=[1,2]*1500+[1]))
J["path round, 300 digits"] = (txt(2,1,1,[(1,2,B),(2,1,B)]), dict(distance=0, from_start=[0,B], path=[1,2]*40+[1]))
J["wrong at the last edge"] = (txt(200,1,200,[(i,i+1,1) for i in range(1,200)]+[(1,200,1)]), dict(distance=199, from_start=list(range(200)), path=list(range(1,201))))
for k in range(12):
    n = rnd.choice((2,5,30,60)); m = rnd.choice((n,3*n,8*n)); c = 10**rnd.choice((0,3,30,200)); d = [0]+[rnd.randint(-c,c) for _ in range(n-1)]
    E = [(i,i+1,d[i]-d[i-1]) for i in range(1,n)] + [(u,v,d[v-1]-d[u-1]+rnd.randint(0,c)) for u,v in ((lambda u: (u, rnd.choice([x for x in range(1,n+1) if x != u+1])))(rnd.randint(1,n)) for _ in range(m))]
    J[f"drawn {k}: {n} points, {len(E)} edges, costs to {len(str(c))} digits"] = (txt(n,1,n,E), dict(distance=d[-1], from_start=d, path=list(range(1,n+1))))
def one(j):
    name, (p, s) = j
    with tempfile.TemporaryDirectory() as t:
        a, b = Path(t, "p"), Path(t, "s"); a.write_text(p); b.write_text(json.dumps(s))
        try: _, x, _ = bring.convert("walk", a, b)
        except ValueError as e: return name, "refused: %s" % e, 0
    try: doc, raw, _ = run.make_start(T, row["kind"], x, row.get("profile", "a3b-pair"))
    except ValueError as e: return name, "bring.py took it, run.py refuses: %s" % e, 0
    t0 = time.time(); q = subprocess.Popen(["timeout", "90", EV, doc["batch"]+"/"+doc["start"], "ordinary", "program-stdin", str(len(raw))], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE); q.stdin.write(raw); q.stdin.close()
    n = 0; paid = None; end = None
    for line in q.stdout:
        n += len(line)
        if b'"committed_pair"' in line: paid = line[line.rfind(b'"committed_pair":'):][17:60].split(b"]")[0]
        end = line
    q.wait()
    if q.returncode: return name, f"no whole run in 90 s or refused, exit {q.returncode} {q.stderr.read()[:100]} {n>>20} MB", 0
    paid = json.loads(paid + b"]"); g = x["grant"]; pr = json.loads(end)["projection"]
    return name, f"{pr.get('result') or pr.get('stop',{}).get('axis') or pr}".__str__()[:40] + f" | paid {paid} of {[g['W'],g['C']]} | {n/1e6:.0f} MB, {time.time()-t0:.0f} s{' | above the 64 MB of run.py' if n > 2**26 else ''}", max(paid[0]/g["W"], paid[1]/g["C"])
with ThreadPoolExecutor(4) as p: r = list(p.map(one, J.items()))
for n, s, q in sorted(r, key=lambda x: -x[2]): print(f"{q:5.2f}  {n}: {s}")
