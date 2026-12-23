"""old_suites.py BASE BINDIR REPO : which faults the repository's own program suites (reference/ocaml/*-program-starts.json, b16 aside) notice, both observers."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from compare import run
base, bins, repo = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); starts = []
for f in sorted((repo/"reference/ocaml").glob("*-program-starts.json")):
    for st in json.load(open(f)):
        name = (st.get("fixture_key") or "%s/%s" % (st["batch"], st["start"])) + ("/" + st["reading"] if st.get("reading") else "")
        for o in ("ordinary", "linked-exact"): starts.append((f.name, name, json.dumps(st, ensure_ascii=False, separators=(",", ":")).encode(), o))
truth = [run(base, n, b, o) for _, n, b, o in starts]
print(len(starts), "observer runs; base exits", {e: sum(t[0] == e for t in truth) for e in {t[0] for t in truth}})
for exe in sorted(p for p in bins.iterdir() if p.is_file()):
    hits = [s for s, t in zip(starts, truth) if run(exe, s[1], s[2], s[3]) != t]
    print(exe.name, len(hits), sorted({h[0].split("-program")[0] for h in hits}))
