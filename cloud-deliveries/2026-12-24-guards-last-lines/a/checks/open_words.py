"""a_open.py [ed4|late|mine]: words that late-words.patch leaves open. Each is changed in the printed text; then writer, image and evaluator are compared.
Needs both.py and shim/ of edition-four-final/set/linux, LOOM_TREE, LOOM_EVALUATOR, LOOM_WORK."""
import json, re, sys
import both, a1_emit, calls
E3 = both.TREE / "compiler/m2/editions/E3/tests/documents"
def f(root, **sites): return dict(parameters=["p"], root=root, sites=sites)
def g(root, **sites): return dict(parameters=["q"], root=root, sites=sites)
D = f("r", r=["local", "d.p"])
def doc(profile="a4-pair", defs=None, **more):
    d = json.loads((E3 / "report-a-choice-declared-twice.json").read_bytes())
    d = dict(d, batch="W", start="S", pool=dict(x=5, empty=["tuple", []], none=["case", "option", 2, 0, "empty"]), admissions=dict(h="x"), offered=["h"],
             grant=dict(W=1000, C=1000), declarations=[], selection=["d", "entry", 1], builtin_pool=["empty", "none"], program=dict(entry="d", definitions=defs))
    d["context"]["descriptors"]["profile"] = profile
    if profile == "b2-pair": d.pop("declarations"); d["declarations"] = {}
    if profile in ("a2-pair", "b2-pair"): d.pop("builtin_pool"); d["pool"] = dict(x=5); d["declarations"] = {}
    return dict(d, **more)
BAD = ["case", "nochoice", 0, "a"]          # the sole ground of its program
IMAGE = r'(?m)^static const image program=\{'
CASES = [
    ("report: operation of a selected let", doc(defs=dict(d=f("r", r=BAD, a=["local", "d.p"]), f=g("t", t=["let", "u", "v"], u=["local", "f.q"], v=["local", "f.t"]))), dict(selection=["f", "t", 1]),
     r'(?m)^\{"t","f\.t",NULL,(LET),', "LOCAL"),
    ("report: root of a bad literal", doc(defs=dict(d=f("r", r=BAD, a=["local", "d.p"]), f=g("t", t=["tuple", ["u", "v"]], u=["literal", "x"], v=["literal", "y"]))),
     dict(pool=dict(x=5, y=["case", "option", 2, 7, "empty"], empty=["tuple", []], none=["case", "option", 2, 0, "empty"])), r'written\[\]=\{\d+,(\d+),0\}', None),
    ("edition 2: number of bad cases", doc("a2-pair", dict(d=f("r", r=BAD, a=["local", "d.p"]))), {}, IMAGE + r'.*written,\d+,(1),2\};', "0"),
    ("number of rows, last definition uncalled and selected", doc(defs=dict(d=D, f=g("t", t=["local", "f.q"]))), dict(selection=["f", "t", 1]), IMAGE + r'(?:[^,]*,){4}nodes,(3),', "2"),
    ("edition 1, one definition: site in the entry's row", doc("b2-pair", dict(d=D)), {}, r'(?m)^\{"entry","(d)\.entry"', "f"),
]
def changed(text, pattern, new):
    at = re.search(pattern, text); assert at, (pattern, text[:3000])
    if new is None: new = re.search(r'written\[\]=\{(\d+)', text)[1]     # the first root again
    a, b = at.span(1); line = text[:a].rfind("\n") + 1; end = text.index("\n", a)
    return text[line:end], text[line:a] + new + text[b:end]
if __name__ == "__main__":
    for what, d, more, pattern, new in CASES:
        d = dict(d, **more); whole, other = changed(a1_emit.emit(a1_emit.written(d), "production")[0].decode(), pattern, new)
        said = "goes out"
        if read := getattr(calls, "print_image", None):
            def wrong(source, *a, **k): return read(source.replace(whole.encode(), other.encode()), *a, **k)
            calls.print_image = wrong
            try: a1_emit.emit(a1_emit.written(d), "production")
            except Exception as e: said = "refused: " + str(e)
            calls.print_image = read
        right, bad = both.image(d, "production"), both.image(d, "production", ("program.c", whole, other))
        for o in both.OBSERVERS:
            e, r, w = both.evaluated(d, o), both.compiled(right, d, o), both.compiled(bad, d, o)
            print(f"{what}, {o}: writer: {said}; right text {both.difference(e, r) or '= evaluator'}, exit {r[0]}; wrong text exit {w[0]}, {len(w[1].splitlines())} lines, "
                  + ("same" if w[:2] == r[:2] else "WRONG " + str(w[1][:150])))
