"""Runs starts of edition 4 under a5-live and holds them against edition 4 itself. Standard library, four at once.
usage: trial.py EVAL4 EVAL5 OUT.jsonl STARTS...     (a .jsonl has one start a line, a .json is one start)
For each start that edition 4 lets reach its entry: L = 10^12, then M = largest_alive, M-1, M//2.
 A  with the LiveChecks, largest_alive, L and the profile's name taken out, the record is edition 4's, byte for byte, both observers
 B, C  L = M gives the run of L = 10^12 again; M-1 and M//2 end for room, and what stands before the refused event is the beginning of the full run;
    the line of the refused event is the one that PAGE.md E5-e gives, made from the full run's line of the same event
OUT gets every start with what the evaluator counted, for compare.py."""
import json, subprocess, sys, collections
from concurrent.futures import ProcessPoolExecutor
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
dump = lambda x: json.dumps(x, separators=(",", ":"), sort_keys=True, ensure_ascii=False)
def run(ev, d, observer="ordinary"):
    raw = (dump(d) + "\n").encode()
    p = subprocess.run([ev, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(raw))], input=raw, capture_output=True)
    return p.returncode, [json.loads(l) for l in p.stdout.splitlines()], p.stderr.decode(errors="replace")
def five(d, L):
    d = json.loads(json.dumps(d)); d["context"]["descriptors"]["profile"] = "a5-live"; d["grant"]["L"] = L; return d
def four(d): d = json.loads(json.dumps(d)); d["context"]["descriptors"]["profile"] = "a4-pair"; return d
def strip(rows, keep_live=False):
    out = []
    for r in json.loads(json.dumps(rows)):
        def names(x):
            if isinstance(x, dict): return {k: ("a4-pair" if v == "a5-live" and k in ("profile",) else names(v)) for k, v in x.items()}
            return [names(y) for y in x] if isinstance(x, list) else x
        r = names(r)
        if "fragments" in r:
            if keep_live: [f.update(limit=0, deficit=0) for f in r["fragments"] if f["phase"] == "LiveCheck"]
            else: r["fragments"] = [f for f in r["fragments"] if f["phase"] != "LiveCheck"]
        if not keep_live: r.pop("largest_alive", None)
        if "start_context" in r: r["start_context"]["grant"].pop("L", None)
        out.append(dump(r))
    return out
def refused(full, L):
    """The line of a refusal for room, from the line of the same event where L is enough (E5-d, E5-e)."""
    f = json.loads(json.dumps(full)); g = f["fragments"]; k = next(i for i, x in enumerate(g) if x["phase"] == "LiveCheck"); g = g[:k + 1]; c = g[k]
    c.update(limit=L, affordable=False, deficit=c["values"] + c["calls"] + c["names"] + c["growth"] - L)
    w = f["requested"][0]; held = any(x["phase"] == "WorkHold" for x in g); paid = [a - b for a, b in zip(f["initial"], f["balances_before"])]
    if held: g.append({"phase": "Release", "pair": [w, 0]})
    f.update(attempted_debit=None, committed_pair=paid, committed_prefix_after=f["committed_prefix_before"], debit_attempted=False, deficits=[0, 0], event_debit=[0, 0],
             fragments=g, holds_consumed=[], holds_reached=[[w, 0]] if held else [], holds_released=[[w, 0]] if held else [], phase="LiveCheck", settled=f["balances_before"])
    f["terminal"] = {"stop": {"axis": "live", "definition": f["definition"], "limiting_scope": "serial-root", "occurrence": f["occurrence"], "phase": "LiveCheck", "site": f["site"], "visit": f["visit"]}}
    f["start_context"]["grant"]["L"] = L
    if "primitive" in f: f["primitive"] = {"position_check": "unreached", "result_source": "unreached", "route": "unreached"}
    return f
OPEN = ("latest_debit", "outstanding")          # what the event before left; E4's own rule, seen in A
def summary(rows):
    ev = [r for r in rows if r.get("kind") == "private-event"]; last = rows[-1]["projection"]
    c = [[r["site"], f["values"], f["calls"], f["names"], f["growth"], f["affordable"]] for r in ev for f in r["fragments"] if f["phase"] == "LiveCheck"]
    end = "result" if "result" in last else "failure" if "failure" in last else last["stop"].get("axis") or "interrupted"
    return dict(end=end, largest=rows[-1]["largest_alive"], checks=c, paid=ev[-1]["committed_pair"] if ev else [0, 0], events=ev[-1]["committed_prefix_after"] if ev else 0)
LINES = collections.Counter()
def one(job):
    LINES.clear()
    e4, e5, name, d = job; faults = []; got = []
    c, r4, _ = run(e4, four(d))
    if c or not r4 or "projection" not in r4[-1]:
        c5, r5, _ = run(e5, five(d, 10**12))
        return name, "no entry", [] if c5 == c and strip(r5) == [dump(r) for r in r4] else ["another answer before the entry"], []
    for obs in ("ordinary", "linked-exact"):
        b = r4 if obs == "ordinary" else run(e4, four(d), obs)[1]
        c5, r5, err = run(e5, five(d, 10**12), obs)
        if c5 or strip(r5) != [dump(r) for r in b]: faults.append(f"A {obs} {err[:100]}")
        if obs == "ordinary": full = r5
    if faults and (not full or "projection" not in full[-1]): return name, "broke", faults, []
    s = summary(full); M = s["largest"]; got.append((five(d, 10**12), s))
    for L in sorted({M, max(M - 1, 0), M // 2}, reverse=True):
        c, r, err = run(e5, five(d, L)); t = summary(r); got.append((five(d, L), t))
        if L >= M:
            if strip(r, True) != strip(full, True): faults.append(f"B at {L}")
        else:
            k = next(i for i, x in enumerate(r) if any(f["phase"] == "LiveCheck" and not f["affordable"] for f in x.get("fragments", [])))
            if t["end"] != "live" or strip(r[:k], True) != strip(full[:k], True): faults.append(f"B below, at {L}")
            want = refused(full[k], L); odd = sorted(m for m in set(want) | set(r[k]) if m not in OPEN and want.get(m) != r[k].get(m))
            after = [x for x in r[k + 1:-1] if x.get("transition") == "rule-selection"]; ruled = full[k]["event"] == "call" and "rules" in d["program"]["definitions"][full[k]["source"]["target"]]
            if odd: faults.append(f"C at {L}: {odd}")
            if len(after) != ruled or after and (after[0]["selection"], after[0]["phase"]) != ("unreached", "LiveCheck") or r[-1]["projection"]["stop"] != {"axis": "live"}: faults.append(f"C after, at {L}")
            LINES[full[k]["event"]] += 1
    return name, s["end"], faults, [dict(lines=dict(LINES) if a["grant"]["L"] == 10**12 else {}, name=name, start=a, got=b) for a, b in got]
if __name__ == "__main__":
    e4, e5, out = sys.argv[1:4]; jobs = []; unread = 0
    for f in sys.argv[4:]:
        if f.endswith(".jsonl"):
            for l in open(f, "rb"):
                try: jobs.append(json.loads(l))
                except (ValueError, RecursionError): unread += 1       # a document error by design
        else: jobs.append(json.load(open(f, encoding="utf-8")))
    def usable(d):
        try: return isinstance(d["grant"], dict) and "L" not in d["grant"] and d["context"]["descriptors"]["profile"] in ("a3a-pair", "a3b-pair", "a4-pair") and isinstance(d["batch"], str) and isinstance(d["start"], str)
        except (KeyError, TypeError): return False
    left = len(jobs); jobs = [(e4, e5, d["start"], d) for d in jobs if usable(d)]; left += unread - len(jobs)
    n = collections.Counter(); bad = 0; runs = checks = 0; lines = collections.Counter()
    with ProcessPoolExecutor(4) as ex, open(out, "w", encoding="utf-8") as o:
        for name, end, faults, got in ex.map(one, jobs, chunksize=4):
            n[end] += 1; bad += bool(faults); runs += len(got); checks += sum(len(g["got"]["checks"]) for g in got)
            if faults: print("FAULT", name, faults)
            for g in got: lines.update(g.pop("lines"))
            for g in got: o.write(json.dumps(g, separators=(",", ":")) + "\n")
    print(f"{len(jobs)} starts ({left} left out: no document that this script can change), {runs} runs kept, {checks} checks, {bad} starts with a fault; ends at L = 10^12:", dict(sorted(n.items())))
    print("refused lines held against the page, by event:", dict(sorted(lines.items())))
    sys.exit(bad > 0)
