"""Every rival against the mathematics on random inputs. usage: try12.py EVALUATOR COUNT [JOB]"""
import sys, random
from concurrent.futures import ThreadPoolExecutor
from loomkit import start, run
import rivals, jobs12
ev, N = sys.argv[1], int(sys.argv[2]); T = []
for ed, R, prof in ((3, rivals.R3, "a3b-pair"), (4, rivals.R4, "a4-pair")):
    for job, rows in R.items():
        if len(sys.argv) > 3 and job != sys.argv[3]: continue
        for name, prog, f in rows: T.append((ed, job, name, prog, f, prof))
def one(t):
    ed, job, name, prog, f, prof = t; r = random.Random(job); bad = []; seen = set()
    for _ in range(N):
        d = jobs12.rnd(job, r); g = run(ev, start(prog, jobs12.form(job, f, d), prof)); want = jobs12.show(jobs12.reader(job, name)(d)); seen.add(want)
        if str(g["answer"]) != want: bad.append((d, g["answer"], want))
    return f"E{ed} {job:9} {name:46} {N} inputs, {len(seen)} different answers, wrong {len(bad)} {bad[:1] if bad else ''}"[:400]
with ThreadPoolExecutor(3) as ex:
    for l in ex.map(one, T): print(l, flush=True)
