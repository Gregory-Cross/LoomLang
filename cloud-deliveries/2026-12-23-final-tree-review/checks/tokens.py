"""tokens.py : after which step do the tokens of each edition's runtime change? gcc -E -P of each unit, on the trees s1..s5."""
import json, os, subprocess, sys
from pathlib import Path
W = Path(os.environ["W"]); one = {}
for line in open("starts.jsonl", encoding="utf-8"):
    d = json.loads(json.loads(line)[1])
    c = d.get("context")
    if isinstance(c, dict) and isinstance(c.get("descriptors"), dict) and isinstance(c["descriptors"].get("profile"), str): one.setdefault(c["descriptors"]["profile"], []).append(d)
code = """import sys,json;sys.path.insert(0,sys.argv[1]+"/compiler/m2/machine");import a1_bundle,a1_emit
u,_=a1_bundle.bundle(a1_emit.written(json.load(sys.stdin)),"production",None,0);print(json.dumps({k:v.decode() for k,v in u.items()}))"""
ct = json.load(open("ct-base.json"))[0]; good = {}
for i, line in enumerate(open("starts.jsonl", encoding="utf-8")):
    if ct[str(i)][0] == "image": good.setdefault(ct[str(i)][2], json.loads(json.loads(line)[1]))
one = good
for prof in ("b3-pair", "a1-add-pair", "a2-pair", "a3a-pair", "a3b-pair"):
    last = None
    for t in ("base", "s1", "s2", "s3", "s4", "s5"):
        u = json.loads(subprocess.run([sys.executable, "-B", "-c", code, str(W / t)], input=json.dumps(one[prof]), capture_output=True, text=True, check=True).stdout)
        at = W / "my/tok"; at.mkdir(exist_ok=True); [q.unlink() for q in at.iterdir()]
        for n, s in u.items(): (at / n).write_text(s)
        now = {n: subprocess.run(["gcc", "-E", "-P", "-I", str(W / "tools/checks/shim"), "-I", str(at), str(at / n)], capture_output=True, text=True, check=True).stdout.split() for n in u if n.endswith(".c")}
        if last: print(prof, t, "tokens change in", [n for n in now if " ".join(now[n]) != " ".join(last[n])] or "nothing")
        last = now
