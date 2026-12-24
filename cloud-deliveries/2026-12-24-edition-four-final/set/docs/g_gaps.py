# What the faults drawn for the evaluator (../RULE.md) went by unseen, and what they led to.
P = ["local", "d.p"]
doc("stored-case-number-equals-its-count", "a pool case whose alternative is just its count, below a used tuple: one ground, with its path (E3-d)",
    {"r": P}, {"x": ["tuple", ["c"]], "c": ["case", "option", 2, 2, "y"], "y": 7})

# U+0080 U+07FF U+0800 U+D7FF U+E000 U+FFFF U+10000 U+3FFFF U+40000 U+10FFFF: the first and last text of each length in bytes, and of each rule on the second byte
EDGES = "".join(map(chr, (0x7f, 0x80, 0x7ff, 0x800, 0xd7ff, 0xe000, 0xffff, 0x10000, 0x3ffff, 0x40000, 0x10ffff)))
def edges(d): d["batch"] = "E4" + EDGES; d["context"]["program"] = EDGES
doc("utf8-edges", "strings with the first and the last character of each length in UTF-8 are taken and written as they are (E4-a, Text)", {"r": P}, {EDGES: 5}, paid(), change=edges)

LOOP = {"parameters": ["left", "so"], "root": "r", "sites": {
    "r": ["case_of", "c", "order", [[2, "go"]], "end"], "c": ["prim", "compare", ["n", "z"]], "n": ["local", "f.left"], "z": ["literal", "z"], "end": ["local", "f.so"],
    "go": ["call", "f", ["m", "t"]], "m": ["prim", "sub", ["n2", "o"]], "n2": ["local", "f.left"], "o": ["literal", "o"], "t": ["prim", "mul", ["s", "n3"]], "s": ["local", "f.so"], "n3": ["local", "f.left"]}}
POOL = {"x": 3, "z": 0, "o": 1}
MAIN = {"parameters": ["p"], "root": "r", "sites": {"r": ["call", "f", ["a", "b"]], "a": P, "b": ["literal", "o"]}}
NOT = {**LOOP, "sites": {**LOOP["sites"], "go": ["prim", "mul", ["k", "n4"]], "k": ["call", "f", ["m", "t"]], "n4": ["local", "f.left"]}}
doc("self-call-not-in-last-place", "a call of itself whose answer is still multiplied: no jump, its parameters are read again afterwards (E3-c)", pool=POOL, want=paid(), definitions={"d": MAIN, "f": NOT})

# A number that is just its count is the first one out of range, wherever a number of a choice can stand (E3-d).
doc("written-case-number-equals-its-count", "a written case whose alternative is just the count of its choice: one ground (E3-d)", {"r": ["case", "option", 2, "a"], "a": P}, {"x": 5})
doc("branch-number-equals-its-count", "a branch whose number is just the count of its choice, beside an else: one ground (E3-d)", {"r": ["case_of", "a", "option", [[2, "b"]], "c"], "a": P, "b": P, "c": P}, {"x": 5}, select=("d", "a", 1))
doc("pattern-number-equals-its-count", "a pattern whose alternative is just the count of its choice: one ground (E3-d)", pool={"x": 5},
    definitions={"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["call", "f", ["a"]], "a": P}},
                 "f": {"parameters": ["q"], "rules": [{"patterns": [["con", "option", 2, []]], "body": "s"}, {"patterns": [["var", "w"]], "body": "t"}], "sites": {"s": ["literal", "x"], "t": ["literal", "x"]}}})
for op in ("add", "mul"):
    doc(f"{op}-not-under-prim-is-refused", f'the form ["{op}",left,right] of an older profile: an operation of a4-pair stands under `prim` (E4-a, How E3 is read)', {"r": [op, "a", "b"], "a": P, "b": P}, {"x": 5}, exit=2)

RULED = {"d": {"parameters": ["p"], "root": "r", "sites": {"r": ["call", "f", ["a"]], "a": P}}, "f": {"parameters": ["q"], "rules": [{"patterns": [["var", "w"]], "body": "s"}], "sites": {"s": ["local", "f.r0.w"]}}}
doc("ruled-call-lacks-work", "a call of a definition by rules that is refused for work still has its `rule-selection` line, after its own (E3-e, E4-e)", pool={"x": 5}, want=short_work(("d", "r", 1)), definitions=RULED)
for when in ("before-quote", "hold", "commit"):
    doc(f"ruled-call-stopped-{when}", f"a call of a definition by rules is stopped {dict(hold='at its hold', commit='after its commit').get(when, 'before its quote')}: no selection is told (E4-e)", pool={"x": 5}, stop=(("d", "r", 1), when, "why"), definitions=RULED)
