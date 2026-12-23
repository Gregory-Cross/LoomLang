"""Both start documents on the reference evaluator: exact allowance, one below on each axis; records against the author's trace.
usage: python3 -B starts.py EVALUATOR PACKET_FOLDER"""
import json, sys
from pathlib import Path
from ev import run
exe, P = sys.argv[1], Path(sys.argv[2])
def events(out):
    L = [json.loads(x) for x in out.splitlines()]
    return [x for x in L if x["kind"] == "private-event"], L[-1]
def slim(e): return [e["definition"], e["occurrence"], e["visit"], e["event_debit"], e["settled"]]
def same(ev, trace):
    if len(ev) != len(trace): return "length %d %d" % (len(ev), len(trace))
    for i, (e, t) in enumerate(zip(ev, trace)):
        if slim(e) != [t["definition"], t["site"], t["visit"], t["debit"], t["available"]]: return "first difference at event %d" % (i + 1)
    return "equal"
for name, tr in (("START-SOLUTION", "TRACE-SOLUTION"), ("START-CONTRADICTION", "TRACE-CONTRADICTION")):
    d = json.loads((P / (name + ".json")).read_text()); trace = [json.loads(x) for x in (P / (tr + ".jsonl")).read_text().splitlines()]
    W, C = d["grant"]["W"], d["grant"]["C"]
    for g in ((W, C), (W - 1, C), (W, C - 1), (W - 1, C - 1), (W, None), (None, C), (0, C)):
        for obs in ("ordinary", "linked-exact"):
            x = dict(d, grant={k: v for k, v in zip("WC", g) if v is not None})
            code, out, err = run(exe, x, obs)
            if code: print(name, g, obs, "exit", code, err.strip()[:200]); continue
            ev, last = events(out)
            if last["kind"] == "pre-entry": print(name, g, obs, json.dumps(last["report"])[:200]); continue
            p = last["projection"]; e = ev[-1]
            print(name, g, obs, "->", p.get("result", p.get("stop")), "| events", len(ev), "paid", e["committed_pair"], "last", e["definition"] + "." + e["occurrence"], e["event"], "deficits", e["deficits"], "bytes", len(out))
            if g == (W, C) and obs == "ordinary":
                print("   records against the author's trace:", same(ev, trace))
                bad = [dict(t) for t in trace]; bad[200]["debit"] = [bad[200]["debit"][0] + 1, bad[200]["debit"][1]]
                print("   plant (one debit of the trace changed):", same(ev, bad))
    # plant in the program: one wrong value in the matrix must change the answer
    y = json.loads(json.dumps(d)); lab = y["admissions"]["H0"]; f = y["pool"][lab][1]
    y["pool"][lab][1] = f[:2] + [f[2], y["pool"][f[2]][1][0], f[4]]; y["grant"] = {"W": 10**6, "C": 10**6}   # right side replaced by first matrix row
    code, out, err = run(exe, y); print(name, "plant (b := first row of A):", events(out)[1]["projection"].get("result") if not code else err.strip()[:200])
