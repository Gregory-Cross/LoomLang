"""What does starting cost? python3 -B starting.py EVALUATOR RUNS NAME=START=PROGRAM   The same start with an allowance of 1 for work: the program is loaded, reads its input, enters, and stops at the first read.
The rest of a run is the run. LOOM_TREE as for again.py. For the compiled side the image is the same one: the grant isn't bound in it."""
import json, os, pathlib, statistics, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import again
evaluator, runs, *jobs = sys.argv[1:]
for job in jobs:
    name, start, program = job.split("="); d = json.loads(pathlib.Path(start).read_text()); d["grant"] = dict(W=1, C=1)
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t) / "s.json"; p.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")))
        for side, x in (("evaluator", evaluator), ("compiled", program)):
            rows = [again.one(side, x, os.environ["LOOM_TREE"], p, "ordinary", "count") for _ in range(int(runs))]; assert all(r["exit"] == 0 for r in rows), rows[0]
            print(name, side, "median %.1f ms of wall time, %.1f to %.1f, a record of %d bytes" % (1000 * statistics.median(r["wall_s"] for r in rows), 1000 * min(r["wall_s"] for r in rows), 1000 * max(r["wall_s"] for r in rows), rows[0]["bytes"]), flush=True)
