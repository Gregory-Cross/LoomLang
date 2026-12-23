"""compare.py IMAGE scope|last FROM TO [--ops a,b,..] [--jobs n] : own/own.py against an evaluator image on drawn programs.
Compared at EVERY event, not only at the end: site, visit, price, every formed name, the balances left, the order of the
phases, all six numbers of the LiveCheck; at a refusal or stop its axis, phase, holds reached and released, deficits and the
line `unreached`; then the ending with its value, and largest_alive. Then it counts what really ran."""
import json, random, subprocess, sys, os
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
H = Path(__file__).resolve().parent; sys.dont_write_bytecode = True
sys.path[:0] = [str(H), str(H.parent / "own")]
import own, draw
if "--ops" in sys.argv: import seven
W0, C0 = 1500, 4000

def text(v):
    if isinstance(v, int): return str(v)
    if isinstance(v, list): return "⟨" + ",".join(map(text, v)) + "⟩"
    (k, x), = v.items(); return "%s(%s)" % (k, text(x))
def call(image, doc, observer="ordinary"):
    b = json.dumps(doc).encode()
    p = subprocess.run([image, "E3/S", observer, "program-stdin", str(len(b))], input=b, capture_output=True, timeout=60)
    return p.returncode, p.stdout, p.stderr
SHORT = ("add", "sub")
ran = Counter(); OPN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
def seen(image, doc):
    code, out, err = call(image, doc)
    if code: return {"error": err.decode()[:300]}
    rows = [json.loads(l) for l in out.splitlines()]
    if rows[-1]["kind"] == "pre-entry": return {"events": [], "end": ["pre-entry", rows[-1]["report"]["cause"]], "largest": 0}
    ev, end = [], None
    for x in rows:
        if x.get("transition") == "rule-selection" and x.get("selection") == "unreached": ev[-1]["unreached"] = x["phase"]
        if x["kind"] != "private-event": continue
        ph = [f["phase"] for f in x["fragments"]]
        live = [[f[a] for a in ("values", "rooms", "growth", "limit", "deficit", "affordable")] for f in x["fragments"] if f["phase"] == "LiveCheck"]
        done = "commit" in x["terminal"]; stop = x["terminal"].get("stop"); names = []
        if done:
            st, = [f for f in x["fragments"] if f["phase"] == "Stage"]
            names = sorted(st["formed"] if "formed" in st else [st["reference"][1]] + [q["reference"][1] for q in st.get("natural_stages", [])]) if x["requested"][1] else []
            assert "interned" not in json.dumps(st)
        e = {"site": [x["definition"], x["occurrence"]], "visit": x["visit"], "price": x["requested"], "formed": names, "live": live, "phases": ph}
        if done and x["requested"][1]: ran[x["event"] + (" with parts" if "natural_stages" in st else "")] += 1
        elif done and x["event"] in OPN: ran[x["event"] + " of a wrong kind"] += 1
        if done:
            e["left"] = x["settled"]; f = [f for f in x["fragments"] if f["phase"] == "Stage"][0]; num = lambda q: q[1] if isinstance(q, list) and q[0] == "formed" else None
            if "reference" in f: e["is"] = [num(f["reference"]), [num(q) for q in f.get("slots", [])] if x["requested"][1] else None]
            g = x["start_context"]["grant"]; assert g == doc["grant"]
        if stop:
            if stop["phase"] == "HostStop": e["stop"] = stop["after"]
            else: e["stop"] = [stop["axis"], stop["phase"], x["phase"], x["deficits"], x["holds_reached"], x["holds_released"]]
        ev.append(e)
    p = rows[-1]["projection"]
    end = ["returned", str(p["result"])] if "result" in p else ["unmatched", p["failure"]["payload"]["definition"], p["failure"]["payload"]["arguments"]] if "failure" in p else ["stopped", p["stop"]]
    return {"events": ev, "end": end, "largest": rows[-1]["largest_alive"]}
PAIR = {"tuple", "case", "compare", "length"}
def mine(doc, rule):
    m = own.run(doc, rule)
    if m["end"][0] == "missing-required-grant": return {"events": [], "end": ["pre-entry", "missing-required-grant"], "largest": 0}, m["stats"]
    ev = []; defs = doc["program"]["definitions"]
    for x in m["events"]:
        k = x["kind"]; w, c = x["price"]; e = {"site": x["site"], "visit": x["visit"], "price": [w, c], "formed": x["formed"], "live": [x["live"]] if x["live"] else []}
        sized = x["sized"] if x["sized"] is not None else k in own.SIZED and c > 0; pair = not sized and k not in ("entry", "local", "literal", "call", "jump")
        e["phases"] = P = ["Quote"]; r = x.get("end"); checks = (["WorkCheck", "WorkHold"] if sized == "far" else ["WorkCheck", "WorkHold", "SizePass"] if sized else ["PairCheck"] if pair else ["WorkCheck"])
        live = ["LiveCheck"] if x["live"] else []; axis = r[1] if r and r[0] == "refused" else None; stop = r[1] if r and r[0] == "stop" else None
        if stop == "before-quote": e["phases"] = None
        elif axis == "work": P += checks[:1]
        elif axis == "construction": P += checks
        elif axis == "live": P += checks + live + (["Release"] if sized else [])
        else: P += checks + live + ["FullHold"] + (["HostStop", "Release"] if stop == "hold" else ["Stage", "Commit"])
        if "left" in x: e["left"] = x["left"]
        if "is" in x: e["is"] = x["is"]
        if stop: e["stop"] = stop
        if axis == "live":
            h = [[w, 0]] if sized else []; e["stop"] = ["live", "LiveCheck", "LiveCheck", [0, 0], h, h]
        elif axis: e["stop"] = [axis]
        if axis and k in ("call", "jump") and "rules" in defs[defs[x["site"][0]]["sites"][x["site"][1]][1]]:
            e["unreached"] = "LiveCheck" if axis == "live" else "WorkCheck"
        ev.append(e)
    z = m["end"]
    end = ["returned", text(z[1])] if z[0] == "returned" else ["unmatched", z[1], [text(v) for v in z[2]]] if z[0] == "unmatched" else ["stopped", {"axis": z[1]} if z[0] == "refused" else None]
    return {"events": ev, "end": end, "largest": m["largest"]}, m["stats"]
def level(a, b):
    """Parts of edition 3 that own.py does not claim: the price shown when W refuses add or sub, phases of a work or construction refusal."""
    for x, y in zip(a["events"], b["events"]):
        if not x["live"] and not y["live"]: x["phases"] = y["phases"] = None        # the order of phases is claimed for checked events only
        if y["phases"] is None: y["phases"] = x["phases"]; y["price"] = x["price"]
        if len(y.get("stop", "")) == 1 and isinstance(y["stop"], list): x["stop"] = x["stop"][:1]; y["phases"] = x["phases"]; y["price"] = x["price"]
    if b["end"][0] == "stopped" and b["end"][1] is None: b["end"] = a["end"] = [a["end"][0]]
    if a["end"][0] == "unmatched": a["end"][2] = [str(v) if not isinstance(v, str) else v for v in a["end"][2]]
def one(q):
    image, rule, seed, ops = q; n = Counter(); ran.clear(); bad = []; prog = draw.draw(seed, ops); r = random.Random(seed)
    def both(g, sch=None):
        doc = draw.document(prog, g, sch)
        try: a = seen(image, doc)
        except Exception as x: bad.append([seed, g, sch, "record can't be read: %r" % x]); return None
        if "error" in a: n["ERROR"] += 1; bad.append([seed, g, sch, a["error"]]); return None
        b, st = mine(doc, rule); level(a, b)
        a, b = json.loads(json.dumps([a, b]))
        if r.random() < .15:                                       # the other observer: the same lines but for the observer's own parts
            strip = lambda o: [{k: v for k, v in json.loads(l).items() if k not in ("observer", "private_projection_accesses", "projection")} for l in o.splitlines()]
            x, y = call(image, doc), call(image, doc, "linked-exact"); n["runs under both observers"] += 1
            if x[0] != y[0] or strip(x[1]) != strip(y[1]): bad.append([seed, g, sch, "observers differ"])
        n["runs"] += 1; n["events"] += len(a["events"]); n["live checks"] += sum(len(e["live"]) for e in a["events"])
        if a != b:
            i = next((i for i, (x, y) in enumerate(zip(a["events"], b["events"])) if x != y), None)
            bad.append([seed, g, sch, i, a["events"][i] if i is not None else [a["end"], a["largest"], len(a["events"])], b["events"][i] if i is not None else [b["end"], b["largest"], len(b["events"])]])
        last = a["events"][-1].get("stop") if a["events"] else None
        n["ending: " + (a["end"][0] if not last else "refused by " + last[0] + " at " + kind(prog, a["events"][-1]) if isinstance(last, list) else "stopped " + last)] += 1
        for k, v in st.items(): n["steps: " + k] += v; n["runs with: " + k] += 1
        n["runs with 3 jumps or more"] += st.get("jump", 0) >= 3
        n["runs with 3 waiting calls at once"] += any(st.get("call below %d" % i) for i in range(3, 10))
        return a
    a = both({"W": W0, "C": C0, "L": 10 ** 9}); n["programs"] += 1
    if a and a["events"]:
        N = a["largest"]; done = [e for e in a["events"] if "left" in e]; w, c = W0 - done[-1]["left"][0] if done else 0, C0 - done[-1]["left"][1] if done else 0
        both({"W": w, "C": c, "L": N}); full = {"W": W0, "C": C0}
        if N: both({**full, "L": N - 1})
        amounts = sorted({sum(e["live"][0][:3]) for e in done if e["live"]})   # refuse at different events, not only the first or the largest
        for m in r.sample(amounts, min(3, len(amounts))): both({**full, "L": m - 1})
        both({"W": r.randint(0, w), "C": c, "L": N}); both({"W": w, "C": r.randint(0, c), "L": N}); both({"W": r.randint(0, w), "C": r.randint(0, c), "L": r.randint(0, N)})
        for after in ("before-quote", "hold", "commit"):
            e = r.choice([e for e in done if e["live"]] if r.random() < .6 and any(e["live"] for e in done) else done); m = sum(e["live"][0][:3]) if e["live"] else N
            both({**full, "L": r.choice([N, m, max(0, m - 1)])}, {"selection": [*e["site"], e["visit"]], "after": after, "cause": "c"})
    if seed % 25 == 0: g = {"W": 9, "C": 9, "L": 9}; del g["WCL"[seed // 25 % 3]]; both(g)
    for k, v in ran.items(): n["formed by: " + k] += v
    return n, bad
def kind(prog, e):
    d, o = e["site"]; f = prog[3]["definitions"][d]["sites"].get(o, ["entry"]); return f[1] if f[0] == "prim" else f[0]
def main(argv):
    ops = tuple(argv[argv.index("--ops") + 1].split(",")) if "--ops" in argv else (); jobs = int(argv[argv.index("--jobs") + 1]) if "--jobs" in argv else 4
    image, rule, lo, hi = argv[0], argv[1], int(argv[2]), int(argv[3]); n, bad = Counter(), []
    with ProcessPoolExecutor(jobs) as p:
        for c, b in p.map(one, [(image, rule, s, ops) for s in range(lo, hi)], chunksize=4): n += c; bad += b
    print(rule, "seeds %d to %d" % (lo, hi - 1), "ops " + ",".join(ops) if ops else "", "· DIFFERENCES:", len(bad), "in", len({b[0] for b in bad}), "programs")
    for k, v in sorted(n.items()): print("  %-46s %d" % (k, v))
    kinds = Counter()
    for b in bad:
        k = str(b[3])[:90] if len(b) == 4 else "ending" if b[3] is None else ",".join(sorted(k for k in set(b[4]) | set(b[5]) if b[4].get(k) != b[5].get(k)))
        kinds[k] += 1
        if kinds[k] < 3: print("  !!", json.dumps(b, ensure_ascii=False)[:1500])
    if bad: print(kinds)
    return len(bad)
if __name__ == "__main__": sys.exit(bool(main(sys.argv[1:])))
