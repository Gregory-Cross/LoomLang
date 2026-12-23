"""Compares the seven frozen hand prices of HAND-7.md with the evaluator and the meter; one planted wrong number must be reported.
Run from this folder: python3 -B hand7.py PROGRAM.json REF"""
import sys, json, re, hashlib
from e3model import *
from calls10 import CTX, P, N, fr, cmd
ARGS = [("neg", cmd(2, (N(4), 3))), ("inv", cmd(7, (N(2), 5))), ("read", cmd(1, (P(0), 2))), ("read d=0", cmd(1, (N(3), 0))),
        ("cmp", cmd(6, (fr(3, 1), (P(1),)))), ("mul", cmd(5, (fr(3, 1), fr(0, 1)))), ("checkmul", cmd(13, ((P(2), 2), fr(1, 3), fr(1, 3), P(0), P(0))))]
raw = open("HAND-7.md", "rb").read(); frozen = open("HAND-7.sha256").read().split()[0]
print("HAND-7.md unchanged since the freeze:", hashlib.sha256(raw).hexdigest() == frozen)
hand = [(int(w), int(c), int(e), v) for w, c, e, v in re.findall(r"\*\*W (\d+), C (\d+), events (\d+), value (.+?)\*\*", raw.decode())]
assert len(hand) == 7
t = json.load(open(sys.argv[1])); t["context"] = CTX; got = []
for i, ((name, v), hd) in enumerate(zip(ARGS, hand)):
    rc, res, pair, n, e = run_ref(sys.argv[2], doc(t, v, "h%d" % i)); ref = (pair[0], pair[1], n, str(res)); got.append(ref)
    m = Meter(t["program"]); r = show(m.run("main", v, literal_pool(t)))
    print("H%d %-9s hand %s | evaluator %s %s | meter %s" % (i + 1, name, hd, ref, "AGREE" if hd == ref else "DIFFER", "AGREE" if (m.W, m.C, m.E, r) == ref else "DIFFER"))
bad = [hand[0][:0] + (hand[0][0] + 1,) + hand[0][1:]] + hand[1:]
print("agree %d of 7; with a planted wrong number (H1 W+1): agree %d of 7" % (sum(a == b for a, b in zip(hand, got)), sum(a == b for a, b in zip(bad, got))))
