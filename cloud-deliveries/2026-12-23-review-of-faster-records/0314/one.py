"""python3 -B one.py S REF FAULT FILE : one document, healthy and planted, against the evaluator."""
from banks import *
def edit(i):
    if i in OWN: return planted(OWN[i][0], None, *OWN[i][1:3])
    f = author()[1][i]; u = f["file"].split("/")[-1]  # K034 and K070 stand in one line, each key once with its colon
    return planted(u, None, f["source"], f["source"].replace('\\"' + f["old"] + '\\":', '\\"' + f["new"] + '\\":', 1))
i, t = sys.argv[3], Path(sys.argv[4]).read_bytes().strip(); bench = Bench("one-" + i)
for o in OBS:
    c, r, e = ref.run(REF, t, o); a = run(bench.program(t), t, o); z = run(bench.program(t, edit(i), tag="p"), t, o)
    at = [n for n, (x, y) in enumerate(zip(r.splitlines(), z[1].splitlines()), 1) if x != y]
    print(o, "evaluator exit", c, "| healthy", "same" if (a[0], a[1]) == (c, r) else "DIFFERENT", build.ending(a[1]) if a[1] else a, "|", i, "same" if z[1] == r else "different in lines %s" % at)
