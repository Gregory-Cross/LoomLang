"""Print C units with the compiler's own printer, from a scratch copy of compiler/m2.
usage: python3 -B print_units.py <m2 copy> <out folder> <mode production|development> <start.json or folder>...
Writes <out>/<name>/ (the bundle) and prints one line per start: PRINTED, REPORT-ONLY or REFUSED with the message."""
import sys, json, collections
from pathlib import Path
m2, out, mode = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), sys.argv[3]
sys.path.insert(0, str(m2 / "machine"))
import a1_bundle, a1_emit
starts = []
for a in map(Path, sys.argv[4:]):
    starts += sorted(a.rglob("*.json")) if a.is_dir() else [a]
tally = collections.Counter()
for p in starts:
    raw = p.read_bytes()
    try:
        d = json.loads(raw)
        if not isinstance(d, dict) or "program" not in d or "context" not in d:
            continue
    except ValueError:
        continue
    name = p.parent.parent.name + "-" + p.parent.name + "-" + p.stem
    try:
        units, meta = a1_bundle.bundle(raw, mode, None, 1 if mode == "development" else 0)
    except Exception as e:
        tally["REFUSED"] += 1
        print("REFUSED", name, type(e).__name__, str(e)[:150]); continue
    try:
        offers = {o: a1_emit.prepare(raw, o)[1] for o in ("ordinary", "linked-exact")}
    except Exception as e:
        offers = {}
        print("NO-OFFER", name, str(e)[:100])
    q = out / name; q.mkdir(parents=True, exist_ok=True)
    for f, b in units.items(): (q / f).write_bytes(b)
    for o, b in offers.items(): (q / (o + ".offer")).write_bytes(b)
    (q / "start.json").write_bytes(raw)
    kind = "REPORT-ONLY" if "only reports" in str(meta["export"]) else "PRINTED"
    tally[kind] += 1
    print(kind, name, len(units["program.c"]), "bytes", d["context"]["descriptors"]["profile"],
          "schedule" if d["context"].get("schedule") != "no-external-interruption" else "")
print("TOTAL", dict(tally))
