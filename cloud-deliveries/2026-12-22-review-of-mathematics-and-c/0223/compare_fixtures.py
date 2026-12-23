"""The author's 20 hand texts against what the real printer prints for the same 20 trees.
usage: python3 -B compare_fixtures.py <m2 copy> <delivery folder> <bundle folder to write> [--plant]
A start of edition E2 is built from each tree of SOURCE-TREES.json; from the real unit the lines of the author's fragment are kept:
formals, args, written, nodes and the function bodies. Then the two texts are compared byte for byte."""
import sys, json, re, collections
from pathlib import Path
m2, dot, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(m2 / "machine"))
import a1_bundle
trees, texts = (json.loads((dot / n).read_text()) for n in ("SOURCE-TREES.json", "TEXT-FIXTURES.json"))
def sites(tree, into):
    occ, op, data, kids = tree
    for k in kids: sites(k, into)
    c = [k[0] for k in kids]
    into[occ] = {"LOCAL": ["local", data], "LITERAL": ["literal", data], "CALL": ["call", data, c], "TUPLE": ["tuple", c]}.get(op, [op.lower(), *c])
    return into
def fragment(source):
    lines, keep, on = source.decode().split("\n"), [], False
    for x in lines:
        if re.match(r"static const (char \*const formals_|size_t (args_|written))", x): keep.append(x)
        elif x == "static const node nodes[]={" or re.match(r"static __attribute__\(\(noinline(,unused)?\)\) (m1_status root|bool definition_)", x): on = True
        if on: keep.append(x)
        if on and x in ("};", "}"): on = False
    return "\n".join(keep) + "\n"
tally = collections.Counter(); nodes = actions = 0
for key, (defs, order) in trees.items():
    program = {"entry": "d", "definitions": {o: {"parameters": [p.split(".")[1] for p in ps], "root": t[0], "sites": sites(t, {})} for o, ps, t in defs}}
    if order:
        s = program["definitions"]["d"]["sites"]; program["definitions"]["d"]["sites"] = {**{n: s[n] for _, n in order}, **s}
    start = {"batch": "R", "start": key, "context": {"admission": "A0", "admission_map": "M", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a2-pair"},
             "export": "b", "program": "P", "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": {"x": 3, "v0": 0, "v1": 1, "v2": 2},
             "admissions": {"h0": "x"}, "offered": ["h0"], "grant": {"W": 10000, "C": 10000}, "declarations": {}, "selection": ["d", defs[0][2][0], 1], "program": program}
    if key.startswith(("19", "20")): start["grant"] = {"W": 40, "C": 10}
    raw = json.dumps(start, separators=(",", ":")).encode()
    units, meta = a1_bundle.bundle(raw, "production", None, 0)
    q = out / ("a-fixture-" + key); q.mkdir(parents=True, exist_ok=True)
    for n, b in units.items(): (q / n).write_bytes(b)
    for o in ("ordinary", "linked-exact"): (q / (o + ".offer")).write_bytes(a1_bundle.prepare(raw, o)[1])
    (q / "start.json").write_bytes(raw)
    real, hand = fragment(units["program.c"]), texts[key]
    if "--plant" in sys.argv: hand = hand.replace("a1_release(r,&f,0,false)", "a1_release(r,&f,1,false)", 1)
    same = real == hand; tally[same] += 1
    # The author's counts from the text itself: node rows; one marker for each statement or label of a body, one for a whole pass block, one for the closing brace.
    n = len(re.findall(r"(?m)^\{\"", hand)); a = 0
    for body in re.findall(r"(?ms)^static __attribute__.*?^\}", hand):
        a += sum(not re.match(r"static __attribute__|cell frame|activation f=|goto body;|frame\[|A1_GUARD|if\(!definition_", x) for x in body.split("\n"))
    nodes += n; actions += a
    whole = len(units["program.c"].decode().split("\n")) - 1
    print("SAME" if same else "DIFFERENT", key, "rows", n, "markers", a, "| fragment", len(hand.split("\n")) - 1, "of", whole, "real lines")
    if not same:
        for i, (x, y) in enumerate(zip(real.split("\n"), hand.split("\n"))):
            if x != y: print("   real:", x[:150], "\n   hand:", y[:150]); break
print("TOTAL", dict(tally), "rows", nodes, "markers", actions)
