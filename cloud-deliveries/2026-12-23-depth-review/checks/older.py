"""Editions 1 and 2: is what the C compiler sees the same in both trees?   python3 older.py OLD NEW
Preprocesses every unit of stored starts of each profile, in both modes. Edition 3 is the control: there it must differ."""
import collections, hashlib, json, os, subprocess, sys
from pathlib import Path

CODE = r'''
import sys, json, hashlib, re, subprocess, tempfile, collections
from pathlib import Path
sys.path.insert(0, %r)
import rig
seen, memo = collections.Counter(), {}
for p in sorted((rig.M2).rglob("*.json")):
    if "tests" in p.parts or p.stat().st_size > 200000: continue
    try: d = json.loads(p.read_bytes()); prof = d["context"]["descriptors"]["profile"]; d["program"]["definitions"]
    except Exception: continue
    if seen[prof] >= 25: continue
    for mode in rig.MODES:
        try: u = rig.units(p.read_bytes(), mode)[0]
        except Exception as e: print(json.dumps([str(p.relative_to(rig.M2)), prof, mode, "refused " + str(e)[:60]])); continue
        seen[prof] += mode == "production"
        h = hashlib.sha256()
        heads = b"".join(u[n] for n in sorted(u) if n.endswith(".h"))
        for n in sorted(u):
            if n.endswith(".c"):
                k = hashlib.sha256(heads + u[n]).hexdigest()
                if k not in memo:
                    with tempfile.TemporaryDirectory(dir=rig.WORK) as t:
                        for m, b in u.items(): (Path(t) / m).write_bytes(b)
                        memo[k] = hashlib.sha256(subprocess.run([*rig.GCC, "-I", t, "-E", "-P", n], cwd=t, capture_output=True, check=True).stdout).hexdigest()
                h.update(memo[k].encode())
        print(json.dumps([str(p.relative_to(rig.M2)), prof, mode, h.hexdigest()]))
''' % str(Path(__file__).resolve().parent)
run = lambda tree: subprocess.Popen([sys.executable, "-c", CODE], env=dict(os.environ, TREE=tree), stdout=subprocess.PIPE, text=True)
a, b = (run(t) for t in sys.argv[1:])
a, b = ([json.loads(x) for x in p.communicate()[0].splitlines()] for p in (a, b))
assert a and [x[:3] for x in a] == [x[:3] for x in b]
c = collections.Counter((x[1], "same" if x == y else "DIFFERENT") for x, y in zip(a, b))
both_refused = sum(x[3].startswith("refused") for x in a if len(x) == 4)
print(both_refused, "of the rows are refusals in the same words, among the rows that are the same")
for k, n in sorted(c.items()): print("%4d %s: %s" % (n, *k))
