"""shelf.py OLD NEW: the 13 examples of the repository, which are the nearest thing to real programs here. Frames under mingw before and after, and every input
run with an image of each tree and compared with the evaluator's whole stream. One JSON line for each example."""
import collections, concurrent.futures as cf, glob, json, os, runpy, shutil, subprocess, sys
from pathlib import Path
import sizes

if sys.argv[1] == "--runs":                                   # with TREE set to one tree: documents on standard input, verdicts on standard output
    import rig
    def one(line):
        n, d = json.loads(line)
        data = rig.raw(d); ref = rig.reference(data, "ordinary")
        at = rig.WORK / ("shelf-%d-%d" % (os.getpid(), n))
        try:
            got = rig.run(rig.image(rig.units(data), at), rig.wire(data, "ordinary"))
            return n, rig.verdict(ref, got)
        except Exception as e:
            return n, "no image: " + str(e)[:80]
        finally:
            shutil.rmtree(at, ignore_errors=True)
    with cf.ThreadPoolExecutor(3) as pool:
        print(json.dumps(list(pool.map(one, sys.stdin))))
    sys.exit()
old, new = sys.argv[1:3]
run = runpy.run_path(old + "/examples/run.py")
import gen
docs, names = [], []
for row in json.load(open(old + "/examples/catalogue.json")):
    t = json.load(open(f"{old}/examples/{row['name']}/program.json"))
    for p in sorted(glob.glob(f"{old}/examples/{row['name']}/input*.json")):
        docs.append(run["make_start"](t, row["kind"], json.load(open(p)))[0]); names.append(row["name"])
first = {n: i for i, n in reversed(list(enumerate(names)))}
some = [docs[i] for i in first.values()]
before, after = (dict(zip(first, sizes.answers(t, some))) for t in (old, new))
verdicts = {}
for label, tree in (("before", old), ("after", new)):
    p = subprocess.run([sys.executable, "-B", __file__, "--runs"], input="".join(json.dumps(x) + "\n" for x in enumerate(docs)), capture_output=True, text=True, env=dict(os.environ, TREE=tree))
    for n, v in json.loads(p.stdout):
        verdicts.setdefault(names[n], {}).setdefault(label, collections.Counter())[v] += 1
for n in sorted(first):
    b, a = before[n], after[n]
    d = docs[first[n]]
    last = [f + "." + s for f, s, g, e, _ in gen.ways(d) if e and f != g and f != d["program"]["entry"]]
    print(json.dumps(dict(example=n, definitions=len(d["program"]["definitions"]), calls_handed_over=len(last), largest_frame_before=max(b.values()) if type(b) is dict else b, largest_frame_after=max(a.values()) if type(a) is dict else a,
          grown=max((a[f] - b[f] for f in b), default=0) if type(a) is type(b) is dict else None, drivers=sum(f.startswith("group_") for f in a) if type(a) is dict else None, runs=verdicts[n])))
