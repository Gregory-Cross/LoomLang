"""Evaluate the price strings, causes, stops, names, bounds and failure rules of E3's descriptor.json against evaluator runs.

usage: python3 -B runs.py REPOSITORY EVALUATOR FOLDER_OF_run_start.py [--plant]
Every expected number is computed from the strings of the descriptor; --plant changes the strings and must report misses."""
import collections, copy, itertools, json, re, subprocess, sys
from pathlib import Path
root, exe = Path(sys.argv[1]), sys.argv[2]; sys.path.insert(0, sys.argv[3])
from run_start import run
folder = root / "compiler/m2/editions/E3"; D = json.loads((folder / "descriptor.json").read_text(encoding="utf-8")); cases = json.loads((folder / "byte-cases.json").read_text(encoding="utf-8"))
bits = lambda n: max(1, n.bit_length()); tally = collections.Counter(); misses = []
def verify(kind, name, got, want):
    tally[kind] += 1
    if got != want: misses.append((kind, name, got, want))
def value(text, **v):
    text = re.sub(r"(\d)(?=[a-z(])", r"\1*", text.replace("−", "-")); return eval(text, dict(bits=bits, max=max, h=h, **v))
nat = lambda v: type(v) is int
h = lambda v: bits(v) if nat(v) else 1                       # a natural is an int, a tuple a tuple, a case ("case", name, count, j, payload)
case = lambda v: type(v) is tuple and len(v) > 0 and v[0] == "case"

def pool_of(values):
    """The catalogue with one label per content, and the label of each value."""
    pool, label = {}, {}
    def put(v):
        if v not in label:
            e = v if nat(v) else ["case", *v[1:4], put(v[4])] if case(v) else ["tuple", [put(x) for x in v]]
            label[v] = "v%d" % len(label); pool[label[v]] = e
        return label[v]
    for v in values: put(v)
    return pool, label
def start(node, values, W=None, C=None, offer=7, **more):
    """The entry's root n0 is `node` over literals n1, n2, ... of the values."""
    pool, label = pool_of([offer, *values])
    sites = {"n0": node, **{"n%d" % (i + 1): ["literal", label[v]] for i, v in enumerate(values)}}
    d = dict(batch="T", start="S", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P",
             schedule="no-external-interruption", scope="serial-root"), pool=pool, admissions=dict(h0=label[offer]), offered=["h0"], grant=dict(W=W, C=C),
             declarations=[["a", 3]], program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="n0", sites=sites))), selection=["d", "n0", 1], builtin_pool=[])
    d.update(more); return d
def row(op, vs):
    if op in ("add", "sub", "compare"):
        if not all(map(nat, vs)): return op + ".wrong-kind"
        return op + ".natural" if op != "compare" else "compare.same-width" if bits(vs[0]) == bits(vs[1]) else "compare.different-width"
    if op == "get":
        t, i = vs; return "get.wrong-kind" if nat(t) or case(t) or not nat(i) else "get.inside" if i < len(t) else "get.outside"
    if op == "length": return "length.wrong-kind" if nat(vs[0]) or case(vs[0]) else "length.tuple"
    return op + ".form"
def names(op, vs):
    v = dict(zip(("t", "i") if op == "get" else ("t",) if op == "length" else ("x", "y"), vs))
    if op == "tuple": v = dict(s=sum(map(h, vs)), j=len(vs))
    if op == "case": v = dict(v=vs[0])
    if op == "length" and row(op, vs) == "length.tuple": v["j"] = len(vs[0])
    if op in ("add", "sub", "compare") and all(map(nat, vs)):
        a, b = map(bits, vs); v.update(a=a, b=b, m=max(a, b), p=bits(2 * (a + b + 2)))
    return v
def quote(op, vs, rows): return [value(t, **names(op, vs)) for t in rows[row(op, vs)]["price"]]
NONE = ("case", "option", 2, 0, ())
def result(op, vs):
    if op == "tuple": return tuple(vs)
    if op == "case": return ("case", "a", 3, 1, vs[0])
    r = row(op, vs)
    if r in ("get.wrong-kind", "get.outside", "length.wrong-kind") or r.endswith("wrong-kind"): return NONE
    if op == "compare": return ("case", "order", 3, (vs[0] >= vs[1]) + (vs[0] > vs[1]), ())
    return {"add": lambda: vs[0] + vs[1], "sub": lambda: max(0, vs[0] - vs[1]), "get": lambda: vs[0][vs[1]], "length": lambda: len(vs[0])}[op]()
def show(v): return str(v) if nat(v) else "%s.%d(%s)" % (v[1], v[3], show(v[4])) if case(v) else "⟨" + ",".join(map(show, v)) + "⟩"
shown = lambda v: v if nat(v) else show(v)
def image(a, b, op):
    """The widths of /S for given operand widths."""
    m = max(a, b)
    hit = {"equal-wide": a == b >= 2, "else": True, "lt": a < b, "eq": a == b, "adjacent": a == b + 1}
    low, high = next((l, u) for c, l, u in D["S"][op] if hit[c]); return [value(t, a=a, b=b, m=m) for t in (low, high)]

SOME = [0, 1, 2, 3, 4, 7, 8, 255, 256, (), (0,), (5, 5), (1, 2, 3), tuple(range(9)), ("case", "a", 3, 0, ()), ("case", "a", 3, 2, 1023), NONE, ("case", "option", 2, 0, (4,)), ("case", "truth", 2, 1, ())]
def prices(rows):
    nodes = {o: ["prim", o, ["n1", "n2"]] for o in ("add", "sub", "compare")}; nodes.update(get=["get", "n1", "n2"], length=["length", "n1"], case=["case", "a", 1, "n1"])
    jobs = [(o, vs) for o in ("add", "sub", "compare", "get") for vs in itertools.product(SOME, SOME)] + [(o, (v,)) for o in ("length", "case") for v in SOME]
    jobs += [("tuple", vs) for vs in ((), (0,), (7, 7), ((), 255, NONE), tuple(SOME))]
    for op, vs in jobs:
        q, r = quote(op, vs, rows), row(op, vs); node = nodes.get(op) or ["tuple", ["n%d" % (i + 1) for i in range(len(vs))]]
        reads = value(rows["top.entry"]["price"][0]) + len(vs) * value(rows["literal.read"]["price"][0])
        for w, c in ((0, 0), (-1, 0), (0, -1)):
            if c and not q[1]: continue
            code, lines, err, _ = run(exe, start(node, vs, reads + q[0] + w, q[1] + c)); e, p = lines[-2], lines[-1]["projection"]
            tag = "price " + r + ("" if not (w or c) else " short " + ("work" if w else "construction"))
            if (w, c) == (0, 0):
                verify(tag, (op, vs), [code, e["event_debit"], p.get("result"), p["available"], p["selected_debit"]], [0, q, shown(result(op, vs)), [0, 0], q])
            else:
                part = -c                                           # after a work refusal of add or sub the second part is known only if D has one member
                if w and r in ("add.natural", "sub.natural"):
                    lo, hi = image(bits(vs[0]), bits(vs[1]), op); need = {max(0, s - q[1]) for s in range(lo, hi + 1)}; part = need.pop() if len(need) == 1 else None
                verify(tag, (op, vs), [code, e["event_debit"], e["deficits"], p.get("stop"), p["available"]], [0, [0, 0], [-w, part], dict(axis="work" if w else "construction"), [q[0] + w, q[1] + c]])
            if r in ("add.natural", "sub.natural") and w:
                for C in (0, q[1] - 1, q[1], q[1] + 3):
                    x = run(exe, start(node, vs, reads + q[0] - 1, max(0, C)))[1][-2]["fragments"][1]["width_evidence"]
                    lo, hi = image(bits(vs[0]), bits(vs[1]), op); need = {max(0, s - max(0, C)) for s in range(lo, hi + 1)}
                    state = "sufficient" if max(need) == 0 else "short" if min(need) > 0 else "undetermined"
                    verify("width set of " + op, (vs, C), [x["classification"], x["minimum"], x["exact_deficit"]], [state, min(need), need.copy().pop() if len(need) == 1 else None])
if "--plant" in sys.argv:
    for name, i, old, new in (("get.inside", 0, "2+", "3+"), ("compare.same-width", 0, "2m", "m"), ("add.natural", 1, "x+y", "x+y+1"), ("case.form", 1, "2", "1"), ("length.tuple", 0, "1+", "2+")):
        rows = copy.deepcopy(D["rows"]); assert old in rows[name]["price"][i]; rows[name]["price"][i] = rows[name]["price"][i].replace(old, new); misses.clear(); prices(rows)
        print("plant", name, len(misses), "misses, kinds", sorted({m[0] for m in misses})[:4]); assert misses
    sys.exit()
prices(D["rows"])

# 26 reports and 12 stops of byte-cases.json, and every cause of /preentry/loci among them.
seen = set()
for r in cases["reports"]:
    code, lines, err, raw = run(exe, r["offer"], r["observer"]); verify("report", r["offer"]["start"], (code, raw.decode()), (r["exit"], r["expected_line"]))
    seen.add((lines[0]["report"]["category"], lines[0]["report"]["cause"]))
verify("every cause reported", "", seen, {(k, c) for k, m in D["preentry"]["loci"].items() for c in m})
for s in cases["interruptions"]:
    code, lines, err, raw = run(exe, s["offer"], s["observer"]); last = lines[-2]
    verify("stop", s["offer"]["start"], [code, raw.decode().splitlines()[-1] + "\n", last["terminal"].get("stop"), sorted(last["terminal"]), last["holds_released"], sum(x["kind"] == "private-structure" for x in lines)],
           [0, s["expected_projection_line"], s["terminal_stop"], sorted(s["terminal_keys"]), s["full_hold_released"], s["rule_selection_lines"]])

# Schedule: a target never reached, an unknown stage, a structural target, visit zero.
plain = start(["let", "n1", "n2"], (3, 4), 9, 9, selection=["d", "n1", 1])
def schedule(selection, after): d = copy.deepcopy(plain); d["context"]["schedule"] = dict(selection=selection, after=after, cause="x"); return run(exe, d)
free = run(exe, plain)[1]
for after in D["schedule"]["object"]["after"]:
    code, lines, err, _ = schedule(["d", "n1", 2], after); verify("schedule unreached", after, (code, lines[-1], len(lines)), (0, free[-1], len(free)))
    for sel in (["d", "entry", 1], ["d", "n1", 1]): verify("schedule reached", (after, sel), schedule(sel, after)[1][-1]["projection"].get("stop"), dict(cause="x"))
for sel, after in ((["d", "n1", 1], "commit "), (["d", "n1", 1], "after_commit"), (["d", "n0", 1], "hold"), (["d", "zz", 1], "hold"), (["d", "n1", 0], "hold")):
    code, lines, err, _ = schedule(sel, after); verify("schedule refused", (sel, after), (code, lines), (2, []))

# Failure: compound, repeated and shared arguments; the payload has every position in order and the accesses name it.
rules = lambda patterns, k: dict(parameters=["q%d" % i for i in range(k)], rules=[dict(patterns=patterns, body="b")], sites={"b": ["literal", "v0"]})
shared = (4, 5); wrap = ("case", "a", 3, 0, shared)
for observer in D["observers"]:
    for vs in (((shared, shared), wrap, 6, shared), (0,), (wrap, wrap), ((), NONE, ("case", "a", 3, 0, 1))):
        d = start(["call", "f", ["n%d" % (i + 1) for i in range(len(vs))]], vs, 99, 99)
        d["program"]["definitions"]["f"] = rules([["var", "x%d" % i] for i in range(len(vs) - 1)] + [["con", "a", 2, []]], len(vs))
        code, lines, err, _ = run(exe, d, observer); p = lines[-1]["projection"]; reads = lines[-1]["private_projection_accesses"]
        def cost(v): return 1 if nat(v) else 2 + cost(v[4]) if case(v) else 1 + sum(1 + cost(x) for x in v)
        verify("failure payload", vs, [code, p["failure"], [sum(x["failure_argument"] == i + 1 for x in reads) for i in range(len(vs))], sorted(p)],
               [0, dict(held=[], payload=dict(definition="f", arguments=[shown(v) for v in vs])), [cost(v) for v in vs], sorted(["failure", "later_readable_state", "public_actions"] + ["available", "selected_debit"] * (observer != "ordinary"))])
        verify("failure reads a value", vs, len(reads) > 0, True)
cut = run(exe, start(["prim", "add", ["n1", "n2"]], (3, 4), 3, 0))[1][-1]; verify("a cut reads no value", "", (cut["private_projection_accesses"], cut["projection"]["stop"]), ([], dict(axis="work")))

# Names: seeds, one counter, hits; bounds of /offer; the grant; the declarations' two forms; member outside the format.
nest = start(["tuple", ["s", "l", "t"]], (6, 7), 999, 99)
nest["program"]["definitions"]["d"]["sites"].update(s=["prim", "add", ["n1", "n2"]], l=["length", "u"], u=["tuple", ["w"]], w=["prim", "sub", ["y", "z"]], y=["literal", "v1"], z=["literal", "v0"], t=["prim", "add", ["r", "o"]], r=["literal", "v0"], o=["literal", "v1"])
stage = [next(f for f in e["fragments"] if f["phase"] == "Stage") for e in run(exe, nest)[1][:-1] if e["kind"] == "private-event" and e["event"] in ("add", "sub", "length", "tuple")]
verify("one counter, hits keep names", "", [(f["reference"], f["interned"]) for f in stage], [(["formed", 1], False), (["formed", 2], False), (["formed", 3], False), (["formed", 4], False), (["formed", 1], True), (["formed", 5], False)])
for grant in ({}, dict(W=5), dict(C=5)):
    x = start(["length", "n1"], (3,), grant=grant); code, lines, _, _ = run(exe, x); verify("one ground for a missing limit", str(grant), (code, lines[0]["report"]["cause"]), (0, "missing-required-grant"))
verify("declarations as an object", "", run(exe, start(["length", "n1"], (3,), 9, 9, declarations=dict(a=3)))[0], 0)
code, _, err, _ = run(exe, start(["length", "n1"], (3,), 9, 9, format=D["offer"]["format"])); verify("a start has no member format", "", (code, "format" in err), (2, True))
def wide(slots, literal=1, reserved=()):
    d = start(["length", "n1"], (3,), 9, 99); d["pool"].update({"u%d" % i: 10 ** 6 + i for i in range(sum(reserved))}, big=["tuple", ["v0"] * slots]); d["admissions"]["h0"] = "big"
    if literal > 1: d["program"]["definitions"]["d"]["sites"]["n1"] = ["literal", "big"]
    d["builtin_pool"] = ["u%d" % i for i in range(sum(reserved))]; return run(exe, d)[0]
B = D["offer"]["bounds"]; n = B["shared_offered_literal_visits"]
verify("shared visits", "", [wide(n - 2), wide(n - 1), wide(n // 2 - 1, 2), wide(n // 2, 2)], [0, 2, 0, 2])
n = B["reserved_labels"]; verify("reserved labels", "", [wide(1, 1, (n,)), wide(1, 1, (n + 1,))], [0, 2])
def grounds(k):
    d = start(["length", "n1"], (3,), 9, 9); d["pool"].update(bad=["case", "a", 2, 0, "v0"], big=["tuple", ["bad"] * k]); d["builtin_pool"] = ["big"]; return run(exe, d)[2].strip()
n = B["reserved_grounds"]; a, b = grounds(n), grounds(n + 1); print("grounds at the bound:", a[:160], "| past it:", b[:160]); verify("reserved grounds", "", (str(n) in a, a != b), (True, True))

# The claimed gaps that a sentence of EDITION.md settles: does the evaluator do what that sentence says?
def settled(line, d, want, observer="linked-exact"):
    """want: a cause, a number of faults, "tool" for another exit 2, or the result."""
    code, lines, err, _ = run(exe, d, observer); found = re.search(r"has (\d+) pre-entry faults", err)
    got = int(found[1]) if found else "tool" if code == 2 and not lines else lines[0]["report"]["cause"] if lines and lines[0]["kind"] == "pre-entry" else lines[-1]["projection"].get("result")
    verify("EDITION " + line, json.dumps(d)[-200:], got, want)
def ruled(rules, sites, args=(3, 4), **more):
    d = start(["call", "f", ["n%d" % (i + 1) for i in range(len(args))]], args, 99, 99, **more)
    d["program"]["definitions"]["f"] = dict(parameters=["q%d" % i for i in range(len(args))], rules=rules, sites=sites); return d
twice = [["var", "x"], ["var", "x"]]; free2 = [["var", "x"], ["var", "y"]]; tests = dict(b=["prim", "add", ["s", "o"]], s=["case_of", "u", "a", [], "e"], u=["literal", "v0"], e=["literal", "v0"], o=["literal", "v0"])
settled("106 a repeated variable, read by the body", ruled([dict(patterns=twice, body="b")], dict(b=["local", "f.r0.x"])), "duplicate-pattern-variable")
settled("106 a wrong length of a head beside a repeated variable", ruled([dict(patterns=twice + [["var", "x"]], body="b")], dict(b=["literal", "v0"])), 3)
zero = start(["case_of", "n1", "z", [], None], (3,), 9, 9, declarations=[["z", 0]], selection=["d", "n1", 1]); settled("106 a choice of no cases is covered", zero, show(NONE))
settled("106 a number out of range of zero cases", dict(zero, program=json.loads(json.dumps(zero["program"]).replace('"z", [], null', '"z", [[0, "n2"]], null').replace('"n1": [', '"n2": ["literal", "v1"], "n1": ['))), "branch-number-out-of-range")
settled("112 behind the first head of variables only", ruled([dict(patterns=free2, body="g"), dict(patterns=free2, body="b")], dict(tests, g=["local", "f.r0.y"])), 4)
settled("112 before it", ruled([dict(patterns=[["con", "a", 0, []], ["var", "y"]], body="b"), dict(patterns=free2, body="g")], dict(tests, g=["local", "f.r1.y"])), "tool")
bad = start(["prim", "add", ["s", "n1"]], (3,), 0, 0); bad["program"]["definitions"]["d"]["sites"].update(s=["case_of", "u", "a", [], "e"], u=["literal", "v1"], e=["literal", "v1"])
settled("112 with no work", bad, "tool"); settled("108 one ground goes before that screen", dict(bad, grant=dict(W=1)), "missing-required-grant")
ok = start(["length", "n1"], (3,), 9, 9)
settled("102 no mapping", dict(ok, admissions={}), "unadmitted-handle"); settled("102 dangling mapping", dict(ok, admissions=dict(h0="nowhere")), "tool")
settled("102 zero visit of an unknown site", dict(ok, selection=["d", "no", 0]), 2); settled("102 ordinary ignores it", dict(ok, selection=["d", "no", 0]), show(NONE), "ordinary")
settled("11 a member outside", dict(ok, extra=1), "tool"); settled("11 a mode", dict(ok, rule_mode="guard-free-first-match"), "tool"); settled("15 a mark in a choice name", dict(ok, declarations=[["x.y", 1]]), "tool")
settled("15 parameter names", dict(ok, program=json.loads(json.dumps(ok["program"]).replace('["p"]', '["p", "p"]'))), "tool"); settled("15 a pool label may have a mark", json.loads(json.dumps(ok).replace('"v1"', '"v.1"')), show(NONE))
text = json.dumps(ok).encode()
for name, raw, code in (("line feed at the end", text + b"\n", 0), ("no line feed", text, 0), ("data after it", text + b"\n1", 2), ("a member twice", text[:-1] + b',"batch":"T"}', 2), ("an escape", text.replace(b'"P"', b'"\\u0050"'), 2)):
    verify("EDITION 11 reader", name, subprocess.run([exe, "T/S", "ordinary", "program-stdin", str(len(raw))], input=raw, capture_output=True).returncode, code)
for w in (1, 0):                                                 # entry and one read are paid, the tuple's work falls short by one
    d = start(["tuple", ["n1"]], (NONE,), 2 + 3 - 1 + w, 2); e = run(exe, d)[1][-2]
    kinds = {f["phase"]: f for f in e["fragments"]}; verify("EDITION 118 PairCheck", w, (kinds["PairCheck"]["construction_affordable"], kinds["PairCheck"]["work_affordable"], "Hold" in kinds, "replaces" in kinds.get("FullHold", {}), "builtin_none" in json.dumps(e)), (True, bool(w), False, False, False))
verify("EDITION 59 names of the constants", "", next(f["reference"] for f in run(exe, ok)[1][-2]["fragments"] if f["phase"] == "Stage"), ["builtin", "none"])

for k, v in sorted(tally.items()): print("%6d %s" % (v, k))
print(sum(tally.values()), "checks,", len(misses), "misses"); print(*misses[:12], sep="\n")
