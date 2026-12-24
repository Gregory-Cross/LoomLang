"""Networks with 8 to 16 wires that fail, each checked by running the returned input in Python; then the three faults that small networks didn't show.
usage: nets_wide.py EVALUATOR MEASUREMENT_0600"""
import sys, random, collections; sys.set_int_max_str_digits(0); sys.path.insert(1, sys.argv[2]); sys.argv.append(sys.argv[2])
from concurrent.futures import ThreadPoolExecutor
from loomkit import start, run
import nets, networks
from nets_try import ARMS, value
from plant_sites import variants
r = random.Random(11); I = []
for _ in range(24):
    n = r.randrange(8, 17); net = [tuple(c) for c in networks.network(n)]; del net[r.randrange(len(net)//2)]; I.append((n, net))
def right(n, net, a): return a.startswith("sorting.1(") and int(a[10:-1]) < 1 << n and networks.fails(n, net, int(a[10:-1]))
bad = [(n, net) for n, net in I if any(networks.fails(n, net, x) for x in [2**k - 1 << j for k in range(n) for j in range(n)] + [r.getrandbits(n) for _ in range(3000)])]
print("networks that fail", len(bad), "of", len(I))
def one(t): a, (n, net) = t; g = run(sys.argv[1], start(ARMS[a][0], value(n, net), ARMS[a][1]), 40); return a, right(n, net, str(g["answer"])) if g["answer"] != "no answer in 40 s" else "no answer in 40 s"
with ThreadPoolExecutor(4) as ex: print(sorted(collections.Counter(ex.map(one, [(a, i) for a in ("cases E3", "masks E4") for i in bad])).items(), key=str))
for d, s, w, q in variants(ARMS["cases E3"][0]):
    if (d, s) in (("d", "s37"), ("d", "s35"), ("d", "s31")): print(d, s, w, "noticed" if any(not right(n, net, str(run(sys.argv[1], start(q, value(n, net), "a3b-pair", W=10**6, C=10**6), 5)["answer"])) for n, net in bad[:12]) else "silent")
