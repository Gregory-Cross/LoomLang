"""The integer programs of programs/starts in both evaluators, both observers, byte for byte. The selection becomes the entry: the
starts name a let there, which is a ground before entry (E3-d) that the second evaluator says it doesn't look for.
   programs_twice.py EVALUATOR SECOND.py"""
import importlib.util, json, pathlib, subprocess, sys
spec = importlib.util.spec_from_file_location("second", sys.argv[2]); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
bad = n = size = 0
for f in sorted((pathlib.Path(__file__).parent.parent / "programs/starts").glob("*.json")):
    d = json.loads(f.read_bytes())
    if d["context"]["descriptors"]["profile"] not in ("trial-integers", "a4-pair"): continue
    for o in ("ordinary", "linked-exact"):
        d["selection"] = [d["program"]["entry"], "entry", 1]; raw = json.dumps(d, ensure_ascii=False).encode(); p = subprocess.run([sys.argv[1], d["batch"] + "/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True)
        two = "".join(x + "\n" for x in mod.run(json.loads(raw), o)); n += 1; size += len(p.stdout)
        if p.returncode or p.stdout.decode() != two: bad += 1; print("BAD", f.name, o, p.returncode, p.stderr[:200])
print(f"{n} runs, {size} bytes of records, {bad} different"); sys.exit(bad > 0 or n == 0)
