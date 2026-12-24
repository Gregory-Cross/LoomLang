#!/usr/bin/env python3
"""The formulas of the descriptor of edition 4 against what the evaluator really asks, pays and shows.
    python3 descriptor_paid.py DESCRIPTOR.json EVALUATOR STARTS.jsonl ... [--twin]
For each event of the seven, and for the digit ranges also add, sub and compare: work, R, T, p, gamma, construction, S and digit ranges from the descriptor's text
are held against the record. Operands are taken from the pool or from the values formed before. --twin changes one formula of each row; each has to be seen."""
import collections, json, subprocess, sys
sys.set_int_max_str_digits(0); args = [a for a in sys.argv[1:] if a != "--twin"]; D = json.load(open(args[0])); ev = args[1]
bits = lambda n: max(1, n.bit_length())
def val(t, e): return eval(t.replace("=", "==").replace(">==", ">=").replace("<==", "<=").replace("!==", "!=") if any(c in t for c in "=") else t, {"__builtins__": {}, "bits": bits, "max": max, "min": min}, e)
def lets(op, x, y):
    a, b = bits(x), bits(y); e = dict(a=a, b=b, x=x, y=y, m=max(a, b), l=0 if b == 1 else 2 ** (b - 1) if b < 4000 else None, u=2 ** b - 1 if b < 4000 else None, t=min(a, b) if op == "and" else max(a, b)); e["f"] = max(0, (x ^ y).bit_length() - 1); return e
def number(v, vals):
    return vals.get(json.dumps(v))
def expect(row, e, want, got): seen[row] += 1; want == got or bad.append((row, e, want, got))
def ranges(row, part, e, refs):
    r = D["digit_ranges"].get(row); r = r and r[part]
    return None if r is None else [dict(first=val(q["first"], e), last=val(q["last"], e), position=q["position"], reference=refs[q["position"] - 1], sweep=q["sweep"]) for q in r if "if" not in q or val(q["if"], e)]
def event(j, vals):
    ops = j["source"].get("operands", []); names = [o["reference"] for o in ops]; Q = next(f for f in j["fragments"] if f["phase"] == "Quote"); op = j["event"]
    if op not in ("mul", "divmod", "shl", "shr", "and", "or", "xor", "add", "sub", "compare"): return
    x, y = (number(n, vals) for n in names); h = [o["contribution"] for o in Q["operand_headers"]]
    if x is None or y is None:
        if op in ("add", "sub", "compare"): return
        if all(o["kind"] == "natural" for o in Q["operand_headers"]): seen["left out: a number whose value this script doesn't follow, such as a length"] += 1; return
        r = D["rows"][op + ".wrong-kind"]; w = val(r["work"].replace("h(x)", "hx").replace("h(y)", "hy"), dict(hx=h[0], hy=h[1])); expect(op + ".wrong-kind", names, [w, val(r["c"], {})], j["requested"]); return
    e = lets(op, x, y); row = op + ".natural"
    if op == "divmod": row = "divmod." + ("zero" if y == 0 else "short" if e["a"] < e["b"] else "funded")
    if op == "compare": row = "compare." + ("same" if e["a"] == e["b"] else "different") + "-width"
    phases = {f["phase"]: f for f in j["fragments"]}; P = Q.get("e4_price", {}); far = op == "shr" and e["b"] > bits(e["a"])
    if op not in ("add", "sub", "compare"):
        r = rows[row]; r = r if "R" in r else {**r, **next(c for c in r["cases"] if val(c["when"], e))} if "cases" in r else r
        if "R" not in P:
            seen["certified, no price"] += 1
        else:
            for k in ("R", "p", "T", "gamma"): e[k] = val(r[k], e) if k in r else None; k in P and expect(row + " " + k, (x, y), e[k], P[k])
            expect(row + " work", (x, y), val(r["work"], e), Q["requested"][0])
        c = val(r["c"], e) if {"SizePass", "ConstructionCheck", "Stage"} & set(phases) else None
        if c is not None: e["c"] = c; expect(row + " c", (x, y), c, j["requested"][1])
    if op in ("add", "sub") and "SizePass" in phases: e["c"] = phases["SizePass"]["construction"]
    if "SizePass" in phases: expect(row + " size ranges", (x, y), ranges(row, "size", e, names), phases["SizePass"]["digit_ranges"])
    if "Stage" in phases and row != "divmod.zero": st = phases["Stage"]; got = st["order_witness"]["digit_ranges"] if op == "compare" else st["digit_ranges"]; expect(row + " stage ranges", (x, y), ranges(row, "stage", e, names), got)
def main(show=True):
    global seen, bad; seen, bad = collections.Counter(), []
    for j, vals in EVENTS: event(j, vals)
    return bad
rows = D["rows"]; EVENTS = []
for f in args[2:]:
    for raw in open(f, "rb").read().split(b"\n")[:-1]:
        d = json.loads(raw); raw += b"\n"; q = subprocess.run([ev, d["batch"] + "/" + d["start"], "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True)
        if q.returncode or b'"pre-entry"' in q.stdout[:60]: continue
        vals = {}
        for k, v in d["pool"].items():
            n = v if type(v) is int else int(v[2][::-1], 2) if v[0] == "natural" else None
            if n is not None: vals[json.dumps(k)] = n
        vals[json.dumps(["canonical", "natural-zero"])] = 0
        for l in q.stdout.split(b"\n")[:-1]:
            j = json.loads(l)
            if j.get("kind") != "private-event": continue
            if j["event"] in ("add", "sub", "compare", "mul", "divmod", "shl", "shr", "and", "or", "xor") and j["fragments"]: EVENTS.append((j, dict(vals)))
            for f2 in j["fragments"]:
                if f2["phase"] == "Stage":
                    if "natural" in f2 and type(f2["natural"]) is int: vals[json.dumps(f2["reference"])] = f2["natural"]
                    for s in f2.get("natural_stages", []): vals[json.dumps(s["reference"])] = s["natural"]
bad = main(); print(len(EVENTS), "events,", sum(n for k, n in seen.items() if not k.startswith(("left out", "certified"))), "comparisons,", len(bad), "differ"); [print(b) for b in bad[:6]]
for k in sorted(seen): print("  %7d %s" % (seen[k], k))
if "--twin" in sys.argv:
    unseen = 0
    for row, r in D["rows"].items():
        for k in ("R", "T", "gamma", "c", "p"):
            for t in ([r] if "cases" not in r else r["cases"]) + ([r] if "cases" in r else []):
                if k not in t: continue
                old = t[k]; t[k] = "(%s)+1" % old; hit = bool(main()); t[k] = old
                if not hit: unseen += 1; print("not seen:", row, k)
    print("twins not seen:", unseen)
sys.exit(bool(bad))
