"""Runs one start on an evaluator image and reads its record. Used by all checks here."""
import json, subprocess

CHOICES = {"option": 2, "order": 3, "truth": 2}


def start(pool, input_, definitions, grant, declarations=(), schedule=None, profile="a4-live", entry="main"):
    """A complete start document. The pool gets the empty tuple and none, each value once."""
    pool = dict(pool)
    def label(name, content):
        for k, v in pool.items():
            if v == content and type(v) is type(content): return k
        assert name not in pool
        pool[name] = content
        return name
    e = label("empty", ["tuple", []]); none = label("none", ["case", "option", 2, 0, e])
    return {"admissions": {"h": input_}, "batch": "E3", "builtin_pool": [e, none], "declarations": [list(d) for d in declarations],
            "grant": grant, "offered": ["h"], "pool": pool, "selection": [entry, "entry", 1], "start": "S",
            "context": {"admission": "A0", "admission_map": "M", "build": "B0", "export": "b", "program": "P", "scope": "serial-root",
                        "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
                        "schedule": schedule or "no-external-interruption"},
            "program": {"definitions": definitions, "entry": entry}}


def raw(image, doc, observer="ordinary", timeout=20):
    data = json.dumps(doc, separators=(",", ":"), ensure_ascii=False).encode()
    p = subprocess.run([image, "E3/S", observer, "program-stdin", str(len(data))], input=data, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr.decode(errors="replace")


def read(code, out, err):
    """What both evaluators must agree on: events with price, formed name and check, the ending, the largest amount."""
    if code: return {"end": ["error"], "message": err.strip()}
    lines = [json.loads(l) for l in out.splitlines()]
    if lines[-1]["kind"] == "pre-entry":
        return {"end": ["report"], "report": lines[-1]["report"]["cause"]}
    events, end = [], None
    for e in lines:
        if e["kind"] != "private-event": continue
        checks = [f for f in e["fragments"] if f["phase"] == "LiveCheck"]
        live = [[f["values"], f["rooms"], f["growth"], f["limit"], f["deficit"], f["affordable"]] for f in checks]
        assert len(live) < 2
        t = e["terminal"]
        if "commit" in t:
            name = None
            for f in e["fragments"]:
                if f["phase"] == "Stage" and e["event_debit"][1]: name = f["reference"]
            events.append([e["site"], e["visit"], e["event"], e["event_debit"], name, live[0] if live else None])
        if "stop" in t:
            s = t["stop"]
            end = ["interrupted", s["after"], s["cause"], s["site"], s["visit"]] if s["phase"] == "HostStop" else \
                  ["refused", s["axis"], s["site"], s["visit"], e["requested"], e["deficits"], live[0] if live else None]
            if s["phase"] == "HostStop" and s["after"] == "hold": end.append(live[0] if live else None)
    last = lines[-1]; shown = last["projection"]
    if "result" in shown: end = ["return", shown["result"]]
    elif "failure" in shown: end = ["failure", shown["failure"]["payload"]["definition"], shown["failure"]["payload"]["arguments"]]
    return {"end": end, "events": events, "largest": last.get("largest_alive")}


def run(image, doc, observer="ordinary"):
    return read(*raw(image, doc, observer))
