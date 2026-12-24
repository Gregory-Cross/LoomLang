"""wrong_words.py [N...]: one printed text or label of the image changed (plain data; no index, size, pointer or declaration), then run beside the evaluator.
Needs both.py and shim/ of set/linux in the branch edition-four-final, with its LOOM_TREE, LOOM_EVALUATOR, LOOM_WORK, and the tree with edition 4 before the reread."""
import copy, json, re, sys
from pathlib import Path
import both
import a1_emit
E3 = both.TREE / "compiler/m2/editions/E3/tests/documents"
def doc(profile="a4-pair", **more):
    d = json.loads((E3 / "report-a-choice-declared-twice.json").read_bytes())
    d = dict(d, batch="W", start="S", pool=dict(x=5, empty=["tuple", []], none=["case", "option", 2, 0, "empty"]), admissions=dict(h="x"), offered=["h"], grant=dict(W=1000, C=1000),
             declarations=[["colour", 3], ["shape", 2]], selection=["d", "entry", 1], builtin_pool=["empty", "none"],
             program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(r=["call", "f", ["a"]], a=["local", "d.p"])),
                                                      f=dict(parameters=["q"], root="s", sites=dict(s=["local", "f.q"])))))
    d["context"]["descriptors"]["profile"] = profile
    d.update(more)
    if profile == "a2-pair": d.pop("declarations"); d.pop("builtin_pool"); d["pool"] = dict(x=5); d["declarations"] = {}
    if profile == "b2-pair":
        for k in ("declarations", "builtin_pool"): d.pop(k)
        d["pool"] = dict(x=5); d["declarations"] = {}
        d["program"]["definitions"] = dict(d=dict(parameters=["p"], root="r", sites=dict(r=["local", "d.p"])))
    return d
ruled = dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(r=["case", "nochoice", 0, "a"], a=["local", "d.p"]))))
IMAGE = r'(?m)^static const image program=\{"[0-9a-f]{64}","[^"]*",'
CASES = [  # what, start, pattern whose group 1 is replaced, by what
    ("entry's name", doc(), IMAGE + '"(d)"', "f"),
    ("entry's parameter", doc(), IMAGE + '"d","(?:d[.])?(p)"', "q"),
    ("a declared choice's name", doc(), r'choices\[\]=.*\{"(shape)"', "sharp"),
    ("a declared choice's count", doc(), r'choices\[\]=.*\{"shape","(2)"', "3"),
    ("a built-in choice's count", doc(), r'choices\[\]=.*\{"order","(3)"', "2"),
    ("same in edition 3: name", doc("a3b-pair"), r'choices\[\]=.*\{"(shape)"', "sharp"),
    ("edition 2: the edition", doc("a2-pair"), r'(?m)^static const image program=.*written,\d+,\d+,(2)\};', "3"),
    ("report: a word of the sole ground", doc(program=ruled), r'(?m)^static const image program=.*(undeclared\\055choice|undeclared-choice)', "duplicate-choice"),
    ("report: a site's name hides a second ground", doc(program=ruled, selection=["d", "zz", 1]), r'(?m)^\{"(a)","d.a"', "zz"),
    ("edition 1, one definition: entry's name", doc("b2-pair"), IMAGE + '"(d)"', "f"),
    ("edition 1, one definition: entry's parameter", doc("b2-pair"), IMAGE + '"d","(?:d[.])?(p)"', "q"),
    ("edition 1, one definition: definition in the entry's row", doc("b2-pair"), r'(?m)^\{"entry","d.entry",NULL,ENTRY,0,0,0,0,"(d)"', "f"),
]
if __name__ == "__main__":
    for n, (what, d, pattern, new) in enumerate(CASES, 1):
        if sys.argv[1:] and str(n) not in sys.argv[1:]: continue
        text = a1_emit.emit(a1_emit.written(d), "production")[0].decode()
        at = re.search(pattern, text); assert at, (what, text[-3000:])
        a, b = at.span(1); line = text[:a].rfind("\n") + 1; end = text.index("\n", a)
        whole = text[line:end]; changed = text[line:a] + new + text[b:end]
        right, wrong = both.image(d, "production"), both.image(d, "production", ("program.c", whole, changed))
        for o in both.OBSERVERS:
            e = both.evaluated(d, o); r, w = both.compiled(right, d, o), both.compiled(wrong, d, o)
            same = both.difference(e, r)
            print(f"{n:2} {what}, {o}: right text {'= evaluator' if not same else same}, exit {r[0]}; wrong text exit {w[0]}, {len(w[1].splitlines())} lines, " +
                  ("SAME record" if w[:2] == r[:2] else "WRONG: " + (both.difference(e, w) or "?")[:230]), flush=True)
