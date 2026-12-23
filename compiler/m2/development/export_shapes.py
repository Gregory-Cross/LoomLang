"""The build's own record against the frozen records, and against wrong lowerings. No build, no image.
Run: python -B compiler/m2/development/export_shapes.py

The frozen `.p2` files and the hand record are the expected values. Nothing is compared with a2_subject.py, which would be a
second answer from the same source."""

from collections import Counter
from contextlib import redirect_stdout
from dataclasses import replace
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "machine"))
import a1_bundle
import a1_emit
import a2_export
import call_twins
import calls as c

FROZEN = HERE.parent / "frozen/A1/addenda"
raw = lambda d: json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode() + b"\n"
digest = lambda b: sha256(b).hexdigest()


def start(program, profile="a2-tuple-pair", **more):
    return dict(dict(batch="OWN", start="OWN", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(
        canonical="K0", hash="H0", profile=profile), export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
        pool=dict(o=["tuple", ["x", "x"]], x=5, y=7), admissions=dict(h="x"), offered=["h"], grant=dict(W=9, C=9), declarations={},
        selection=["d", "a", 1], program=program), **more)


# d(p) = let a = <p, o> in f(sub(a.. as written below), with f before d in the text and the sites in no order.
F = dict(parameters=["q", "r"], root="s", sites=dict(u=["local", "f.r"], s=["let", "t", "u"], t=["local", "f.q"]))
SITES = dict(h2=["literal", "y"], h1=["local", "d.a"], a=["let", "b", "e"], b=["tuple", ["b1", "b2"]], b1=["local", "d.p"], b2=["literal", "o"],
             e=["let", "k", "g"], k=["case", "truth", 1, "k1"], k1=["local", "d.p"], g=["sub", "g1", "g2"], g1=["call", "f", ["h1", "h2"]], g2=["local", "d.e"])
HAND = start(dict(entry="d", definitions=dict(f=F, g=dict(F, sites=dict(u=["local", "g.r"], s=["let", "t", "u"], t=["local", "g.q"])),
                                             d=dict(parameters=["p"], root="a", sites=SITES))))


def hand():
    """The record of HAND, with every place counted by hand."""
    two = lambda name: [name, ["q", "r"], 1, [["u", ["local", "param", 1]], ["s", ["let", 2, 0]], ["t", ["local", "param", 0]]]]
    d = ["d", ["p"], 2, [["h2", ["literal", "y"]], ["h1", ["local", "let", 2]], ["a", ["let", 3, 6]], ["b", ["tuple", [4, 5]]], ["b1", ["local", "param", 0]],
                         ["b2", ["literal", "o"]], ["e", ["let", 7, 9]], ["k", ["case", "truth", 1, 8]], ["k1", ["local", "param", 0]],
                         ["g", ["sub", 10, 11]], ["g1", ["call", 0, [1, 0]]], ["g2", ["local", "let", 6]]]]
    return framed(["P2-1", framed(["P", 2, [two("f"), two("g"), d]]), [[2, 0, "y"], [2, 5, "o"]],
                   [["o", ["tuple", ["x", "x"]]], ["x", ["natural", 5]], ["y", ["natural", 7]]], "a2-tuple-pair", "B",
                   [["canonical", "K0"], ["hash", "H0"], ["profile", "a2-tuple-pair"]], ["A", "M"], [["h", "x"]]]).encode()


def framed(x):
    if isinstance(x, list):
        return f"L{len(x)}:" + "".join(map(framed, x))
    return f"A{len(str(x).encode())}:{x}"


# A let of E3 isn't printed before patch C2, so this one goes from the reader straight to the export.
LATER = start(dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="s", sites=dict(v=["literal", "k"], s=["let", "t", "u"], u=["local", "d.s"],
                                                                                          t=["prim", "add", ["v", "w"]], w=["local", "d.p"])))),
              "a3b-pair", pool=dict(n=["natural", 3, "101"], z=9, k=["case", "m", 2, 1, "n"]), builtin_pool=[], declarations=[["m", 2], ["a", 1]])


def later():
    d = ["d", ["p"], ["root", 1], [["v", ["literal", "k"]], ["s", ["let", 3, 2]], ["u", ["local", "let", 1]], ["t", ["add", 0, 4]], ["w", ["local", "param", 0]]]]
    want = framed(["P2-2", framed(["P", 0, [d]]), [["m", 2], ["a", 1]], [[0, 0, "k"]], [["n", ["binary", "101"]], ["k", ["case", "m", 2, 1, "n"]]], "a3b-pair", "B",
                   [["canonical", "K0"], ["hash", "H0"], ["profile", "a3b-pair"]], ["A", "M"], [["h", "x"]]]).encode()
    for document in (LATER, dict(LATER, declarations=dict(m=2, a=1))):
        assert a2_export.export(document, *c.resolve(c.read(document))[:2]) == (want, digest(want))


# d(p) = let c = (case p of m.2(x) => x | m.0(y) => (case y of truth.1(z) => y, truth.0(q) => q) | else => k) in p, with the sites in no order. Each arm has its variable.
CHOICE = start(dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="c", sites=dict(
    x=["local", "d.a.b0"], a=["case_of", "s", "m", [[2, "x"], [0, "i"]], "e"], i=["case_of", "y", "truth", [[1, "z"], [0, "q"]], None], e=["literal", "k"],
    s=["local", "d.p"], c=["let", "a", "r"], y=["local", "d.a.b1"], z=["local", "d.a.b1"], q=["local", "d.i.b1"], r=["local", "d.p"])))),
               "a3b-pair", pool=dict(k=3, z=9, x=5), builtin_pool=[], declarations=[["m", 3]])


def choice():
    """The record of CHOICE by hand: an analysis has its subject, its choice, each arm's number and body in written order, and the else in a list."""
    d = ["d", ["p"], ["root", 5], [["x", ["local", "arm", 1, 0]], ["a", ["case_of", 4, "m", [[2, 0], [0, 2]], [3]]], ["i", ["case_of", 6, "truth", [[1, 7], [0, 8]], []]],
                         ["e", ["literal", "k"]], ["s", ["local", "param", 0]], ["c", ["let", 1, 9]], ["y", ["local", "arm", 1, 1]],
                         ["z", ["local", "arm", 1, 1]], ["q", ["local", "arm", 2, 1]], ["r", ["local", "param", 0]]]]
    return framed(["P2-2", framed(["P", 0, [d]]), [["m", 3]], [[0, 3, "k"]], [["k", ["natural", 3]]], "a3b-pair", "B",
                   [["canonical", "K0"], ["hash", "H0"], ["profile", "a3b-pair"]], ["A", "M"], [["h", "x"]]]).encode()


def printed(data, mode="production", plant=None):
    kept = []
    source, meta = a1_emit.emit(data, mode, plant, kept.append)
    assert len(kept) <= 1 and (meta["export"] == digest(kept[0]) if kept else meta["export"].startswith("none: ")), meta["export"]
    assert (source, meta) == a1_emit.emit(data, mode, plant), "the same product when nobody keeps the record"
    return kept[0] if kept else None, meta["export"]


# d(p) = g(o, p). g by rules: (m.2(truth.1(x)), option.0()) => x      (x, m.0()) => let s = y in g(s, x), with y = m.0(x)      (y, x) => <y, x>
RULE = start(dict(entry="d", definitions=dict(
    g=dict(parameters=["q", "r"], rules=[dict(patterns=[["con", "m", 2, [["con", "truth", 1, [["var", "x"]]]]], ["con", "option", 0, []]], body="a"),
                                         dict(patterns=[["var", "x"], ["con", "m", 0, []]], body="s"), dict(patterns=[["var", "y"], ["var", "x"]], body="t")],
           sites=dict(u=["local", "g.r2.x"], a=["local", "g.r0.x"], t=["tuple", ["v", "u"]], s=["let", "y", "k"], v=["local", "g.r2.y"], y=["case", "m", 0, "w"],
                      w=["local", "g.r1.x"], k=["call", "g", ["i", "j"]], j=["local", "g.r1.x"], i=["local", "g.s"])),
    d=dict(parameters=["p"], root="c", sites=dict(f=["local", "d.p"], e=["literal", "o"], c=["call", "g", ["e", "f"]])))),
             "a3b-pair", pool=dict(z=9, x=5, o=["case", "m", 3, 2, "z"]), builtin_pool=[], declarations=[["m", 3]])


def rule():
    """The record of RULE by hand: the rules are in the root's place, and a variable of a head is the rule's number and its number in that head."""
    g = ["g", ["q", "r"], ["rules", [[[["con", "m", 2, [["con", "truth", 1, [["var", "x"]]]]], ["con", "option", 0, []]], 1],
                                     [[["var", "x"], ["con", "m", 0, []]], 3], [[["var", "y"], ["var", "x"]], 2]]],
         [["u", ["local", "rule", 2, 1]], ["a", ["local", "rule", 0, 0]], ["t", ["tuple", [4, 0]]], ["s", ["let", 5, 7]], ["v", ["local", "rule", 2, 0]], ["y", ["case", "m", 0, 6]],
          ["w", ["local", "rule", 1, 0]], ["k", ["call", 0, [9, 8]]], ["j", ["local", "rule", 1, 0]], ["i", ["local", "let", 3]]]]
    d = ["d", ["p"], ["root", 2], [["f", ["local", "param", 0]], ["e", ["literal", "o"]], ["c", ["call", 0, [1, 0]]]]]
    return framed(["P2-2", framed(["P", 1, [g, d]]), [["m", 3]], [[1, 1, "o"]], [["z", ["natural", 9]], ["o", ["case", "m", 3, 2, "z"]]], "a3b-pair", "B",
                   [["canonical", "K0"], ["hash", "H0"], ["profile", "a3b-pair"]], ["A", "M"], [["h", "x"]]]).encode()


# Their record was frozen for the healthy start. In theirs a handle names no entry, and the image refuses the offer.
OTHERS = {"bad-unknown-mapped-target", "ZBadTarget"}


def frozen():
    """Each frozen start of E2 that the emitter prints has the frozen record, or no record and a reason. Never another record."""
    seen = Counter()
    for folder in ("E2-A2A", "E2-A2B"):
        for path in sorted((FROZEN / folder / "subjects").glob("*.p2")):
            data = (FROZEN / folder / "starts" / (path.stem + ".json")).read_bytes()
            try:
                record, said = printed(data)
            except ValueError:
                seen["not printed"] += 1
                continue
            equal = record == path.read_bytes()
            assert record is None or equal == (path.stem not in OTHERS), path
            seen["equal" if equal else "of another start" if record else said] += 1
    return seen


# The intake or the reader stops 39 bad starts.
SEEN = {"equal": 311, "of another start": 2, "none: printed without calls.py": 4, "not printed": 39}


# Wrong lowerings of HAND: what changes in the lowered tree, and who sees it if the printer gets that tree.
def edit(name, occ, **change):
    def wrong(definitions, nodes):
        at = {(definitions[n.definition].name, n.occ): i for i, n in enumerate(nodes)}
        i = at[name, occ]
        more = {k: v(nodes[i], at) for k, v in change.items()}
        return definitions, tuple(replace(n, **more) if j == i else n for j, n in enumerate(nodes))
    return wrong


def exchanged(name, occ):
    """Two children exchanged everywhere, their numbers too. So the tree is right in itself, only not this program's."""
    def wrong(definitions, nodes):
        other = json.loads(json.dumps(HAND))
        item = other["program"]["definitions"][name]["sites"][occ]
        below = item[-1] if isinstance(item[-1], list) else item
        below[-2:] = below[-1], below[-2]
        return c.resolve(c.read(other))[:2]
    return wrong


def dropped(definitions, nodes):
    """g, which nothing calls."""
    f = next(k for k, d in enumerate(definitions) if d.name == "g")
    assert f == len(definitions) - 1
    return definitions[:f], tuple(n for n in nodes if n.definition != f)


def moved(definitions, nodes):
    """h2 and b2 have each other's name."""
    names = {"h2": "b2", "b2": "h2"}
    return definitions, tuple(replace(n, occ=names.get(n.occ, n.occ)) if n.definition == 0 else n for n in nodes)


def other_definition(definitions, nodes):
    """t of f is moved to g."""
    return definitions, tuple(replace(n, occ="t2") if n.occ == "t" and definitions[n.definition].name == "f" else n for n in nodes)


def parameters(definitions, nodes):
    return tuple(replace(d, parameters=d.parameters[::-1]) if d.name == "f" else d for d in definitions), nodes


def root(definitions, nodes):
    i = next(i for i, n in enumerate(nodes) if n.occ == "e")
    return (replace(definitions[0], root=i), *definitions[1:]), nodes


def entry(definitions, nodes):
    """The names of d and g are exchanged."""
    names = {"d": "g", "g": "d"}
    return tuple(replace(d, name=names.get(d.name, d.name), parameters=tuple(p.replace(d.name + ".", names.get(d.name, d.name) + ".") for p in d.parameters))
                 for d in definitions), nodes


let_a = lambda n, at: at["d", "a"]
FAULTS = {
    "a local reads another let": (edit("d", "g2", binding=lambda n, at: n.binding - 1, binder_site=let_a), "record"),
    "a local reads the cell of another let, its binder site is right": (edit("d", "g2", binding=lambda n, at: n.binding - 1), "Export binder site"),
    "a local names another let, its cell is right": (edit("d", "g2", binder_site=let_a), "Export binder site"),
    "a local reads the other parameter": (edit("f", "u", binding=lambda n, at: 0), "record"),
    "two children of sub exchanged": (exchanged("d", "g"), "record"),
    "the same from above only": (edit("d", "g", args=lambda n, at: n.args[::-1]), "record"),
    "two slots exchanged": (exchanged("d", "b"), "record"),
    "two arguments exchanged": (exchanged("d", "g1"), "record"),
    "another callee": (edit("d", "g1", callee=lambda n, at: 2), "record"),
    "add for sub": (edit("d", "g", op=lambda n, at: "add"), "record"),
    "another literal": (edit("d", "h2", literal=lambda n, at: "x"), "record"),
    "another choice": (edit("d", "k", choice=lambda n, at: ("option", 1)), "record"),
    "another number": (edit("d", "k", choice=lambda n, at: ("truth", 0)), "record"),
    "a case without its choice": (edit("d", "k", choice=lambda n, at: ()), "Export form"),
    "an uncalled definition left out": (dropped, "Export definition names"),
    "two sites with each other's name": (moved, "record"),
    "a site with a name of its own": (other_definition, "Export site names"),
    "the parameters' names exchanged": (parameters, "record"),
    "another root": (root, "record"),
    "two definitions with each other's name": (entry, "Export site names"),
}


def of_analysis(**change):
    return edit("d", "a", **change)


# The same for CHOICE.
FAULTS3 = {
    "a local reads another cell than its arm's": (edit("d", "x", binding=lambda n, at: n.binding + 1), "Export binder site"),
    "a local outside the arms names the analysis": (edit("d", "s", binding=lambda n, at: 1, binder_site=lambda n, at: at["d", "a"]), "Export binder site"),
    "an inner path reads the inner variable": (edit("d", "z", binding=lambda n, at: n.binding + 1, binder_site=lambda n, at: at["d", "i"]), "record"),
    "a local names the inner analysis, its cell is right": (edit("d", "z", binder_site=lambda n, at: at["d", "i"]), "Export binder site"),
    "two arms with each other's number": (of_analysis(alternatives=lambda n, at: n.alternatives[::-1]), "record"),
    "two arms with each other's body": (of_analysis(args=lambda n, at: (n.args[0], n.args[2], n.args[1], n.args[3])), "record"),
    "the else as the first arm's body": (of_analysis(args=lambda n, at: (n.args[0], n.args[3], n.args[2], n.args[1])), "record"),
    "no else": (of_analysis(args=lambda n, at: n.args[:-1]), "record"),
    "an arm too few": (of_analysis(alternatives=lambda n, at: n.alternatives[:1], binders=lambda n, at: n.binders[:1]), "Export analysis"),
    "a variable too few": (of_analysis(binders=lambda n, at: n.binders[:1]), "Export analysis"),
    "another choice of an analysis": (of_analysis(choice=lambda n, at: ("truth",)), "record"),
    "an analysis without its choice": (of_analysis(choice=lambda n, at: ()), "Export analysis"),
}


def of_rules(change):
    return edit("g", "rules.", heads=lambda n, at: change([list(row) for row in n.heads]))


def swap(rows, a, b):
    """Two places (rule, parameter) exchanged."""
    rows[a[0]][a[1]], rows[b[0]][b[1]] = rows[b[0]][b[1]], rows[a[0]][a[1]]
    return tuple(map(tuple, rows))


def place(rows, r, j, **change):
    rows[r][j] = replace(rows[r][j], **change)
    return tuple(map(tuple, rows))


# The same for RULE.
FAULTS4 = {
    "a body reads its head's other variable": (edit("g", "u", binding=lambda n, at: n.binding - 1), "record"),
    "a body reads a cell that its head doesn't have": (edit("g", "j", binding=lambda n, at: n.binding + 1), "Export binder site"),
    "a body reads a parameter": (edit("g", "a", binding=lambda n, at: 0, binder_site=lambda n, at: 0), "Export binder"),
    "a body reads a let's cell as its head's": (edit("g", "i", binder_site=lambda n, at: at["g", "rules."]), "Export binder site"),
    "two heads exchanged": (of_rules(lambda h: (tuple(h[1]), tuple(h[0]), tuple(h[2]))), "record"),
    "two bodies exchanged": (edit("g", "rules.", args=lambda n, at: (n.args[2], n.args[1], n.args[0])), "record"),
    "a head left out": (of_rules(lambda h: tuple(map(tuple, h[1:]))), "Export rules"),
    "the last head left out": (of_rules(lambda h: tuple(map(tuple, h[:-1]))), "Export rules"),
    "a head more": (of_rules(lambda h: tuple(map(tuple, [*h, h[-1]]))), "Export rules"),
    "two places of a head exchanged": (of_rules(lambda h: swap(h, (2, 0), (2, 1))), "record"),
    "another number in a head": (of_rules(lambda h: place(h, 0, 0, tags=((h[0][0].tags[0][0], 1), h[0][0].tags[1]))), "record"),
    "another choice in a head": (of_rules(lambda h: place(h, 0, 0, choices=("m", "option"))), "record"),
    "the two tags of a head exchanged": (of_rules(lambda h: place(h, 0, 0, tags=h[0][0].tags[::-1], choices=h[0][0].choices[::-1])), "record"),
    "another name of a variable": (of_rules(lambda h: place(h, 0, 0, variable="y")), "record"),
    "a variable for an empty payload": (of_rules(lambda h: place(h, 1, 1, variable="y")), "record"),
    "a body in the rules' place": (edit("g", "rules.", op=lambda n, at: "tuple"), "Export site names"),
}


def faults(document=None, table=None):
    """For each fault: what the record alone says, and what stops the printer, if anything does."""
    document = document or HAND
    definitions, nodes, _ = c.resolve(c.read(document))
    good, said = a2_export.export(document, definitions, nodes)
    rows = []
    for name, (wrong, want) in (table or FAULTS).items():
        tree = wrong(definitions, nodes)
        assert tree != (definitions, nodes), name
        try:
            record, text = a2_export.export(document, *tree)
            alone = "record" if record and record != good and text != said else "NOTHING"
        except ValueError as e:
            alone = str(e)
        kept, resolve, asked = [], c._resolve, []
        c._resolve = lambda written, trace: asked.append(1) or (*tree, c.dependencies(*tree))
        try:
            c.emit(raw(document), "production", None, kept.append)
            whole = "record" if kept and kept[0] != good else "NOTHING"
        except Exception as e:  # some faults leave a tree that a later step can't even walk
            whole = type(e).__name__ + ": " + str(e)
        finally:
            c._resolve = resolve
        assert alone == want, (name, alone)
        assert whole != "NOTHING", name
        assert len(asked) == 1, "the printer and the record have one tree"
        rows.append((name, alone, whole))
    return rows


def refusals():
    """No record, and the manifest says why. The digest's place never holds a digest then."""
    b = FROZEN / "E2-A2B/starts"
    hexadecimal = set("0123456789abcdef")
    rows = {
        "the old route": (dict(HAND, program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="s", sites=dict(s=["local", "d.p"])))),
                               context=dict(HAND["context"], descriptors=dict(HAND["context"]["descriptors"], profile="b2-pair"))), "none: printed without calls.py"),
        "a profile of E1": (start(dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="s", sites=dict(s=["let", "t", "u"], t=["local", "d.p"], u=["local", "d.s"])))),
                                  "a1-add-pair", pool=dict(x=5), reading="metered"), "none: no P2 record for profile a1-add-pair"),
    }
    for name, (document, want) in rows.items():
        record, said = printed(raw(document))
        assert record is None and said == want and not set(said) <= hexadecimal, (name, said)
    plant, sources = next((p, s) for p, s in call_twins.STARTS.items() if p == "A435")
    path = next(p for p in sorted((HERE.parent / "frozen").rglob("starts/*.json")) if digest(p.read_bytes()) in sources.values())
    assert printed(path.read_bytes(), plant=plant) == (None, "none: a planted program")
    # The lowered tree has the name of an analysis's choice, so two that differ only there are two trees.
    written = lambda choice: c.WrittenDefinition("d", ("p",), "a", dict(a=["case_of", "s", choice, [[1, "t"], [0, "u"]], None], s=["local", "d.p"], t=["local", "d.a.b0"], u=["local", "d.p"]))
    one, two = (c.resolve((written(x),)) for x in ("m", "n"))
    assert one != two and [[n.choice for n in x[1] if n.op == "analysis"] for x in (one, two)] == [[("m",)], [("n",)]]
    return len(rows) + 1


def beside():
    """What comes from outside the tree is checked against it, and a program is never looked at."""
    definitions, nodes, _ = c.resolve(c.read(HAND))
    outside = {k: v for k, v in HAND.items() if k != "program"}
    good = a2_export.places(HAND["program"])
    assert a2_export.record(outside, good, definitions, nodes) == hand()
    name, sites = good[0]
    for wrong in (good[1:], good + [good[0]], [("x", sites), *good[1:]], [(name, sites[1:]), *good[1:]], [(name, sites + sites[:1]), *good[1:]],
                  [(name, ["x", *sites[1:]]), *good[1:]], [(name, [sites[0], *sites[:-1]]), *good[1:]]):
        try:
            a2_export.record(outside, wrong, definitions, nodes)
        except a2_export.Refused:
            raise AssertionError("a wrong place is no refusal")
        except ValueError as e:
            assert str(e) in ("Export definition names", "Export site names"), e
        else:
            raise AssertionError(wrong)


def files():
    """The program that writes the units also writes the record, beside the manifest with its digest."""
    with tempfile.TemporaryDirectory() as folder:
        for name, document, has in (("e2", HAND, True), ("e1", start(dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="s", sites=dict(s=["local", "d.p"])))),
                                                                    "b2-pair", pool=dict(x=5)), False)):
            source, out = Path(folder) / (name + ".json"), Path(folder) / name
            source.write_bytes(raw(document))
            frames = a1_bundle.generated(source.read_bytes())
            for more in ([], [x for f in frames for x in ("--frame", f + "=160")] + ["--fill-frame", "0"]):
                target = Path(str(out) + str(len(more)))
                argv, sys.argv = sys.argv, ["a1_bundle.py", str(source), str(target), "production", *more]
                try:
                    with redirect_stdout(io.StringIO()):
                        a1_bundle.main()
                finally:
                    sys.argv = argv
                manifest = json.loads((target / "manifest.json").read_bytes())
                assert ("sizing_only" in manifest) == (not more)
                assert (target / "export.p2").exists() == has
                assert (manifest["export"] == digest((target / "export.p2").read_bytes()) == manifest["subject"]) if has else manifest["export"].startswith("none: ")


if __name__ == "__main__":
    record, _ = printed(raw(HAND))
    assert record == hand(), "the hand record"
    seen = frozen()
    print(json.dumps(dict(seen)))
    assert seen == SEEN, seen
    assert printed(raw(CHOICE)) == (choice(), digest(choice())), "the hand record of an analysis"
    assert printed(raw(RULE)) == (rule(), digest(rule())), "the hand record of rules"
    for name, alone, whole in faults() + faults(CHOICE, FAULTS3) + faults(RULE, FAULTS4):
        print(f"{name}: {alone} | {whole}")
    later()
    beside()
    files()
    print(f"export shapes: {seen['equal']} frozen records, 4 by hand, {len(FAULTS) + len(FAULTS3) + len(FAULTS4)} wrong lowerings, {refusals()} kinds without a record: pass")