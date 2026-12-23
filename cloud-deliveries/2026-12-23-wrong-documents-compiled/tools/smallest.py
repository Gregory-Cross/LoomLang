"""python3 smallest.py FOLDER     writes the smallest document of each gap with its right sister, and says what each side does with it (LOOM_M2 as in rig.py)"""
import copy, json, sys
from pathlib import Path
import compare
import rig, wrong_documents as docs
from wrong_documents import L, Raw, change, tree

D = ("program", "definitions")
z = ["literal", "z"]
one = docs.RIGHT["b2one"]
met = copy.deepcopy(one)
met.update(docs.METERED, statement=None)
bare = docs.start("a3b-pair", dict(d=tree(r=L("d.p"))), dict(v=2, z=0), builtin_pool=[])
arm = dict(r=["case_of", "s", "option", [[0, "a"]], "e"], s=z, a=z, e=z)
wide = copy.deepcopy(bare)
wide.update(declarations={"w": 2 ** 64}, pool=dict(v=2, z=0, c=["case", "w", 2 ** 64, 2 ** 64 - 2, "z"]), builtin_pool=["c"])
wider = copy.deepcopy(wide)
wider["pool"]["c"][3] += 1
with_j = lambda s, d: dict(s, program=dict(entry="d", definitions=dict(s["program"]["definitions"], j=d)))
GAPS = [  # number, what, wrong or refused document, right sister
    ("D1", "escape", change("b2one", ("admissions", "h"), Raw(b'"\\u0076"')), one),
    ("D2", "minus-zero", change("b2one", ("pool", "z"), Raw(b"-0")), one),
    ("D3", "program-member", change("b2one", ("program",), lambda p: dict(p, x=0)), one),
    ("D3", "definition-member", change("b2one", ("program", "definitions", "d"), lambda p: dict(p, x=0)), one),
    ("D4", "parameters-as-text", change("b2one", ("program", "definitions", "d", "parameters"), "p"), one),
    ("D6", "two-parameters-with-reading", with_j(met, tree(("q", "s"), r=z)), with_j(met, tree(("q",), r=z))),
    ("F1", "arm-without-parameters", with_j(bare, tree((), **arm)), with_j(bare, tree(("q",), **arm))),
    ("F2", "case-number", wider, wide),
    ("N1", "label-K1", change("b2one", ("context", "descriptors", "canonical"), "K1"), one),
    ("N2", "definition-without-parameters", with_j(one, tree((), r=z)), with_j(one, tree(("q",), r=z))),
    ("N3", "tuple-in-edition-1", change("b2one", ("program", "definitions", "d", "sites"), dict(r=["tuple", []])), one)]


def way(data):
    said = compare.says(lambda: rig.a1_emit.prepare(data, "ordinary")) or compare.says(lambda: rig.a1_bundle.bundle(data, "production", None, 0))
    if said:
        return "the writer " + said
    code, kind, _, err, _ = compare.child(rig.image(data, "production"), rig.a1_emit.prepare(data, "ordinary")[1])
    return f"exit {code}, {kind} {err}".strip()


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(exist_ok=True)
    for number, what, doc, sister in GAPS:
        for end, d in (("", doc), ("-right", sister)):
            data = docs.raw(d)
            (out / f"{number}-{what}{end}.json").write_bytes(data + b"\n")
            ref = compare.evaluator(data, compare.key_of(data, "b2one"), "ordinary")
            print(f"{number} {what + end:36} {len(data):4} bytes | evaluator: exit {ref[0]}, {ref[1]} {ref[3][:70]} | compiled: {way(data)[:80]}")
