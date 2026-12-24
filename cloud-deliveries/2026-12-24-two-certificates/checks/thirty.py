import sys
from progs import *; import sat, questionsA, questionsB, author
which = sys.argv[1]
if which == "A":
    data = [(n, f, sat.refute(f)) for n, f in questionsA.A]
    jobs = [(refute, refutation(f, s)) for _, f, s in data] + [(author.refA, author.inA(f, s)) for _, f, s in data]
else:
    data = questionsB.table(); assert all(questionsB.check(p, W) for _, p, W in data)
    jobs = [(sos, squares(p, W)) for _, p, W in data] + [(author.sosB, author.inB(p, W, max([len(e) for _, e in p] or [0]))) for _, p, W in data]
r = runs(jobs); n = len(data)
print(f"{'':58} | here: end, work, constr., lines, MB | author's: the same")
for (name, *_), a, b in zip(data, r[:n], r[n:]):
    f = lambda r: f"{str(r['end'])[:16]:>16} {r.get('paid',['',''])[0]:>9} {r.get('paid',['',''])[1]:>8} {r.get('lines',0):>7} {r['bytes']/1e6:7.1f}"
    print(f"{name[:58]:58} | {f(a)} | {f(b)}")
print("yes here", sum(x["end"] == 1 for x in r[:n]), "yes author", sum(x["end"] in (1, "truth.1(⟨⟩)") for x in r[n:]), "of", n)
