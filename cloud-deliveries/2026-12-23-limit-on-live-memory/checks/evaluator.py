"""Runs a built reference evaluator and cuts its record down to what second.py says."""
import json, subprocess

FORMS = {"add", "sub", "compare", "length", "tuple", "case"}


def run(program, document, observer="ordinary"):
    raw = json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode()
    p = subprocess.run([program, f'{document["batch"]}/{document["start"]}', observer, "program-stdin", str(len(raw))],
                       input=raw, capture_output=True, timeout=120)
    return p.returncode, p.stdout, p.stderr.decode()


def live(event):
    for f in event["fragments"]:
        if f["phase"] == "LiveCheck":
            v, r, g, limit = f["values"], f["rooms"], f["growth"], f["limit"]
            assert f["deficit"] == max(0, v + r + g - limit) and f["affordable"] == (f["deficit"] == 0), f
            return [v, r, g]


def cut(code, out, err):
    if code:
        return {"error": True, "message": err.strip()}
    lines = [json.loads(l) for l in out.splitlines()]
    if lines[-1]["kind"] == "pre-entry":
        return {"report": lines[-1]["report"]["cause"]}
    events, end = [], None
    for e in lines:
        if e["kind"] != "private-event":
            continue
        t = e["terminal"]
        if "commit" in t:
            stage = next(f for f in e["fragments"] if f["phase"] == "Stage")
            name = stage.get("reference") if e["event"] in FORMS else None
            wrong = stage.get("route") in ("wrong-kind",) or (e.get("primitive") or {}).get("route") == "wrong-kind"
            assert "interned" not in stage
            events.append([e["site"], e["visit"], e["event"], e["event_debit"],
                           name[1] if name and name[0] == "formed" and not wrong and e["event_debit"][1] else None, live(e)])
        if "stop" in t:
            s = t["stop"]
            if s["phase"] == "HostStop":
                end = {"kind": "interrupted", "after": s["after"], "cause": s["cause"], "site": s["site"], "visit": s["visit"]}
            else:
                end = {"kind": "refused", "axis": s["axis"], "site": s["site"], "visit": s["visit"], "live": live(e) if s["axis"] == "live" else None}
    last = lines[-1]
    shown = last["projection"]
    if "result" in shown:
        end = {"kind": "return", "result": str(shown["result"])}
    elif "failure" in shown:
        p = shown["failure"]["payload"]
        end = {"kind": "failure", "definition": p["definition"], "arguments": [str(a) for a in p["arguments"]]}
    return {"end": end, "events": events, "largest": last["largest_alive"]}


def form(document, code, out):
    """What L-e says of the record itself, beside the numbers that `cut` keeps. Returns the breaches."""
    if code:
        return []
    lines, bad = [json.loads(l) for l in out.splitlines()], []
    say = lambda ok, what: ok or bad.append(what)
    if lines[-1]["kind"] == "pre-entry":
        say(len(lines) == 1 and lines[0]["report"]["locus"] == {"export": "b", "kind": "export"} and lines[0]["report"]["category"] == "configuration", "report")
        return bad
    k = 0
    for n, e in enumerate(lines):
        if "start_context" in e: say(e["start_context"]["grant"] == document["grant"], "grant in the context")
        if e["kind"] != "private-event": continue
        phases = [f["phase"] for f in e["fragments"]]
        t, kind = e["terminal"], e["event"]
        stop = t.get("stop", {})
        sized = "WorkHold" in phases
        say(phases.count("LiveCheck") <= 1 and '"interned"' not in json.dumps(e["fragments"]), "one LiveCheck, no interned")
        if "LiveCheck" in phases:
            at, f = phases.index("LiveCheck"), next(f for f in e["fragments"] if f["phase"] == "LiveCheck")
            say(set(f) == {"affordable", "deficit", "growth", "limit", "phase", "rooms", "values"} and f["limit"] == document["grant"]["L"], "members")
            say(phases[at - 1] == ("SizePass" if sized else "WorkCheck" if kind in ("entry", "call") else "PairCheck"), "place of the LiveCheck")
            say(phases[at + 1:at + 2] == (["FullHold"] if f["affordable"] else ["Release"] if sized else []), "what follows the LiveCheck")
            say(f["affordable"] == (stop.get("axis") != "live"), "refusal and check")
        elif "FullHold" in phases:
            say(not e["requested"][1] and (kind not in FORMS or "tuple" != kind), "a formation without LiveCheck")
        if "commit" in t and kind in FORMS and e["requested"][1]:
            k += 1
            name = next(f for f in e["fragments"] if f["phase"] == "Stage")["reference"]
            say(name == ["formed", k], "the k-th formation is value k")
        if stop.get("axis") == "live":
            held = [[e["requested"][0], 0]] if sized else []
            say(e["phase"] == stop["phase"] == "LiveCheck" and e["deficits"] == [0, 0] and None not in e["requested"] and e["event_debit"] == [0, 0]
                and e["settled"] == e["balances_before"] and e["holds_reached"] == held == e["holds_released"], "refusal by L")
            rules = kind == "call" and "rules" in document["program"]["definitions"][e["source"]["target"]]
            say(not rules or (lines[n + 1].get("transition"), lines[n + 1].get("selection"), lines[n + 1].get("phase")) == ("rule-selection", "unreached", "LiveCheck"), "unreached line")
            say(lines[-1]["projection"]["stop"] == {"axis": "live"}, "projection")
    return bad
