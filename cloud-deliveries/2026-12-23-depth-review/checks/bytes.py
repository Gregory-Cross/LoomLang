"""How many calls can be open before a stream has 8,000,000 bytes, where the launcher cuts it?    python3 bytes.py
The evaluator's record of a run that goes down; the greatest level reached when the 8,000,000th byte is written."""
import json
from concurrent.futures import ThreadPoolExecutor
import limit, made, rig

EXTRA = {"nothing": dict(main=(["x"], ("go", "x")), go=(["x"], ("let", "r", ("go", "x"), "r"))),  # the least that a call can print
         "chain": dict(main=(["x"], ("go", "x")), go=(["x"], ("if0", "x", 0, ("add", ("go", ("sub", "x", 1)), 1)))),
         "pairs": dict(main=(["x"], ("go", "x")), go=(["x"], ("if0", "x", 0, ("tuple", "x", ("go", ("sub", "x", 1)))))),
         "two arguments": dict(main=(["x"], ("go", "x", 0)), go=(["x", "a"], ("if0", "x", 0, ("let", "r", ("go", ("sub", "x", 1), ("add", "a", "x")), "r"))))}


def one(name):
    defs = EXTRA.get(name) or made.FAMILIES[name]
    d, tails = made.start(defs, 700, work=10**12 if name != "nothing" else 6000)
    for observer in rig.OBSERVERS[:1]:
        out = rig.reference(rig.raw(d), observer, timeout=100)[1]
        cut = out[:8_000_000]; cut = cut[:cut.rfind(b"\n") + 1]
        whole = out[:out.rfind(b"\n")]
        return "%-14s %6d lines and %4d open calls within 8,000,000 bytes (the run: %d bytes, longest line %d)" % (name, cut.count(b"\n"), limit.levels(cut, tails)[0], len(out), max(map(len, whole.split(b"\n"))))


if __name__ == "__main__":
    with ThreadPoolExecutor(2) as pool:
        for row in pool.map(one, ["nothing", "params-1", "two arguments", "rules-1", "entry", "subject-1", "chain", "pairs"]):
            print(row, flush=True)
