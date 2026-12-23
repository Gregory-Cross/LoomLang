"""The stated price ceiling, and the same with the width of mode added to B (PRICE-PROOF.patch), on inputs with one wide field."""
from common import *
from price import bound
def patched(v, m):
    """Same formula; a wide mode enters B exactly as a wide x does."""
    return bound((v[0], max(v[1], v[3]), *v[2:]), m)
def main():
    m = Machine(load()); broken = {"stated": 0, "patched": 0}; worst = dict(broken); c = 0
    for d in (2, 3, 13):
        for v in certs(d):
            for i in range(5):
                for e in (10, 100, 1000, 240000):
                    if i == 4 and e > 1000: continue        # a0 is multiplied: too much memory here
                    w = v[:i] + (1 << e,) + v[i + 1:]; m.run(w); c += 1
                    for k, f in (("stated", bound), ("patched", patched)):
                        W, C, E = f(w, m); broken[k] += m.W > W or m.C > C or m.E > E; worst[k] = max(worst[k], m.W / W)
    print(c, "inputs, one field widened to 10, 100, 1000 or 240000 bits (a0 to 1000). Ceiling broken:", broken, "; largest work / ceiling:", {k: round(x, 4) for k, x in worst.items()})
if __name__ == "__main__": big(main)
