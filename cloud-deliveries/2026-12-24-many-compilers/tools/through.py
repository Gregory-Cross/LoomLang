#!/usr/bin/env python3
"""python3 through.py PATCHED_TREE EVALUATOR FORTY_FOLDER OUT.jsonl COMPILER...: the patched linux-compile.py itself, its build and its comparison, over the forty starts and all of edition 4's set."""
import collections, concurrent.futures as cf, importlib.util, json, pathlib, subprocess, sys, tempfile
sys.dont_write_bytecode = True; sys.set_int_max_str_digits(0)
T, EV, F, OUT = map(lambda p: pathlib.Path(p).resolve(), sys.argv[1:5])
spec = importlib.util.spec_from_file_location("lc", T / "compiler/linux-compile.py"); lc = importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
def one(job):
    cc, name, raw = job
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t, "p")
        try: room = lc.build(raw, d, cc)
        except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as e: return cc, name, "NOT COMPILED", type(e).__name__ + ": " + str(e)[:120]
        words = []
        for o in ("ordinary", "linked-exact"):
            a, b = lc.evaluator(EV, raw, o), lc.compiled(d, raw, o); words.append(lc.compare(a, b, 60)[0]); b.ready.close()
        return cc, name, " / ".join(sorted(set(words))), room
t = T / "compiler/m2/editions/E4/tests"; names = [l.split("\t", 1)[0] for l in (t / "SET.tsv").read_text().splitlines()[1:]]
rows = [("forty:" + x["name"], (F / "starts" / (x["name"] + ".json")).read_bytes()) for x in json.loads((F / "PLAN.json").read_text())] + [("e4:" + n, b + b"\n") for n, b in zip(names, (t / "starts.jsonl").read_bytes().split(b"\n"))]
with cf.ProcessPoolExecutor(4) as pool, open(OUT, "w") as f:
    for cc in sys.argv[5:]:
        done = list(pool.map(one, [(cc, *r) for r in rows], chunksize=4)); f.writelines(json.dumps(x) + "\n" for x in done); f.flush()
        print(cc, lc.known(cc), dict(collections.Counter(x[1].split(":")[0] + ":" + x[2] for x in done)), flush=True)
