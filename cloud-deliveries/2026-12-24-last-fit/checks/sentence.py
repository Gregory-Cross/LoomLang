#!/usr/bin/env python3
"""sentence.py TREE [old]    Is what examples/README.md says about looking up the numbers true of the start documents that run.py writes for 08, 10 and 13?
From `admissions` through `pool` one must come to the question's own numbers. With `old`: the sentence as delivered, "they stand under names that begin with shelf_input"."""
import json, subprocess, sys, tempfile
from pathlib import Path
T = Path(sys.argv[1]).resolve(); old = "old" in sys.argv[2:]; bad = seen = 0
QUESTION = {"08-prime-proof-tree": lambda q: [q["n"]], "10-pell-least-solution": lambda q: [q["d"], q["x"], q["y"]], "13-code-distance": lambda q: [q["n"], q["G"], q["d"]]}
flat = lambda v: tuple(map(flat, v)) if isinstance(v, (list, tuple)) else v
for name, asked in QUESTION.items():
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([sys.executable, "-B", str(T / "examples/run.py"), name, "--prepare", "--records", str(Path(tmp) / "r")], check=True, capture_output=True)
        for f in sorted((Path(tmp) / "r").glob("*.start.json")):
            d = json.loads(f.read_bytes()); pool, used = d["pool"], set()
            def value(k):
                v = pool[k]
                if isinstance(v, int): used.add(k); return v
                return tuple(map(value, v[1])) if v[0] == "tuple" else (v[1], v[3], value(v[4]))
            parts = [value(k) for k in pool[d["admissions"]["input"]][1]]
            used.clear(); [value(k) for k in pool[d["admissions"]["input"]][1][:len(asked(json.loads((T / "examples" / name / "input-1.json").read_bytes())["data"]["question"]))]]
            source = f.name[len(name) + 1:].replace(".start.json", ".json"); want = asked(json.loads((T / "examples" / name / source).read_bytes())["data"]["question"])
            good = all(k.startswith("shelf_input") for k in used) if old else [flat(x) for x in want] == parts[:len(want)]
            seen += 1; bad += not good; print("ok  " if good else "FALSE", f.name, "the question's numbers stand under", sorted(used))
print(f"{seen} documents, {bad} for which the sentence is false"); sys.exit(bool(bad) or not seen)
