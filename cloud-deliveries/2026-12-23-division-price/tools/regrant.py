"""Keeps what a start is for when a price changes: a start that pays to the last unit, or misses it by a little, still does.
Works on what the second writer says of both prices."""
import copy, json, sys
import writer as W
CH = lambda v: dict(W.CHOICES, variant=v)
def write(t, o, v): return W.write(t, o, CH(v))
SEEN = {"mul.natural", "divmod.funded"}
def ending(t, v):
    code, text, fs = write(t, "ordinary", v); L = [json.loads(x) for x in text.splitlines()]
    if code or not L or "projection" not in L[-1]: return code, None, fs, L
    last = [l for l in L if l["kind"] == "private-event"][-1]
    return code, (len(L), last["site"], last["visit"], last["phase"], json.dumps(L[-1]["projection"].get("stop"))), fs, L
def costs(fs): return [(f["row"], f["w"], f["hook"]) for f in fs]
def fit(t, v):
    code, was, fs, L = ending(t, "draft")
    if code or was is None or not any(f["row"] in SEEN for f in fs): return t
    d = json.loads(t); W0 = d["grant"]["W"]
    last = [l for l in L if l["kind"] == "private-event"][-1]
    left = last["balances_before"][0] if last["phase"] in ("WorkCheck", "PairCheck") else last["settled"][0]
    need = next((f["w"] for f in reversed(fs) if f["w"] is not None), 0) if last["phase"] in ("WorkCheck", "PairCheck") else 0
    spare = left-need
    big = json.loads(t); big["grant"] = {"W": 10**30, "C": 10**30}; big = json.dumps(big, ensure_ascii=False)
    n = len([f for f in fs if f["row"] in SEEN and f["w"] is not None and f["hook"] != "before-quote"])
    pick = lambda v: [f["w"] for f in write(big, "ordinary", v)[2] if f["row"] in SEEN and f["hook"] != "before-quote"][:n]
    delta = sum(pick("draft"))-sum(pick(v))
    same = ending(t, v)[1] == was
    if -60 <= spare < 500 and delta or not same:
        d["grant"]["W"] = W0-delta if W0-delta >= 0 else W0
    n = json.dumps(d, ensure_ascii=False, sort_keys=True, separators=(",", ":")) if d["grant"]["W"] != W0 else t
    now = ending(n, v)[1]
    if now != was:
        if same: return t
        raise SystemExit(("another ending", d["start"], was, now, W0, d["grant"]["W"]))
    return n
def price(op, x, y, v):
    d = {"batch": "E4", "start": "p", "context": {"admission": "A", "admission_map": "M", "build": "B", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a4-pair"}, "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"},
         "pool": {"x": x, "y": y} if x != y else {"x": x}, "admissions": {"h": "x"}, "offered": ["h"], "builtin_pool": [], "grant": {"W": 10**12, "C": 10**9}, "declarations": [],
         "program": {"entry": "d", "definitions": {"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["prim", op, ["a", "b"]], "a": ["literal", "x"], "b": ["literal", "y" if x != y else "x"]}}}}, "selection": ["d", "r", 1]}
    return next(json.loads(l)["event_debit"][0] for l in write(json.dumps(d), "ordinary", v)[1].splitlines() if json.loads(l).get("event") == op)
