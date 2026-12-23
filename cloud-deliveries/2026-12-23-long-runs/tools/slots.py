"""slots.py EVALUATOR... : the time of one `get` near the end of a list of n numbers. The loop of rule 4 goes down from the last entry; the grant ends it after some 1,500 to 1,800 turns."""
import sys
import long_programs as Q, rig, rules
for n in (1000 * 2, 10000, 90000):
    t = tuple(Q.random.Random(n).randrange(1, 1024) for _ in range(n))
    d, still = (Q.raw(Q.start("slots", rules.DOWN, (t, 1), grant=g)) for g in (420000, 1))
    for exe in sys.argv[1:]:
        a, b = min((rig.evaluator(d, exe=exe) for _ in range(2)), key=lambda r: r["cpu"]), min((rig.evaluator(still, exe=exe) for _ in range(2)), key=lambda r: r["cpu"])
        print("n=%6d  %-6s  %6d lines  %.2f s, of these %.2f before the first event" % (n, exe.split("/")[-2], a["lines"], a["cpu"], b["cpu"]), flush=True)
