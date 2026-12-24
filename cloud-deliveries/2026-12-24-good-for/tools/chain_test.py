"""The chain program against the mathematics: small systems, right and wrong certificates. usage: chain_test.py EVALUATOR [plant]"""
import random, sys, collections, copy
from loomkit import start, run; import bits
doc = copy.deepcopy(bits.CHAIN)
if len(sys.argv) > 2:   # the planted fault: 1 + 1 = 1 when two rows are added
    r = doc["program"]["definitions"]["sum"]; s = r["rules"][1]["body"]; r["sites"][s][2] = 2
R = random.Random(1); seen = collections.Counter(); bad = 0
for k in range(240):
    n, m = R.randrange(0, 4), R.randrange(0, 4); rs = [R.getrandbits(n + 1) for _ in range(m)]; mode = k % 2; w = R.getrandbits(m if mode else n)
    if mode:
        a = 0
        for i in range(m):
            if w >> i & 1: a ^= rs[i]
        right = m > 0 and a == 1 << n
        if right: assert not any(all(((r & x).bit_count() & 1) == r >> n for r in rs) for x in range(1 << n))
    else: right = all(((r & w).bit_count() & 1) == r >> n for r in rs)
    got = run(sys.argv[1], start(doc, bits.chain_input(n, rs, mode, w), "a3b-pair"))["answer"]
    want = f"linear.{mode}(⟨⟩)" if right else "truth.0(⟨⟩)"; seen[want] += 1; bad += got != want
print("cases", dict(seen), "wrong", bad)
