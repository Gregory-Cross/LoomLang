"""The four number jobs on random numbers of k digits (sum over 5 inputs each, the same for all). usage: wide.py EVALUATOR 8,16,32,64"""
import sys, random
from concurrent.futures import ThreadPoolExecutor
from loomkit import start, run
import rivals, jobs12
ev = sys.argv[1]; T = []
def rn(r, k): return r.getrandbits(k-1) | 1 << k-1
for k in map(int, sys.argv[2].split(",")):
    for job in ("gcd", "powmod", "isqrt", "digits10"):
        r = random.Random(f"{job}{k}"); ds = []
        for _ in range(5):
            m = rn(r, k); ds.append({"gcd": (rn(r, k), rn(r, k)), "powmod": (r.randrange(m), rn(r, k), m), "isqrt": m, "digits10": m}[job])
        for ed, R in ((3, rivals.R3), (4, rivals.R4)):
            for row in R[job]:
                if row[0] in ("e times b", "take away 1, 3, 5") and k > 8: continue
                T.append((k, job, ed, row, ds))
def one(t):
    k, job, ed, (name, prog, f), ds = t; prof = "a3b-pair" if ed == 3 else "a4-pair"; s = [0]*3; form = 0; bad = 0; big = 0
    for d in ds:
        g = run(ev, start(prog, jobs12.form(job, f, d), prof), 50)
        if "work" not in g: return f"{job:9} k={k:3} E{ed} {f:9}{name[:44]:45} {g['answer']}"
        bad += str(g["answer"]) != jobs12.show(jobs12.answer(job, d)); s = [a+b for a, b in zip(s, (g["work"], g["lines"], g["bytes"]))]
        if "chain" in f: form += sum(run(ev, start(rivals.CONVERTERS["number to chain"], x, prof))["work"] for x in (d if type(d) is tuple else (d,)))
    return f"{job:9} k={k:3} E{ed} {f:9}{name[:44]:45} work {s[0]//5:>9} lines {s[1]//5:>7} MB {s[2]/5e6:8.2f}  form {form//5:>7}  wrong {bad}"
with ThreadPoolExecutor(3) as ex:
    for l in ex.map(one, T): print(l, flush=True)
