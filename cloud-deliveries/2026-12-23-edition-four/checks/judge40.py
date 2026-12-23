"""judge40.py ANSWERS MAP SET : the answers of a blind reader against the stored records."""
import sys, json, lzma
A = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]; M = json.load(open(sys.argv[2]))
R = {n: t for n, o, t in map(json.loads, lzma.open(sys.argv[3] + "/records.jsonl.xz", "rt", encoding="utf-8")) if o == "ordinary"}
bad = 0; fields = 0
for a in A:
    n = M[a["start"]]; L = [json.loads(l) for l in R[n].splitlines()]
    if not L: w = dict(ending="refused")
    elif L[0]["kind"] == "pre-entry": w = dict(ending="report", cause=L[0]["report"]["cause"])
    else:
        p = L[-1]["projection"]; e = [l for l in L if l["kind"] == "private-event"][-1]; s = p.get("stop", {}); q = {f["phase"]: f for f in e["fragments"]}; Q = q.get("Quote", {})
        w = dict(ending="result" if "result" in p else "failure" if "failure" in p else s.get("axis", "interruption"), site=e["site"], visit=e["visit"], requested=e["requested"], deficits=e["deficits"], balances_before=e["balances_before"],
                 phases=[f["phase"] for f in e["fragments"]], S=q.get("WorkCheck", {}).get("width_evidence", {}).get("possible_widths"), result=p.get("result"))
        if "e4_price" in Q: w["row"] = Q["e4_price"]["route"]
    d = {k: (v, a.get(k)) for k, v in w.items() if a.get(k) != v}; fields += len(w)
    if d: bad += 1; print(a["start"], n, d)
print(len(A), "answers,", fields, "fields,", bad, "answers with a difference")
