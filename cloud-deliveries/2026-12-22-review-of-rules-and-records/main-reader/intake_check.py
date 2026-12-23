"""The main reader's own look at three findings of 0231. usage: python3 -B intake_check.py REPOSITORY EVALUATOR"""
import json, pathlib, subprocess, sys
exe = sys.argv[2]; raw = (pathlib.Path(sys.argv[1]) / "compiler/m2/editions/E3/mixed/Entry.json").read_bytes().rstrip(b"\n"); d = json.loads(raw); key = d["batch"] + "/" + d["start"]
def hexrun(h, obs="ordinary", mode="program"):
    r = subprocess.run([exe, key, obs, mode, h], capture_output=True, stdin=subprocess.DEVNULL); return r.returncode, len(r.stdout.splitlines()), r.stderr.decode()[:110].strip()
good = raw.hex()
print("good hex            ", hexrun(good)); base = subprocess.run([exe, key, "ordinary", "program", good], capture_output=True).stdout
for name, h in [("a_ in front", "a_" + good), ("0_ in front", "0_" + good), ("zz in front", "zz" + good), ("odd length", good + "2")]: print(f"{name:20}", hexrun(h))
print("a_: same records as the good start:", subprocess.run([exe, key, "ordinary", "program", "a_" + good], capture_output=True).stdout == base)
print("observer word       ", hexrun(good, "someone")); print("route word          ", hexrun(good, mode="programme"))
s = json.loads(raw); s["context"]["schedule"] = {"selection": ["e", "n0", 1], "after": "hold", "cause": "x"}
print("schedule, unknown definition", hexrun(json.dumps(s).encode().hex()))
