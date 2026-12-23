"""python3 -B emit_runs.py SCRATCH old|new : units, offers and call graphs of the programs that run."""
import json, shutil, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; S = Path(sys.argv[1]); V = sys.argv[2]; sys.dont_write_bytecode = True
sys.path[:0] = [str(S / V / "compiler/m2/machine"), str(S / V / "compiler/m2"), str(HERE)]
import a1_bundle, a1_emit, panel
BIG = 10 ** 2500 + 7
RUNS = [("flat", (10,), (0, 9)), ("calls", (20,), (0, 19)), ("subject", (30,), (0, 1)), ("unequal", (100,), (0, 4)), ("chain", (5,), (0,)), ("loop", (8,), (0,)), ("chain", (63,), (0,)), ("deep", (66, 0, 9), (0,)), ("deep", (66, 0, 150), (0,)), ("deep", (63, 0, 20), (0,)), ("calls", (12, 0, 9), (3,))]
RUNS += [("flat", (1000,), (0, 500, 999)), ("calls", (1000,), (0, 500, 999)), ("calls", (46,), (0, 45)), ("subject", (78,), (0, 1)), ("unequal", (156,), (4,))] if V == "new" else [("flat", (52,), (0, 51)), ("subject", (52,), (0, 1)), ("unequal", (141,), (4,))]
base = S / "r" / V; shutil.rmtree(base, ignore_errors=True)
for fam, a, takes in RUNS:
    d = base / ("%s-%s" % (fam, "-".join(map(str, a)))); d.mkdir(parents=True); rows = []; fn = getattr(panel, fam); units = None
    for t in takes:
        for var in ("", "low", "mid", "big"):
            if var and (a[0] >= 1000 or t != takes[0]): continue
            j = fn(a[0], t, *a[2:]) if len(a) > 1 else fn(a[0], t)
            if var == "low": j["grant"] = dict(W=60, C=1000)
            if var == "mid": j["grant"] = dict(W=100000, C=9)
            if var == "big": j["pool"]["u"] = BIG
            if var: j["start"] += "-" + var
            if fam == "loop" and var == "big" or a[-1] == 150 and var: continue
            raw = panel.raw(j); u, m = a1_bundle.bundle(raw, "production", None, 0)
            if units is None: units = u; (d / "u").mkdir(); [(d / "u" / n).write_bytes(b) for n, b in u.items()]; (d / "graph.json").write_text(json.dumps(a1_bundle.generated(raw)))
            if u != units: rows.append(None); continue
            n = "%d%s" % (t, var); (d / (n + ".json")).write_bytes(raw)
            for ob in ("ordinary", "linked-exact")[:1 if a[-1] == 150 else 2]: (d / (n + "." + ob)).write_bytes(a1_emit.prepare(raw, ob)[1]); rows.append([n, ob])
    (d / "rows.json").write_text(json.dumps([r for r in rows if r])); print(V, d.name, sum(r is None for r in rows), "variants need another image")
