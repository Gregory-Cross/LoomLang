"""Seconds, five runs of each: python3 -B bench.py EVALUATOR RESULT.jsonl CORES RUNS NAME=START=PROGRAM...     LOOM_TREE as for again.py
Sinks: a pipe whose reader only counts, a file on the disk (removed after each run), and /dev/null for the compiled side. One run at a time on the given cores, sides and sinks in turn."""
import json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import again
evaluator, result, cores, runs, *jobs = sys.argv[1:]; os.sched_setaffinity(0, set(map(int, cores.split(",")))); tree = os.environ["LOOM_TREE"]; sides = os.environ.get("SIDES", "evaluator compiled").split()
for job in jobs:
    name, start, program = job.split("=")
    for k in range(int(runs)):
        for side in sides:
            for sink in ("count", "file", "null") if side == "compiled" else ("count", "file"):
                path = result + ".record"; r = again.one(side, program if side == "compiled" else evaluator, tree, start, "ordinary", "file=" + path if sink == "file" else sink)
                if sink == "file": os.unlink(path)
                assert r["exit"] == 0 and r.get("closed", True), r
                with open(result, "a") as f: f.write(json.dumps(dict(name=name, run=k, **r)) + "\n")
