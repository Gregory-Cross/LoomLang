"""Do the bound suites, or the 180 E3 files with their paper answers, notice an evaluator whose compare calls a wider left operand equal?
usage: python3 -B compare_reach.py REPO GOOD PLANTED"""
import collections, json, pathlib, sys
repo = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(repo / "cloud-deliveries/2026-12-22-review-of-rules-and-records/reference-build"))
from run_start import run
base = repo / "compiler/m2/editions/E3"; differ = []; n = 0; ends = collections.Counter(); wider = []
for f in sorted(p for d in ("mixed", "derived", "gaps", "prices") for p in (base / d).glob("*.json")):
    d = json.loads(f.read_bytes()); d = d if "batch" in d else None
    if d is None: continue
    a = run(sys.argv[2], f.read_bytes().rstrip(b"\n")); b = run(sys.argv[3], f.read_bytes().rstrip(b"\n")); n += 1
    ends[("exit", a[0], a[1][-1]["kind"] if a[1] else "no record")] += 1
    if a[3] != b[3]: differ.append((f.name, a[1][-1].get("projection", {}).get("result"), b[1][-1].get("projection", {}).get("result")))
print("E3 files run", n, dict(ends)); print("records differ under the planted fault:", len(differ)); [print("  ", x) for x in differ]
# which width pairs do the bound program suites compare?
import subprocess, re
pairs = collections.Counter(); per = collections.Counter()
for f in sorted((repo / "reference/ocaml").glob("*-program-starts.json")):
    x = json.loads(f.read_bytes()); x = x if isinstance(x, list) else x.get("starts", x)
    for d in (x if isinstance(x, list) else list(x.values())):
        if not isinstance(d, dict) or "start" not in d: continue
        k = d.get("fixture_key") or d["batch"] + "/" + d["start"]
        if "reading" in d: k += "/" + d["reading"]
        raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
        r = subprocess.run([sys.argv[2], k, "linked-exact", "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=30)
        per[f.name] += 1
        for line in r.stdout.splitlines():
            for m in re.finditer(rb'"method":"width","widths":\[(\d+),(\d+)\]', line): pairs[("wider left" if int(m[1]) > int(m[2]) else "wider right")] += 1
            pairs["same width"] += len(re.findall(rb'"method":"digits"', line))
print("program starts run", dict(per)); print("compares reached, by widths:", dict(pairs))
