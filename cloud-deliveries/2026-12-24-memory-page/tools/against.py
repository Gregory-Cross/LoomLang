"""Run a start in an evaluator and compare its record with alive.py.

With a4-live: each event, each LiveCheck, largest_alive, what is paid, and the end with its list.
With an older profile: each event, what is paid and the end, which tests the interpreter in alive.py.
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alive import Run


def record(evaluator, doc, observer="ordinary", timeout=50):
    data = json.dumps(doc, ensure_ascii=False, separators=(",", ":")).encode()
    p = subprocess.run([evaluator, doc["batch"] + "/" + doc["start"], observer, "program-stdin", str(len(data))],
                       input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=timeout)
    return p.returncode, [json.loads(x) for x in p.stdout.splitlines()], p.stderr.decode(errors="replace")


def text(blocks, at, top=True):
    done = []
    for b in blocks[:at + 1]:
        done.append(str(b[1]) if b[0] == "natural" else "⟨" + ",".join(done[k] for k in b[1]) + "⟩" if b[0] == "tuple"
                    else f"{b[1]}.{b[3]}({done[b[4]]})")
    return blocks[at][1] if blocks[at][0] == "natural" else done[at]


SIZED = ("add", "sub", "mul", "divmod", "shl", "shr", "and", "or", "xor")


def form(rows, r, run):
    """What A-d and A-e.2 say of the phases of the last event, and of a refusal by L."""
    names = [f["phase"] for f in r["fragments"]]
    if "LiveCheck" in names:
        k = names.index("LiveCheck")
        if names[k - 1] not in ("PairCheck", "WorkCheck", "SizePass", "WorkHold"): return f"LiveCheck after {names[k - 1]}"
        if names[k + 1:k + 2] not in ([], ["FullHold"], ["Release"]): return f"after LiveCheck {names[k + 1:]}"
    if run.end.get("stop", {}).get("axis") != "live": return None
    held = "WorkHold" in names
    stop = r["terminal"]["stop"]
    if (r["phase"], stop["phase"], stop["axis"], r["deficits"], r["event_debit"]) != ("LiveCheck", "LiveCheck", "live", [0, 0], [0, 0]): return "members"
    if None in r["requested"] or len(r["requested"]) != 2: return "requested"
    if names[-1] != ("Release" if held else "LiveCheck"): return f"phases {names}"
    if held and r["event"] not in SIZED: return "a work hold"
    want = [[r["requested"][0], 0]] if held else []
    if r["holds_reached"] != want or r["holds_released"] != want or r["outstanding"] != [0, 0]: return "holds"
    after = rows[rows.index(r) + 1]
    rules = r["event"] == "call" and "rules" in run.defs[r["source"]["target"]]
    unreached = after.get("transition") == "rule-selection" and (after["selection"], after["phase"]) == ("unreached", "LiveCheck")
    return None if rules == unreached else "the line of the rule selection"


def differs(doc, rows, run):
    """None, or the first thing in which the record and my own run differ."""
    live = doc["context"]["descriptors"]["profile"] == "a4-live"
    events = [r for r in rows if r["kind"] == "private-event"]
    if len(events) != len(run.events): return f"{len(events)} events in the record, {len(run.events)} in mine"
    for k, (r, e) in enumerate(zip(events, run.events)):
        where = f"event {k + 1} at {e['site']} visit {e['visit']}: "
        site = r["site"]
        if (site, r["visit"]) != (e["site"], e["visit"]): return where + f"the record is at {site} visit {r['visit']}"
        if r["debit_attempted"] != e["paid"]: return where + f"paid {r['debit_attempted']} against {e['paid']}"
        if live:
            found = [{m: f[m] for m in f if m != "phase"} for f in r["fragments"] if f["phase"] == "LiveCheck"]
            want = []
            if e["check"]:
                c = e["check"]
                want = [{**c, "limit": run.L, "deficit": max(0, c["values"] + c["calls"] + c["growth"] - run.L)}]
            if found != want: return where + f"LiveCheck {found} against {want}"
    if live:
        wrong = form(rows, events[-1], run)
        if wrong: return "form of a refusal or a stop: " + wrong
    if (events[-1]["committed_pair"] if events else [0, 0]) != run.paid: return f"paid {events[-1]['committed_pair']} against {run.paid}"
    last = rows[-1]
    if live and last.get("largest_alive") != run.largest: return f"largest_alive {last.get('largest_alive')} against {run.largest}"
    p, end = last["projection"], run.end
    if "stop" in end:
        if {k: v for k, v in p.get("stop", {}).items() if k in ("axis", "cause")} != end["stop"]: return f"end {p} against {end}"
        if live and "blocks" in p: return "a stop with blocks"
        return None
    if live:
        if p.get("blocks") != end["blocks"]: return f"blocks {p.get('blocks')} against {end['blocks']}"
        if "result" in end: return None if p.get("result") == end["result"] else f"result {p.get('result')} against {end['result']}"
        got = p["failure"]["payload"]
        got = {"arguments": got["arguments"], "definition": got["definition"]}
        return None if got == end["failure"] else f"failure {got} against {end['failure']}"
    if "result" in end:
        t = text(end["blocks"], end["result"])
        return None if p.get("result") == t else f"result {str(p.get('result'))[:200]} against {str(t)[:200]}"
    f = p.get("failure", {}).get("payload", {})
    t = [text(end["blocks"], a) for a in end["failure"]["arguments"]]
    return None if f.get("arguments") == t and f.get("definition") == end["failure"]["definition"] else f"failure {f} against {t}"


if __name__ == "__main__":                 # against.py EVALUATOR FILES... : starts one for each file or line
    from collections import Counter
    from concurrent.futures import ThreadPoolExecutor
    evaluator, docs = sys.argv[1], []
    for f in sys.argv[2:]:
        for line in ([open(f, encoding="utf-8", errors="replace").read()] if f.endswith(".json") else open(f, encoding="utf-8")):
            try: docs.append((f, json.loads(line)))
            except ValueError: pass
    def one(item):
        f, doc = item
        try: code, rows, said = record(evaluator, doc)
        except (KeyError, TypeError, subprocess.TimeoutExpired) as e: return "not run: " + type(e).__name__, None
        if code or not rows: return f"exit {code}, nothing to compare", None
        if rows[-1]["kind"] == "pre-entry": return "report before the run", None
        try: d = differs(doc, rows, Run(doc).run())
        except Exception as e: d = "mine broke off: " + repr(e)
        return ("equal, ends with " + next(k for k in ("result", "failure", "stop") if k in rows[-1]["projection"]) if not d else "DIFFERENT"), d and f"{os.path.basename(f)} {doc.get('start')}: {d}"
    with ThreadPoolExecutor(4) as pool: out = list(pool.map(one, docs))
    for o in [o[1] for o in out if o[1]][:12]: print(o)
    for k, n in Counter(o[0] for o in out).most_common(): print(f"{n:6} {k}")
