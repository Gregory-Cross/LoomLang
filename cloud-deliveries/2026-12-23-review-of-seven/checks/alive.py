"""alive.py EVALUATOR : does a run that divides again and again stay small? No fault is planted. One loop lets quotient, remainder and tuple go,
the other keeps every quotient in a growing tuple: that one shows that the measure sees a value that stays. Greatest memory of the process, in MB."""
import json, os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
ev = sys.argv[1]; D = 6000; X = "1" * D
def run(a):
    what, n = a
    keep = what == "quotients kept"
    sites = dict(i=["prim", "divmod", ["x", "y"]], x=["literal", "x"], y=["literal", "y"], t=["local", "f.l"], z=["literal", "z"], g=["get", "t", "z"], l=["let", "i", "c"], c=["call", "f", ["v"]])
    sites.update(dict(v=["tuple", ["o", "g"]], o=["local", "f.q"]) if keep else dict(v=["get", "t", "u"], u=["literal", "u"])); 
    if not keep: del sites["g"], sites["z"]
    price = D + 2 + D + 4 + 3 + 8 * (2 * (D + 4)).bit_length() + 6 + 2 * (D - 1) * 10 + 7 + 14
    d = dict(batch="M", start="m", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule="no-external-interruption", scope="serial-root"), pool=dict(x=["natural", D, X], y=3, z=0, u=1), admissions={"h": "y"}, offered=["h"],
      grant=dict(W=price * n, C=10 ** 9), declarations=[], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(r=["call", "f", ["a"]], a=["local", "d.p"])), f=dict(parameters=["q"], root="l", sites=sites))), selection=["d", "r", 1], builtin_pool=[])
    b = json.dumps(d).encode(); f = tempfile.TemporaryFile(); f.write(b); f.seek(0); o = tempfile.TemporaryFile(); p = subprocess.Popen([ev, "M/m", "ordinary", "program-stdin", str(len(b))], stdin=f, stdout=o, stderr=subprocess.PIPE)
    _, st, ru = os.wait4(p.pid, 0); p.returncode = 0; o.seek(0); k = sum(b'"event":"divmod"' in l and b'"phase":"Commit"' in l for l in o); return what, n, k, os.waitstatus_to_exitcode(st), ru.ru_maxrss // 1024
with ThreadPoolExecutor(4) as t:
    for r in t.map(run, [(w, n) for n in (100, 400, 1000) for w in ("all let go", "quotients kept")]): print("%-16s grant for %4d rounds, divisions paid %4d, exit %d, %4d MB" % r, flush=True)
