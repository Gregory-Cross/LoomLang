"""usage: nets_cost.py EVALUATOR MEASUREMENT_FOLDER ARM SECONDS N... ; one run after another. 'full' and with the first comparator missing, as 0600"""
import sys, json; sys.set_int_max_str_digits(0); sys.path.insert(1, sys.argv[2])
from loomkit import start, run
import networks; sys.argv, a = [sys.argv[0], sys.argv[1], "0", sys.argv[2]], sys.argv
from nets_try import ARMS, value, judge
for n in map(int, a[5:]):
    for drop in (0, 1):
        net = [tuple(c) for c in networks.network(n)][drop:]; g = run(a[1], start(ARMS[a[3]][0], value(n, net), ARMS[a[3]][1]), int(a[4]))
        g["ok"] = judge(n, net, str(g["answer"]))[0]; g["answer"] = str(g["answer"])[:40]
        print(json.dumps({"arm": a[3], "n": n, "net": "one missing" if drop else "full", "s": len(net), **g}, ensure_ascii=False), flush=True)
