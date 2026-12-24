"""python3 both.py REPOSITORY EVALUATOR STARTS...   Each start of edition 3 once as it is and once with the profile a4-pair: does the reference evaluator make the
same run? Compared: order of the events, site, visit, activation, price asked, paid, left, the name of each value, the ending; or the report before entry."""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.set_int_max_str_digits(0)
root, ev = Path(sys.argv[1]), sys.argv[2]
files = [p for a in sys.argv[3:] for p in ([Path(a)] if Path(a).is_file() else sorted(Path(a).rglob("*.json")))]
def run(b, key):
    p = subprocess.run([ev, key, "ordinary", "program-stdin", str(len(b))], input=b, capture_output=True)
    if p.returncode: return ("refused", p.returncode)
    out = []
    for l in p.stdout.splitlines():
        r = json.loads(l)
        if r["kind"] == "private-event":
            c = next((f for f in r["fragments"] if f["phase"] == "Commit"), {}).get("publication") or {}
            out.append([r[k] for k in ("site", "visit", "activation", "requested", "event_debit", "settled")] + [c.get("reference"), r["primitive"]["route"] if r.get("primitive") else None])
        elif r["kind"] == "public-projection": out.append({k: r["projection"].get(k) for k in ("result", "stop", "failure")})
        elif r["kind"] == "pre-entry": out.append(r["report"])
    return out
def one(p):
    b = p.read_bytes()
    try: d = json.loads(b); key = f"{d['batch']}/{d['start']}"; prof = d["context"]["descriptors"]["profile"]
    except Exception: return None
    m, n = re.subn(rb'("profile"\s*:\s*)"a3[ab]-pair"', rb'\1"a4-pair"', b)
    if n != 1: return None
    a = run(b, key)
    calls = tail = 0
    return p, prof, a, run(m, key)
kinds, bad = {}, 0
with ThreadPoolExecutor(3) as pool:
    for r in pool.map(one, files):
        if r is None: k = "no start of edition 3"
        else:
            p, prof, a, b = r
            end = a[-1] if isinstance(a, list) else None
            what = "document refused" if end is None else "report" if "category" in end else "stop" if end.get("stop") else "failure" if end.get("failure") else "result"
            k = f"{prof} {what}: " + ("the same" if a == b else "DIFFERENT")
            if a != b: bad += 1; print("DIFFERENT", p.relative_to(root) if p.is_relative_to(root) else p.name, str(end)[:150], "|", str(b[-1])[:150])
        kinds[k] = kinds.get(k, 0) + 1
for k in sorted(kinds): print(kinds[k], k)
