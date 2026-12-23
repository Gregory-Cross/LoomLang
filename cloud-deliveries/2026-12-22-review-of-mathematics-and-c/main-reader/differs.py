"""First differing line of every run that 0223/run_units.py reports as DIFFERS (all 14, not a sample).
usage: python3 -B differs.py RUN_UNITS.py BUNDLES SHIM CACHE EVALUATOR START..."""
import sys, os, json, subprocess
from pathlib import Path
a = sys.argv[1:]; sys.argv = [a[0], *a[1:5], "no-such-start"]
g = {"__name__": "x"}; exec(open(a[0]).read(), g)
for name in a[5:]:
    d = Path(a[1]) / name; objs = [g["compiled"](d, u, (d / (u + ".c")).read_bytes()) for u in g["UNITS"]]
    exe = d / "run"; subprocess.run(["gcc", "-fsanitize=undefined,address", *map(str, objs), "-o", str(exe)], check=True)
    for obs in ("ordinary", "linked-exact"):
        get, put = os.pipe(); env = dict(os.environ, LOOM_M1_READY=str(g["READY"]), LOOM_M2_LIVE=str(put), LOOM_M2_CHALLENGE="0"*32)
        r = subprocess.run([str(exe)], input=(d / (obs + ".offer")).read_bytes(), capture_output=True, env=env, pass_fds=(g["READY"], put)); os.close(put); os.close(get)
        raw = (d / "start.json").read_bytes(); s = json.loads(raw)
        e = subprocess.run([a[4], s.get("fixture_key", s["batch"] + "/" + s["start"]) + ("/" + s["reading"] if "reading" in s else ""), obs, "program-stdin", str(len(raw))], input=raw, capture_output=True)
        x, y = r.stdout.splitlines(), e.stdout.splitlines(); i = next(i for i in range(max(len(x), len(y))) if x[i:i+1] != y[i:i+1])
        print(name, obs, "native", len(x), "reference", len(y), "first other line", i + 1, "native text:", (x[i] if i < len(x) else b"END").decode()[-330:], flush=True)
    exe.unlink()
