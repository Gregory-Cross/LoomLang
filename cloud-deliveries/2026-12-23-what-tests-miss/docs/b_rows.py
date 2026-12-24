# Every priced row of a4-pair with every way in which its event can end. The first 552 documents have no document for the pairs below.
# (tools/matrix.py counts them.) A stop or a refusal ends the run, so each pair needs a document of its own.
MISSING = """
add.natural before commit | and.wrong-kind hold | add.wrong-kind paid work before hold commit | call.ordinary work before hold commit | case.form work construction before hold commit
compare.different-width work construction before hold commit | compare.same-width work construction before hold commit | compare.wrong-kind paid work before hold commit
divmod.funded before | divmod.wrong-kind before hold | get.inside work before hold commit | get.outside paid work before hold commit | get.wrong-kind paid work before hold commit
length.tuple work construction before hold commit | length.wrong-kind work before hold commit | literal.read work before hold commit | local.read hold commit
shl.wrong-kind before | shr.wrong-kind before hold | sub.natural before commit | sub.wrong-kind work before hold commit | top.entry work before hold commit
tuple.form construction before hold commit | xor.wrong-kind before
"""
SITES = {      # the smallest program whose site r is an event of this row; p is 5
    "add.natural": {"r": ["prim", "add", ["a", "b"]], "b": ["literal", "y"]}, "sub.natural": {"r": ["prim", "sub", ["a", "b"]], "b": ["literal", "y"]},
    "compare.same-width": {"r": ["prim", "compare", ["a", "b"]], "b": ["literal", "z"]}, "compare.different-width": {"r": ["prim", "compare", ["a", "b"]], "b": ["literal", "y"]},
    "divmod.funded": {"r": ["prim", "divmod", ["a", "b"]], "b": ["literal", "y"]}, "tuple.form": {"r": ["tuple", ["a"]]}, "case.form": {"r": ["case", "option", 1, "a"]},
    "call.ordinary": {"r": ["call", "f", ["a"]]}, "length.wrong-kind": {"r": ["length", "a"]}, "length.tuple": {"r": ["length", "t"], "t": ["literal", "t"], "a": None},
    "get.inside": {"r": ["get", "t", "o"], "t": ["literal", "t"], "o": ["literal", "o"], "a": None}, "get.outside": {"r": ["get", "t", "a"], "t": ["literal", "t"]},
    "get.wrong-kind": {"r": ["get", "a", "b"], "b": ["literal", "y"]}, "literal.read": {"r": ["literal", "y"], "a": None}, "local.read": {"r": ["local", "d.p"], "a": None}, "top.entry": {"r": ["local", "d.p"], "a": None}}
for op in ("add", "and", "sub", "compare", "divmod", "shl", "shr", "xor"): SITES[op + ".wrong-kind"] = {"r": ["prim", op, ["a", "t"]], "t": ["literal", "t"]}
POOL = {"x": 5, "y": 2, "z": 6, "o": 1, "t": ["tuple", ["y", "z"]]}

for part in MISSING.replace("\n", "|").split("|"):
    if not part.split(): continue
    row, *ends = part.split(); s = {"a": ["local", "d.p"], **SITES[row]}; s = {k: v for k, v in s.items() if v}; at = ("d", "entry" if row == "top.entry" else "r", 1)
    used = {n[1] for n in s.values() if n[0] == "literal"}; used |= {"y", "z"} if "t" in used else set(); pool = {k: v for k, v in POOL.items() if k == "x" or k in used}
    defs = {"d": {"parameters": ["p"], "root": "r", "sites": s}}
    if row == "call.ordinary": defs["f"] = {"parameters": ["q"], "root": "s", "sites": {"s": ["local", "f.q"]}}
    for e in ends:
        want, stop = {"paid": (paid(), None), "work": (short_work(at), None), "construction": (short_construction(at), None), "before": (beside(at, None, None), (at, "before-quote", "why")), "hold": (beside(at, 0, 0), (at, "hold", "why")), "commit": (beside(at, 0, 0), (at, "commit", "why"))}[e]
        if row == "top.entry" and e == "work": want = ("exactly", 0, 0)
        say = {"paid": "is paid to the last unit", "work": "lacks one unit of work", "construction": "lacks one unit of construction", "before": "is stopped before its quote", "hold": "is stopped at hold, with just its price left", "commit": "is stopped after its commit, with just its price left"}[e]
        doc(f"row-{row.replace('.', '-')}-{e}", f"{row} {say} (E4-b, E4-e)", pool=pool, want=want, stop=stop, definitions=defs)
