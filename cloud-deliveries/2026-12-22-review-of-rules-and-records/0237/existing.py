"""Do the starts that the repository has already notice the faults that the 22 miss? Linked-exact only.
Starts: a3b-pair in compiler/m2/editions/E3/*/*.json, reference/ocaml/a3b-program-starts.json, the starts written out whole in compiler/m2/development/a1_jumps.json
with a healthy stream under 2 MB. usage: python3 -B existing.py REPOSITORY [NAME..]   Bound: those starts once per fault, stops at the first that notices."""
import glob, json, sys
from concurrent.futures import ThreadPoolExecutor
from common import *; from extra import EXTRA
import plants
R = sys.argv[1]; docs = []
def take(d, name):
    if isinstance(d, dict) and "context" in d and d["context"]["descriptors"]["profile"] == "a3b-pair": docs.append((name, d))
for f in sorted(glob.glob(R + "/compiler/m2/editions/E3/*/*.json")):
    x = json.load(open(f)); take(x, f.split("E3/")[1]) if isinstance(x, dict) else None
n1 = len(docs)
for d in json.load(open(R + "/reference/ocaml/a3b-program-starts.json")): take(d, "a3b/" + d["start"])
n2 = len(docs)
for r in json.load(open(R + "/compiler/m2/development/a1_jumps.json")):
    if "start" in r and r["jumps"] <= 100: take(r["start"], "jumps/" + r["name"])
with ThreadPoolExecutor(4) as ex: h = list(ex.map(lambda d: run(EXE, d[1], "linked-exact"), docs))
keep = [(d, x) for d, x in zip(docs, h) if len(x[3]) < 2_000_000]
ruled = [d[0] for d, _ in keep if any("rules" in f for f in d[1]["program"]["definitions"].values())]
down = [d[0] for d, x in keep for seq in [[(r["definition"] == r["target"], r["selected"]["rule"]) for r in x[1] if r.get("transition") == "rule-selection" and "selected" in r]] if any(b[0] and b[1] < a[1] for a, b in zip(seq, seq[1:]))]
print(f"E3 {n1}, a3b-program-starts {n2 - n1}, jumps {len(docs) - n2}; used {len(keep)}; with rules {len(ruled)}; a self call that needs an earlier rule than the one before: {down or 'none'}")
print("selected event at a visit above 1:", [d[0] for d, _ in keep if d[1]["selection"][2] > 1][:12])
names = sys.argv[2:]
def guarded(exe, d):
    import subprocess
    try: return run(exe, d, 'linked-exact')
    except subprocess.TimeoutExpired: return ('no end within 30 s', [], '', b'')
for name in names:
    exe = plants.OUT / name.replace(" ", "-").replace(":", "") / "evaluator"; hits = []
    if not exe.exists(): exe = plants.build(name, plants.P[name])
    with ThreadPoolExecutor(4) as ex:
        for (d, a), b in zip(keep, ex.map(lambda k: guarded(exe, k[0][1]), keep)):
            if a[3] != b[3] or a[0] != b[0]: hits.append((d[0], "crash" if a[0] != b[0] else "public" if a[1][-1].get("projection") != b[1][-1].get("projection") else "private"))
    print(f"{name}: {len(hits)} notice: {hits[:5]}")
    print("    extra:", [(k, "public" if a[1][-1].get("projection") != b[1][-1:] and a[1][-1].get("projection") != (b[1][-1].get("projection") if b[1] else None) else "private") for k, d in EXTRA.items() for a, b in [(run(EXE, d), run(exe, d))] if a[3] != b[3] or a[0] != b[0]])
