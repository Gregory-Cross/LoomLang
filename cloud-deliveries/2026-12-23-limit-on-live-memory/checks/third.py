"""The third evaluator (examples/definitions.py), without grants, against the patched evaluator: V at every formation of drawn programs.
third.py EVALUATOR N. Also: under last-read the largest V is never larger than under scope, and V never exceeds what was formed."""
import sys
from multiprocessing import Pool
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "examples"))
import evaluator, definitions
from draw import draw


def one(seed):
    d = draw(seed)
    d["grant"] = {"W": 1500, "C": 3000, "L": 3000}
    a = evaluator.cut(*evaluator.run(sys.argv[1], d))
    if "end" not in a or a["end"]["kind"] not in ("return", "failure"): return None
    mine = []
    top = definitions.heights(d, False, mine)
    v = [e[5][0] for e in a["events"] if e[5] and e[3][1]]
    return seed, v == mine, top["last-read"] <= top["scope"] <= top["ever"], len(v)


if __name__ == "__main__":
    with Pool(4) as p: r = [x for x in p.imap_unordered(one, range(int(sys.argv[2])), 20) if x]
    bad = [x for x in r if not (x[1] and x[2])]
    print(len(r), "finished runs,", sum(x[3] for x in r), "formations,", len(bad), "with a difference", bad[:5])
    sys.exit(bool(bad))
