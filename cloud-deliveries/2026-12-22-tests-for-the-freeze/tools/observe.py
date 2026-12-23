"""One run of an evaluator or of a compiled program, and the short answer that a record gives.
Evaluator: a program with the command line of reference/ocaml (KEY OBSERVER program-stdin COUNT, the document on standard input)."""
import hashlib, json, subprocess
OBSERVERS = ("ordinary", "linked-exact")
def key(raw):
    try: d = json.loads(raw); return "%s/%s" % (d["batch"], d["start"])
    except Exception: return "x/x"
def evaluator(program, raw, observer, timeout=20):
    p = subprocess.run([program, key(raw), observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace").strip()
def digest(out): return hashlib.sha256(out).hexdigest()
def short(code, out, err):
    """ending, result, W, C, paid events, events: what the records say. A refusal has no records."""
    if code or not out:
        several = err.partition(" pre-entry faults")[0].rpartition(" ")[2] if "pre-entry faults" in err else None
        return dict(ending="%s grounds" % several if several else "analysis as operand" if "analysis" in err and "operand" in err else "document error" if code == 2 else "exit %d" % code, message=err)
    rs = [json.loads(l) for l in out.splitlines()]
    if rs[-1]["kind"] == "pre-entry":
        r = rs[-1]["report"]; return dict(ending="report", result={k: v for k, v in r.items() if k not in ("detail", "phase", "subject")}, lines=len(rs))
    ev, p = [r for r in rs if r["kind"] == "private-event"], rs[-1].get("projection", {}); stop = p.get("stop", {})
    a = dict(ending="return" if "result" in p else "failure" if "failure" in p else "cut " + stop["axis"] if "axis" in stop else "stop",
             result=p.get("result", p["failure"]["payload"] if "failure" in p else stop.get("cause")), W=ev[-1]["committed_pair"][0], C=ev[-1]["committed_pair"][1],
             paid=sum("commit" in r["terminal"] for r in ev), events=len(ev), lines=len(rs))
    if a["ending"] == "stop": a["ending"] += " " + ev[-1]["terminal"]["stop"]["after"]
    if a["ending"] == "failure": a["result"] = [a["result"]["definition"], a["result"]["arguments"]]
    if "selected_debit" in p: a.update(selected=p["selected_debit"], available=p["available"])
    return a
