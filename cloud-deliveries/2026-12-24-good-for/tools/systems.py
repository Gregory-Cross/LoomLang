"""B's question at several sizes: its three programs, and mine. usage: systems.py EVALUATOR FOLDER_OF_B/measurement ARM SIZES...
ARM: tuple-e3, tuple-e4, packed-e4 (all three B's), chain-e3, packed2-e4 (mine)"""
import json, random, sys
from loomkit import start, run
import bits, packed2
def case(n, mode, seed=126):
    r = random.Random(seed * 1000 + n); x = r.getrandbits(n) | 1; rs = [c | ((c & x).bit_count() & 1) << n for c in (r.getrandbits(n) for _ in range(n))]
    if mode == 0: return rs, x
    y = r.getrandbits(n - 1) | 1 << (n - 1); a = 0
    for i in range(n - 1):
        if y >> i & 1: a ^= rs[i]
    return rs[:-1] + [a ^ 1 << n], y
def make(folder, arm, n, mode, rs, w):
    bl = lambda x, k: tuple(x >> i & 1 for i in range(k))
    if arm == "chain-e3": return start(bits.CHAIN, bits.chain_input(n, rs, mode, w), "a3b-pair")
    if arm == "packed2-e4": return start(packed2.PACKED2, packed2.packed2_input(n, rs, w), "a4-pair")
    v = (n, tuple(rs), mode, w) if arm == "packed-e4" else (n, tuple(bl(r, n + 1) for r in rs), mode, bl(w, len(rs) if mode else n))
    return start(json.load(open(f"{folder}/{arm}.json")), v, "a3b-pair" if arm == "tuple-e3" else "a4-pair")
if __name__ == "__main__":
    ev, folder, arm = sys.argv[1:4]
    for n in map(int, sys.argv[4:]):
        for mode in ((1,) if arm == "packed2-e4" else (0, 1)):
            print(json.dumps({"arm": arm, "n": n, "mode": ["solution", "none"][mode], **run(ev, make(folder, arm, n, mode, *case(n, mode)), 60)}, ensure_ascii=False), flush=True)
