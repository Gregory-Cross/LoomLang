"""Starts of shelf programs at several lengths. usage: python3 lengths.py BASE/examples FOLDER"""
import json, pathlib, runpy, sys
shelf, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]); t = runpy.run_path(str(shelf / "run.py"))
kind = {r["name"]: r for r in json.loads((shelf / "catalogue.json").read_text())}
def put(name, label, data): p = json.loads((shelf / name / "program.json").read_text()); r = kind[name]; (out / f"{label}.json").write_bytes(t["make_start"](p, r["kind"], dict(data=data, grant=dict(W=9_999_999, C=9_999_999)), r.get("profile", "a3b-pair"))[1])
for n in (12, 24, 48, 96, 192): put("15-divisible-by-three", f"15-states-{n:03}", [1, 0, 1] * (n // 3)); put("04-tuple-sum", f"04-sum-{n:03}", [3] * n)
for n in (12, 24, 48, 96, 192): put("03-recursive-sum", f"03-sum-{n:03}", n)
