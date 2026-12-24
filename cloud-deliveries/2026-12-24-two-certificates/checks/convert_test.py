"""The converter against an independent judge: random formulas, proofs with gaps in the numbers, deletions, extra steps, and damaged ones. Some go to the program."""
import random, subprocess, sys, json, itertools, importlib.util, tempfile, os
from concurrent.futures import ThreadPoolExecutor
import sat; from progs import *
import loom
tool = sys.argv[1]; R = random.Random(int(sys.argv[2])); N = int(sys.argv[3]); tmp = tempfile.mkdtemp()
def model(F, n): return any(all(any((l > 0) == bool(m >> abs(l) - 1 & 1) for l in c) for c in F) for m in range(1 << n))
jobs = []
for k in range(N):
    n = R.randint(2, 6); F = [[R.choice((1, -1)) * v for v in R.sample(range(1, n + 1), min(n, R.randint(1, 3)))] for _ in range(R.randint(4, 30))]
    unsat = not model(F, n)
    if unsat: S = sat.refute(F)
    else: S = [([R.choice((1, -1)) * R.randint(1, n)], [R.randrange(len(F)) for _ in range(2)]), ([], [len(F), 0])]
    kind = R.choice(("lrat", "drup")); damage = unsat and R.random() < .4; steps = [(list(c), list(h)) for c, h in S]
    if damage:
        i = R.randrange(len(steps)); c, h = steps[i]
        if c and R.random() < .5: j = R.randrange(len(c)); c[j] = -c[j]
        elif h: h.pop(R.randrange(len(h)))
    cnf = f"c random\np cnf {n} {len(F)}\n" + "".join(" ".join(map(str, c + [0])) + ("\n" if R.random() < .9 else " ") for c in F) + "\n"
    if kind == "drup": text = "".join(" ".join(map(str, c + [0])) + "\n" + ("d " + " ".join(map(str, R.choice(F) + [0])) + "\n" if R.random() < .2 else "") for c, _ in steps)
    else:
        num, t, out = {i: i + 1 for i in range(len(F))}, len(F), []
        for i, (c, h) in enumerate(steps):
            t += R.randint(1, 4); num[len(F) + i] = t; out.append(" ".join(map(str, [t, *c, 0, *(num.get(x, t) for x in h), 0])))
            if R.random() < .2: out.append(f"{t} d {R.randint(1, len(F))} 0")
        text = "\n".join(out) + "\n"
    jobs.append((k, F, unsat, damage, kind, cnf, text))
def go(j):
    k, F, unsat, damage, kind, cnf, text = j; a, b = f"{tmp}/{k}.cnf", f"{tmp}/{k}.p"; open(a, "w").write(cnf); open(b, "w").write(text)
    p = subprocess.run([sys.executable, "-B", tool, a, b], capture_output=True, text=True)
    if p.returncode: assert p.stderr.startswith("Nothing written"), p.stderr; return ("refused", unsat, damage, None)
    d = json.loads(p.stdout)["data"]; G, S = d["question"]["clauses"], d["evidence"]["steps"]; assert G == F, k
    right = sat.check(G, S) is None; assert not right or unsat, k
    r = loom.run(refute, refutation(G, S))["end"] == 1; assert r == right, (k, r, right)
    return ("right" if right else "wrong", unsat, damage, r)
c = {}
with ThreadPoolExecutor(4) as ex:
    for x in ex.map(go, jobs): c[x] = c.get(x, 0) + 1
for x, n in sorted(c.items(), key=str): print(n, dict(zip(("converted", "no solution", "damaged", "program says yes"), x)))
