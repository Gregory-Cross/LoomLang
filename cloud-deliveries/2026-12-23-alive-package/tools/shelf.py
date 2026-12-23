"""The shelf in examples/, with its 26 inputs. First write the start documents:
python3 -B examples/run.py all --prepare --records FOLDER
python3 -B shelf.py EVALUATOR FOLDER : each as a4-live at L large, just enough, one short."""
import glob, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from against import differs, record
from alive import Run


def one(f):
    doc = json.load(open(f, encoding="utf-8"))
    doc["context"]["descriptors"]["profile"] = "a4-live"
    def at(L):
        d = {**doc, "grant": {**doc["grant"], "L": L}}
        run = Run(d).run()
        code, rows, said = record(sys.argv[1], d)
        return run, differs(d, rows, run) if rows else said
    big, d0 = at(10**9)
    enough, d1 = at(big.largest)
    short, d2 = at(big.largest - 1)
    if enough.end != big.end: d1 = d1 or "just enough isn't enough"
    if short.end != {"stop": {"axis": "live"}}: d2 = d2 or "one short isn't short"
    top = max((e for e in big.events if e["check"]), key=lambda e: e["values"] + e["calls"] + e["growth"])
    return os.path.basename(f)[:-11], big, top, [d for d in (d0, d1, d2) if d]


if __name__ == "__main__":
    bad = 0
    with ThreadPoolExecutor(3) as pool:
        for name, run, top, off in pool.map(one, sorted(glob.glob(sys.argv[2] + "/*.start.json"))):
            bad += bool(off)
            print(f"{'equal' if not off else 'DIFFERENT':9} {name:34} work {run.paid[0]:6} constr. {run.paid[1]:5} largest_alive {run.largest:4} "
                  f"= values {top['values']:3} + calls {top['calls']:3} + asked {top['growth']:2} at {top['site']}", *[o[:300] for o in off])
    sys.exit(bool(bad))
