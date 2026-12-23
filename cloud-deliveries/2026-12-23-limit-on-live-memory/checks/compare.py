#!/usr/bin/env python3
"""Compares the patched evaluator with second/second.py on drawn programs, and checks the claims of PROOFS.md on every record.

    compare.py EVALUATOR [--programs N] [--from SEED] [--second PROGRAM] [--quiet]

Each program first runs with ample grants. What it paid and its largest amount alive then give the grants of the other runs:
exact, one less of each kind, and smaller ones. Exit 1 on any difference or false claim, or if a kind of ending is missing."""
import argparse, collections, json, random, subprocess, sys
from multiprocessing import Pool
from pathlib import Path

sys.dont_write_bytecode = True
sys.set_int_max_str_digits(0)
import evaluator
from draw import draw

HERE = Path(__file__).resolve().parent
AMPLE = {"W": 1500, "C": 3000, "L": 3000}


def totals(a):
    return [sum(e[3][i] for e in a["events"]) for i in (0, 1)]


def claims(document, a, observer_b):
    """The claims, on one record: heights, the bound by C, the second observer."""
    g, bad = document["grant"], []
    if "end" not in a:
        return bad
    paid, top = 0, 0
    for site, visit, kind, debit, name, live in a["events"]:
        if live:
            v, r, growth = live
            if v + r + growth > g["L"]: bad.append("above L")
            if v > paid: bad.append("values above paid construction")
            if v + (debit[1] and growth) > paid + debit[1]: bad.append("values above paid construction after the event")
            top = max(top, v + r + growth)
        paid += debit[1]
    if top != a["largest"]: bad.append("largest_alive")
    if observer_b != a: bad.append("the observers differ")
    return bad


def cases(seed):
    """All runs of one program: the documents, what the evaluator says, and false claims."""
    r = random.Random(f"grants {seed}")
    base = draw(seed)
    out, false = [], []

    def go(grant):
        d = dict(base, grant=grant)
        said = evaluator.run(PROGRAM, d)
        a = evaluator.cut(*said)
        false.extend((seed, grant, "form: " + c) for c in evaluator.form(d, *said[:2]))
        b = evaluator.cut(*evaluator.run(PROGRAM, d, "linked-exact")) if seed % 5 == 0 else a
        false.extend((seed, grant, c) for c in claims(d, a, b))
        out.append((json.dumps(d, ensure_ascii=False, separators=(",", ":")), a))
        return a

    full = go(AMPLE)
    if "end" not in full:
        return out, false
    w, c = totals(full)
    need = full["largest"]
    finished = full["end"]["kind"] in ("return", "failure")
    fit = go({"W": w, "C": c, "L": need})
    if finished and (fit["end"], fit["events"]) != (full["end"], full["events"]):
        false.append((seed, "a run that fits differs under a larger limit"))
    low = go({"W": 1500, "C": 3000, "L": need - 1 if need else 0})
    if need and not (low["end"]["kind"] == "refused" and low["end"]["axis"] == "live"):
        false.append((seed, "one less than the largest amount alive is enough"))
    if [e[:5] for e in low["events"]] != [e[:5] for e in full["events"][:len(low["events"])]]:
        false.append((seed, "a refused run is no prefix"))
    go({"W": 1500, "C": 3000, "L": r.randrange(need + 1)})
    go({"W": max(0, w - 1), "C": c, "L": need} if r.random() < .3 else {"W": w, "C": max(0, c - 1), "L": need})
    go({"W": r.randrange(w + 1), "C": r.randrange(c + 1), "L": r.randrange(need + 1)})
    if r.random() < .03:
        g = dict(AMPLE)
        for k in r.sample("WCL", r.choice([1, 1, 2, 3])):
            del g[k]
        go(g)
    if r.random() < .01:
        go(dict(AMPLE, M=1))
    return out, false


def chunk(args):
    seeds, second = args
    runs, false = [], []
    for s in seeds:
        o, f = cases(s)
        runs += o
        false += f
    p = subprocess.run([sys.executable, "-B", second], input="".join(d + "\n" for d, _ in runs).encode(), capture_output=True)
    if p.returncode:
        return runs[:0], false, [("second program", p.stderr.decode()[-800:])], collections.Counter()
    theirs = [json.loads(l) for l in p.stdout.decode().split("\n") if l]
    assert len(theirs) == len(runs)
    different, kinds = [], collections.Counter()
    for (d, a), b in zip(runs, theirs):
        if "error" in a: a = {"error": True}
        if a != b: different.append((d, a, b))
        kind = "document error" if "error" in a else "report " + a["report"] if "report" in a else \
            " ".join(a["end"][k] for k in ("kind", "axis", "after") if k in a["end"])
        kinds[kind] += 1
        if kind == "refused live":
            site = json.loads(d)["program"]["definitions"]
            x, y = a["end"]["site"].split(".", 1)
            node = site[x]["sites"].get(y, ["entry"])
            kinds["  live at " + (node[1] if node[0] == "prim" else node[0])] += 1
        kinds["events"] += len(a.get("events", []))
        kinds["live checks"] += sum(e[5] is not None for e in a.get("events", []))
    return len(runs), false, different, kinds


def start(program):
    global PROGRAM
    PROGRAM = program


def main():
    p = argparse.ArgumentParser()
    p.add_argument("evaluator")
    p.add_argument("--programs", type=int, default=6000)
    p.add_argument("--from", type=int, default=0, dest="first")
    p.add_argument("--second", default=str(HERE.parent / "second/second.py"))
    p.add_argument("--quiet", action="store_true")
    a = p.parse_args()
    seeds = range(a.first, a.first + a.programs)
    parts = [(seeds[i:i + 50], a.second) for i in range(0, len(seeds), 50)]
    runs, false, different, kinds = 0, [], [], collections.Counter()
    with Pool(4, start, (str(Path(a.evaluator).resolve()),)) as pool:
        for n, f, d, k in pool.imap_unordered(chunk, parts):
            runs += n if isinstance(n, int) else 0
            false += f; different += d; kinds += k
    print(f"{a.programs} programs, {runs} runs, {len(different)} with a difference, {len(false)} false claims")
    if not a.quiet:
        for k in sorted(kinds): print(f"{kinds[k]:9}  {k}")
        for f in false[:5]: print("FALSE", f)
        for d in sorted(different, key=lambda x: len(x[0]))[:2]:
            print("DIFFERENT", *(str(x)[:3000] for x in d), sep="\n  ")
    need = ["return", "failure", "refused work", "refused construction", "refused live", "report missing-required-grant", "document error",
            "interrupted before-quote", "interrupted hold", "interrupted commit"] + ["  live at " + x for x in "entry call tuple case add sub compare length".split()]
    missing = [k for k in need if not kinds[k]] if a.programs >= 5000 else []
    if missing: print("never seen:", missing)
    return bool(different or false or missing)


if __name__ == "__main__":
    sys.exit(main())
