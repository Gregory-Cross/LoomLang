"""python3 panel.py CHECKER.py {stored CORPUS.pickle | fresh FIRST N} [--run EVERY] : the checker's records against the evaluator's, byte for byte.
stored: every start of edition 3 in the repository (tools/corpus.py). fresh: N starts, of three kinds: plain.py, attack.py's odd(), and random_starts.py without rules.
With --run K every K-th text is compiled too and the image's record compared. Each no is counted by its reason, and so is what the evaluator says to that start."""
import collections, json, pickle, sys, os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import probe
from probe import lab
CHECKER = probe.load(sys.argv[1])
EVERY = int(sys.argv[sys.argv.index("--run") + 1]) if "--run" in sys.argv else 0

def fresh(seed):
    import attack, plain, random_starts
    k = seed % 5
    d = plain.make(seed) if k < 2 else attack.odd(seed) if k < 4 else random_starts.make(seed, ["add", "sub", "compare"], "a3b-pair")
    if k == 4:
        i = 0
        while any("rules" in f for f in d["program"]["definitions"].values()): i += 1; d = random_starts.make(seed * 1000 + i, ["add", "sub", "compare"], "a3b-pair", big=i % 2 == 0)
    return "fresh %d kind %d" % (seed, k), lab.raw(d)

def one(job):
    n, where, raw = job
    if raw is None: where, raw = fresh(where)
    d = json.loads(raw)
    if not (isinstance(d.get("batch"), str) and isinstance(d.get("start"), str)): return where, [("no key in the document", "malformed", "")] * 2
    try: c = lab.text(raw)
    except Exception as why:
        return where, [("no text", "evaluator exit %s" % lab.reference(raw, o)[0], "") for o in lab.OBSERVERS]
    out = []
    for o in lab.OBSERVERS:
        ok, rec = CHECKER.examine(c, d, o); e = lab.reference(raw, o)
        kind = "timeout" if e[0] == "timeout" else "refused" if e[0] else "pre-entry" if b'"kind":"pre-entry"' in e[1][-200000:] and e[1].count(b"\n") == 1 else "admitted"
        lines = json.loads(e[1].splitlines()[-1]) if kind == "admitted" else {}
        end = "-" if kind != "admitted" else "result" if "result" in lines["projection"] else "stop " + str(lines["projection"]["stop"].get("axis", "host"))
        if ok: said = "yes, equal" if e[1] == rec and not e[0] else "YES, DIFFERENT"
        else: said = "no: " + rec.decode()[:110]
        extra = ""
        if EVERY and n % EVERY == 0 and kind == "admitted":
            im, w = lab.build(raw, c)
            g = lab.run(im, probe.a1_emit.prepare(raw, o)[1]) if im else (None, b"", b"", None)
            extra = "image " + lab.verdict(e, g)
        out.append((said, kind + " " + end, extra))
    return where, out

if __name__ == "__main__":
    if sys.argv[2] == "stored": rows = [(w, r) for w, r, t, _ in pickle.load(open(sys.argv[3], "rb"))]
    else: a, k = int(sys.argv[3]), int(sys.argv[4]); rows = [(s, None) for s in range(a, a + k)]
    jobs = [(i, w, r) for i, (w, r) in enumerate(rows)]; count = collections.Counter(); images = collections.Counter(); odd = []
    with ProcessPoolExecutor(int(os.environ.get("JOBS", "3"))) as pool:
        for where, out in pool.map(one, jobs, chunksize=1):
            for said, kind, extra in out:
                count[said.split(" expected")[0] if not said.startswith("no: ") else said, kind] += 1
                if extra: images[extra] += 1
                if said.startswith("YES") or kind.startswith("admitted") and said.startswith("no: ") or extra and extra != "image equal": odd.append((where, said, kind, extra))
    print(len(jobs), "starts, both observers")
    for (s, k), n in sorted(count.items(), key=lambda x: -x[1]): print("%6d  %-28s %s" % (n, k, s))
    if images: print("images:", dict(images))
    print("to look at:", len(odd)); [print("  ", *x) for x in odd[:60]]
