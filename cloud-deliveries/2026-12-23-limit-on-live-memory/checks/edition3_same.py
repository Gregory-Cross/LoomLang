"""Edition 3 stays: the evaluators before and after the patch give the same exit, record and message.
edition3_same.py BEFORE AFTER N: N drawn programs as a3b-pair (and every tenth as a3a-pair), three grants, one observer each in turn;
one start in fifty has a grant L, which both must refuse in the same words."""
import random, sys
from collections import Counter
from multiprocessing import Pool
sys.dont_write_bytecode = True
import evaluator
from draw import draw


def one(seed):
    r, seen = random.Random(seed), []
    d = draw(seed)
    d["context"]["descriptors"]["profile"] = "a3a-pair" if seed % 10 == 9 else "a3b-pair"
    for n, g in enumerate(({"W": 1500, "C": 3000}, {"W": r.randrange(1500), "C": r.randrange(60)}, {"W": r.randrange(300), "C": 3000})):
        d["grant"] = dict(g, L=5) if r.random() < .02 else g
        a, b = (evaluator.run(e, d, ("ordinary", "linked-exact")[(seed + n) % 2]) for e in sys.argv[1:3])
        seen.append((a == b, a[0], len(a[1].splitlines()) > 1))
    return seen


if __name__ == "__main__":
    with Pool(4) as p: c = Counter(x for r in p.imap_unordered(one, range(int(sys.argv[3])), 20) for x in r)
    for (same, code, ran), n in sorted(c.items()): print(n, "runs", "equal" if same else "DIFFERENT", "exit", code, "with events" if ran else "without events")
    sys.exit(any(not k[0] for k in c))
