"""Two claims of the page that no record shows by itself. usage: sentences2.py TREE EVALUATOR"""
import json, subprocess, sys
from pathlib import Path
T = Path(sys.argv[1])/"compiler/m2/editions/E4/tests"; sys.path.insert(0, str(T)); sys.dont_write_bytecode = True; import run
D = {json.loads(l)["start"]: json.loads(l) for l in (T/"starts.jsonl").read_bytes().decode().split("\n")[:-1]}
def ev(d):
    b = (run.dump(d)+"\n").encode(); b = (json.dumps(d, ensure_ascii=False, separators=(",", ":"))+"\n").encode()
    p = subprocess.run([sys.argv[2], d["batch"]+"/"+d["start"], "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True); assert p.returncode == 0, p.stderr; return p.stdout
site = lambda s: {"parameters": ["p"], "root": "r", "sites": s}
base = json.loads(json.dumps(D["divmod-34"])); a = json.loads(json.dumps(base)); a["program"]["definitions"]["never"] = site({"r": ["literal", next(iter(a["pool"]))]})
print("a definition that is never called, lines identical:", ev(a) == ev(base))
x = json.loads(json.dumps(base)); x["pool"] = {"x": 13, "y": 3}; x["admissions"] = {"h": "x"}; x["builtin_pool"] = []; x["program"] = {"entry": "d", "definitions": {"d": site({"r": ["literal", "y"]})}}; x["selection"] = ["d", "r", 1]
y = json.loads(json.dumps(x)); y["pool"]["x"] = 7
print("another input under the same name, lines identical:", ev(x) == ev(y))
# an ordered stop whose cause is a word of the build
o = json.loads(json.dumps(base)); s = o["selection"]; o["context"]["schedule"] = {"selection": s, "after": "hold", "cause": "memory guard"}; want = ev(o)
def says(want, code, out):
    import hashlib; v = run.judge((0, len(want), hashlib.sha256(want).hexdigest()), code, out, b"")
    if (v[0] == "incomplete" and out or v[1] == "other bytes") and not want.startswith(out): return ("incomplete, own stop: "+str(own)) if (own := run.own_stop(want, out)) else "different"
    return v[0]
print("ordered with the word of the build, given as ordered, exit 0:", says(want, 0, want))
o["context"]["schedule"]["cause"] = "another"; w2 = ev(o); print("ordered with another cause, the build says its own at that visit:", says(w2, 0, want.replace(b'"cause":"memory guard","selection"', b'"cause":"another","selection"').replace(b'"after":"hold","cause":"memory guard","selection"', b'"after":"hold","cause":"another","selection"')))
i = max(k for k, l in enumerate(ev(base).split(b"\n")[:-1]) if b'"commit":{' in l); L = ev(base).split(b"\n"); due = json.loads(L[i]); wrong = run.dump(run.stopped(due, [9, 9], "memory guard")).encode()
print("the right cause, another balance in the line of the stop:", says(ev(base), 3, b"\n".join(L[:i]+[wrong])+b"\n"))
