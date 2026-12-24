"""Random programs of the kind: does `accepts` take the emitter's text (textcheck)? Does the compiled image write the evaluator's record, byte for
byte? And is Lean's run, which the theorem speaks of, the evaluator's (checks/compare.py of E3, with --starts)?
usage: panel.py TREE EVALUATOR OUT PROGRAMS IMAGES"""
from image import *
from three import three
import random, copy, subprocess
from concurrent.futures import ThreadPoolExecutor
OUT, PROGRAMS, IMAGES = Path(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
R = random.Random(619)
OPS = "add", "sub", "compare"

def program(n):
    """A tree with n operations, its sites written in a random order under random names."""
    names = [f"{a}{b}" for a in "abcxyz_" for b in ("", "-1", " 2", "_q", "33")] + [f"n{i}" for i in range(100)]
    names.remove("x"); R.shuffle(names); sites, pool = [], {}
    def tree(n):
        s = names.pop()
        if n == 0:
            if R.random() < .5: sites.append((s, ["local", "main.x"]))
            else:
                l = R.choice(["k", "k2", "big one", "z"]); pool[l] = dict(k=3, k2=10**30, z=0, **{"big one": 2**64})[l]
                sites.append((s, ["literal", l]))
        else:
            a = R.randrange(n); left, right = tree(a), tree(n - 1 - a)
            sites.append((s, ["prim", R.choice(OPS), [left, right]]))
        return s
    root = tree(n); R.shuffle(sites)
    return dict(sites), root, pool

def runs(s):
    """Allowances around what the program costs, and stops of the host at each boundary."""
    free = json.loads(evaluator(dict(s, grant=dict(W=10**9, C=10**9)))["ordinary"][1].splitlines()[-2])["committed_pair"]
    w, c = free
    entry = s["program"]["entry"]; sites = list(s["program"]["definitions"][entry]["sites"])
    for W, C in {(w, c), (w + 5, c + 5), (max(w - 1, 0), c), (w, max(c - 1, 0)), (0, 0), (1, 0), (w // 2, c), (w, c // 2)}:
        yield dict(s, grant=dict(W=W, C=C))
    for after in ("before-quote", "hold", "commit"):
        for occ in R.sample(sites, min(2, len(sites))) + ["entry"]:
            t = copy.deepcopy(s); t["context"]["schedule"] = dict(selection=[entry, occ, 1], after=after, cause="host")
            yield dict(t, grant=dict(W=w, C=c))

made = []
for i in range(PROGRAMS):
    sites, root, pool = program(i % 12)
    made.append(start(sites, root, pool=pool, x=R.choice([1, 5, 2**64 - 1, 10**40]) if 0 in pool.values() else R.choice([0, 1, 10**40])))
OUT.mkdir(exist_ok=True)
for i, s in enumerate(made):
    (OUT / f"{i}.json").write_bytes(raw(s)); (OUT / f"{i}.c").write_text(text(s))
(OUT / "list").write_text("".join(f"{OUT}/{i}.json {OUT}/{i}.c\n" for i in range(len(made))))

chosen = list(three.items()) + [(f"random {i}", s) for i, s in enumerate(made[:IMAGES])]
def judge(item):
    name, s = item
    # one image for all runs of a program: its text doesn't depend on the offer
    docs = [t for x in ({5, 0, 9, 2**70} if name in three else {s["pool"]["input"]}) for t in runs(dict(s, pool=dict(s["pool"], input=x)))]
    program = compiled.build("panel " + name, docs[0], "production", [])
    bad, ends = [], []
    for d in docs:
        assert text(d) == text(docs[0])
        for o in run.OBSERVERS:
            got = compiled.child(program, compiled.emit.prepare(raw(d), o)[1])
            want = run.ask_evaluator(EVALUATOR, raw(d), o)
            last = json.loads(want[1].splitlines()[-1])["projection"]
            ends.append("return" if "result" in last else last["stop"].get("cause", str(sorted(last["stop"]))))
            if got != want: bad.append((name, d["grant"], d["context"]["schedule"], o))
    return docs, bad, ends
with ThreadPoolExecutor(4) as e: results = list(e.map(judge, chosen))
import collections
print("images:", len(chosen), "runs:", sum(len(r[2]) for r in results), "with another record than the evaluator's:", sum(len(r[1]) for r in results))
print("ends:", dict(collections.Counter(x for r in results for x in r[2])))
for r in results:
    for b in r[1][:2]: print("  ", b)
(OUT / "starts.jsonl").write_bytes(b"".join(raw(d) for r in results for d in r[0]))
