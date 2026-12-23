"""One site at both positions of a prim of E3 (EDITION.md E3-a) against the reference evaluator's streams. python -B e3_shared.py NEW_FOLDER

Hold the shared build and run slots and the memory cap. e3_shared.json has the starts, for each observer the SHA-256 of the evaluator's whole
stream, and for the short runs that of every scheduled stop: [selection, boundary, digest]. A row with `file` is a frozen start of the edition.
Without a build: the copies of a let, of a case, of an analysis and in the bodies of rules, the limit, and wrong copies, which `resolve` and the
export must see.
The twins are images whose runtime or table of first copies has an edited text."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine"), str(HERE.parent)]
import a1_emit
import a1_form
import a1_offer
import a1_order
import a2_export
import a2_subject
import calls
import shared

E3 = HERE.parent / "editions/E3"
RUNTIME, HEADER = "m1_runtime.c", "a1_analysis.h"
COUNTER, MIRROR = "r->im->visits+FIRST(r->im,i);", "    r->im->visits[i]=*v;"
SHAPE = "m1 child: Admission shape\n"
OTHER = "another stream"
# The later copies of a call and of an analysis, and that analysis' arms, as both-over-a-choice prints them
CALLED = '{"c","d.c",NULL,CALL,0,0,11,2,"d","f",1,0,8,args_10,formals_1,0,0,0,NULL,NULL},'
ARMS = 'static const arm arms_9[]={{1,2,"d.k.b0"}};'
TABLE = "static const size_t first[]={0,1,1,3};"  # of a literal or a parameter at both positions
TAGGED = ('{"k","d.k",NULL,CASE,0,0,5,2,"d",NULL,1,0,4,args_4,NULL,0,3,1,NULL,NULL},', '{"k","d.k",NULL,CASE,0,0,5,2,"d",NULL,1,0,4,args_4,NULL,0,3,0,NULL,NULL},')  # the later copy
TWO_SEARCHES = "first[]={0,1,2,3,4,5,6,6,8,9,10,11,11,13,14,15};", "first[]={0,1,2,3,4,5,6,6,8,9,10,11,11,13,14,10};"
# name, edits, start, exit, stderr, output
TWINS = [
    ("each copy has its own counter", [(RUNTIME, COUNTER, "r->im->visits+i;")], "add-parameter", 0, "", OTHER),
    ("the second copy doesn't get the number", [(RUNTIME, MIRROR, "    if (FIRST(r->im,i)==i) r->im->visits[i]=*v;")], "add-parameter", 0, "", OTHER),
    ("the copies are two sites", [("program.c", TABLE, "static const size_t first[]={0,1,2,3};")], "add-parameter", 0, "", OTHER),
    ("the copies are two sites, each with its literal", [("program.c", TABLE, "static const size_t first[]={0,1,2,3};")], "Gap01", 2, SHAPE, ""),
    ("the literal of the second copy is looked up at itself", [(RUNTIME, "e.box=r->literals[FIRST(r->im,i)];", "e.box=r->literals[i];")], "Gap01", 2, None, None),
    ("the first copy is the later one", [("program.c", TABLE, "static const size_t first[]={0,2,2,3};")], "add-parameter", 2, SHAPE, ""),
    ("a copy of another form", [("program.c", TABLE, "static const size_t first[]={0,1,1,1};")], "add-parameter", 2, SHAPE, ""),
    ("a copy of a copy", [("program.c", TABLE, "static const size_t first[]={0,0,1,3};")], "add-parameter", 2, SHAPE, ""),
    ("a copy of a case with another number", [("program.c", *TAGGED)], "shared-case", 2, SHAPE, ""),
    ("a copy of another site", [("program.c", TAGGED[0], TAGGED[0].replace('"d.k"', '"d.j"'))], "shared-case", 2, SHAPE, ""),
    ("a copy of a case with another choice", [("program.c", TAGGED[0], TAGGED[0].replace("NULL,0,3,1,NULL,", "NULL,0,2,1,NULL,"))], "shared-case", 2, SHAPE, ""),
    ("a copy of a call to another definition", [("program.c", CALLED, CALLED.replace('"f"', '"d"'))], "both-over-a-choice", 2, SHAPE, ""),
    ("a copy of an analysis with another arm", [("program.c", ARMS, ARMS.replace("{{1,", "{{0,"))], "both-over-a-choice", 2, SHAPE, ""),
    ("a copy of an analysis whose variable has another name", [("program.c", ARMS, ARMS.replace("d.k.b0", "d.k.b1"))], "both-over-a-choice", 2, SHAPE, ""),
    ("each copy of an analysis has its own counter", [(HEADER, COUNTER, "r->im->visits+i;")], "both-over-a-choice", 0, "", OTHER),
    ("the search of one definition as a copy of another's, under one name", [("program.c", TWO_SEARCHES[0], TWO_SEARCHES[1]), ("program.c", '"g.rules."', '"f.rules."')],
     "rules-alike-both-share", 2, SHAPE, ""),
    ("each copy of a let has its own counter", [(RUNTIME, COUNTER, "r->im->visits+i;")], "shared-let", 0, "", OTHER),
]


def program(sites, root="s"):
    return {"definitions": {"d": dict(parameters=["x"], root=root, sites=sites)}, "entry": "d"}


def written(p):
    return tuple(calls.WrittenDefinition(n, tuple(d["parameters"]), d["root"], d["sites"], True) for n, d in p["definitions"].items())


def reason(f, *a):
    try:
        f(*a)
    except (ValueError, IndexError) as e:
        return str(e)
    return "accepted"


def without_build(rows):
    report = []

    def case(name, seen, want):
        report.append(dict(case=name, differ={} if seen == want else dict(seen=seen, want=want)))
    X, P = ["local", "d.x"], lambda *a: ["prim", a[0], list(a[1:])]
    LET = dict(s=P("add", "l", "l"), l=["let", "a", "b"], a=X, b=P("sub", "c", "c"), c=["local", "d.l"])
    ARMS = dict(s=P("add", "k", "k"), k=["case_of", "a", "option", [[0, "u"], [1, "w"]], None], a=X, u=["local", "d.k.b0"], w=["local", "d.k.b1"])
    # The arms of one analysis have one cell. Two copies are no arms: both can be there at one time, so their cells differ.
    for name, sites, want in (("a let in a copy", LET, [2, 2, True]), ("the arms of an analysis in a copy", ARMS, [4, 2, True])):
        definitions, nodes, _ = calls.resolve(written(program(sites)))
        code = calls.lower(definitions, nodes, True)
        calls.verify_order(definitions, nodes, code, True)
        calls.form(definitions, nodes, code, tuple(d.cells for d in definitions), True)
        cells = [node.binding for node in nodes if node.op == "let"] + [b for node in nodes for b in node.binders]
        case(name, [len(cells), len(set(cells)), sum(bool(n.same) for n in nodes) > 0], want)
    definitions, nodes, _ = calls.resolve(written(program(LET)))
    order = [definitions[0].name + "." + n.occ for n in nodes[1:]]
    case("the order of the copies", order, ["d." + x for x in "a c c b l a c c b l s".split()])
    at = [i for i, n in enumerate(nodes) if n.occ == "c"]
    lets = [i for i, n in enumerate(nodes) if n.op == "let"]

    def seen(i, **change):
        wrong = (*nodes[:i], replace(nodes[i], **change), *nodes[i + 1:])
        return reason(shared.check, written(program(LET)), definitions, wrong)
    case("the tree as it is", seen(1), "accepted")
    case("a copy reads the binder of the other copy", seen(at[2], binding=nodes[lets[0]].binding, binder_site=lets[0]), "Shared binder of another copy")
    case("a copy reads another cell than its binder's", seen(at[2], binding=nodes[lets[0]].binding), "Shared binder")
    case("a copy that is not told of the first", seen(at[2], same=0), "Shared site")
    case("a copy that names a later copy", seen(at[0], same=at[1]), "Shared site")
    case("a copy of another form", seen(at[2], op="literal", literal="v", same=at[0]), "Shared form")

    # A case has its choice as a name and, in the tag, as numbers. Each copy has both.
    tagged = next(r["start"] for r in rows if r["start"]["start"] == "shared-case")
    source = calls.read(tagged)
    definitions, nodes, _ = calls.resolve(source)
    at = [i for i, n in enumerate(nodes) if n.op == "case"]
    case("the tags of the copies", [nodes[i].tag for i in at], [source[0].tags["k"]] * 2)
    for name, change in (("another number", dict(tag=(nodes[at[1]].tag[0], 0))), ("another choice", dict(choice=("b", 1))), ("no tag", dict(tag=()))):
        case("a copy of a case with " + name, reason(shared.check, source, definitions, (*nodes[:at[1]], replace(nodes[at[1]], **change), *nodes[at[1] + 1:])), "Shared form")
    case("the record of a shared case", a2_export.export(tagged, definitions, nodes)[0] == a2_subject.record(tagged), True)
    case("the export of a copy with another choice", reason(a2_export.export, tagged, definitions, (*nodes[:at[1]], replace(nodes[at[1]], choice=("a", 0)), *nodes[at[1] + 1:])),
         "Export copies that differ")

    # The copies of an analysis have the same arms, each with a cell of its own.
    chosen = next(r["start"] for r in rows if r["start"]["start"] == "both-over-a-choice")
    source = calls.read(chosen)
    definitions, nodes, _ = calls.resolve(source)
    at = [i for i, n in enumerate(nodes) if n.op == "analysis"]
    case("the arms of the copies", [len(at), len({nodes[i].alternatives for i in at}), len({b for i in at for b in nodes[i].binders})], [2, 1, 2])
    for name, change in (("another arm", dict(alternatives=(0,))), ("another choice", dict(choice=("option",))), ("no tag", dict(tag=()))):
        case("a copy of an analysis with " + name, reason(shared.check, source, definitions, (*nodes[:at[1]], replace(nodes[at[1]], **change), *nodes[at[1] + 1:])), "Shared form")
    case("the record of a shared choice", a2_export.export(chosen, definitions, nodes)[0] == a2_subject.record(chosen), True)

    # Two arms in one cell, and the second reads its variable. Only the place of a read says which arm's it is, in each copy for itself.
    paired = dict(chosen, program=program(ARMS))
    source = calls.read(paired)
    definitions, nodes, _ = calls.resolve(source)
    case("the tree of a shared choice with two arms", reason(shared.check, source, definitions, nodes), "accepted")
    case("the record of a shared choice with two arms", a2_export.export(paired, definitions, nodes)[0] == a2_subject.record(paired), True)
    twice = [i for i, n in enumerate(nodes) if n.op == "analysis"]
    last = max(i for i, n in enumerate(nodes) if n.occ == "w")
    for name, change, want in (("another cell", dict(binding=nodes[twice[0]].binders[0]), ("Shared binder", "Export binder site")),
                               ("the binder of the other copy", dict(binding=nodes[twice[0]].binders[0], binder_site=twice[0]), ("Shared binder", "Export binder site")),
                               ("a parameter", dict(binding=0, binder_site=0), ("accepted", "Export copies that differ"))):
        wrong = (*nodes[:last], replace(nodes[last], **change), *nodes[last + 1:])
        case("an arm of a copy reads " + name, (reason(shared.check, source, definitions, wrong), reason(a2_export.export, paired, definitions, wrong)), want)

    # The bodies by rules hang at one node, which is no site. A copy may read the variables of its own rule only.
    ruled = {r["start"]["start"]: r["start"] for r in rows if r["start"]["start"].startswith("rules-")}
    for name, d in ruled.items():
        definitions, nodes, _ = calls.resolve(calls.read(d))
        case("the record of " + name, a2_export.export(d, definitions, nodes)[0] == a2_subject.record(d), True)
    start = ruled["rules-share-a-choice"]
    source = calls.read(start)
    definitions, nodes, _ = calls.resolve(source)
    f = next(k for k, d in enumerate(definitions) if d.name == "f")
    case("the copies in the body of a rule", [nodes[i].occ for i in definitions[f].sites if nodes[i].same], "v0 i1 i2 i n c x1 k".split())
    root = nodes[definitions[f].root]
    last = max(i for i in definitions[f].sites if nodes[i].occ == "x1")
    x, v = (place.cell for place in root.heads[0])
    case("the variables of the head", (nodes[last].binding, nodes[last].binder_site == definitions[f].root, x != v), (x, True, True))
    for name, change, want in (("the head's other variable", dict(binding=v), ("Shared binder", "Export copies that differ")),
                               ("a cell that is no variable of this rule", dict(binding=v + 1), ("Shared binder", "Export binder site")),
                               ("a parameter", dict(binding=0, binder_site=0), ("accepted", "Export binder"))):
        wrong = (*nodes[:last], replace(nodes[last], **change), *nodes[last + 1:])
        case("a copy in a rule reads " + name, (reason(shared.check, source, definitions, wrong), reason(a2_export.export, start, definitions, wrong)), want)

    # The export folds the copies, and each must say the same.
    start = next(r["start"] for r in rows if r["start"]["start"] == "inner-literal")
    definitions, nodes, _ = calls.resolve(calls.read(start))
    case("the record of a shared operand", a2_export.export(start, definitions, nodes)[0] == a2_subject.record(start), True)
    last = max(i for i, n in enumerate(nodes) if n.op == "literal")
    for name, change, want in (("another literal", dict(literal="v2"), "Export copies that differ"), ("no word of the first", dict(same=0), "Export site names"),
                               ("the first of another site", dict(same=1 if nodes[last].same != 1 else 2), "Export copy of a site")):
        case("the export of a copy with " + name, reason(a2_export.export, start, definitions, (*nodes[:last], replace(nodes[last], **change), *nodes[last + 1:])), want)

    def nested(n):
        d = json.loads(json.dumps(start))
        d["program"] = program({**{f"m{k}": P("add", f"m{k+1}", f"m{k+1}") for k in range(n)}, f"m{n}": X}, "m0")
        d["selection"] = ["d", "m0", 1]
        return a1_offer.raw(d)
    case("ten levels", reason(a1_emit.emit, nested(10), "production"), "accepted")
    levels = {**{f"m{k}": P("add", f"m{k+1}", f"m{k+1}") for k in range(3000)}, "m3000": X}

    def halves(n, bodies):
        """A definition by rules, each of whose bodies has n levels."""
        sites = {f"r{r}m{k}": P("add", f"r{r}m{k+1}", f"r{r}m{k+1}") for r in range(bodies) for k in range(n)}
        return dict(parameters=["x"], rules=[dict(patterns=[["var", "y"]], body=f"r{r}m0") for r in range(bodies)], sites={**sites, **{f"r{r}m{n}": ["local", f"f.r{r}.y"] for r in range(bodies)}})
    d = nested(1)
    case("the copies of all bodies by rules count together", [shared.beyond([halves(15, r)]) for r in (1, 2)], [False, True])
    d = json.loads(d)
    d["program"]["definitions"].update(f=halves(15, 2))
    d["context"]["descriptors"]["profile"] = "a3b-pair"
    case("too many copies in the bodies of the rules", reason(a1_emit.emit, a1_offer.raw(d), "production"), "so many copies of a shared operand not supported yet")
    case("the count of the copies ends one beyond the limit", shared.copies("m0", levels), shared.LIMIT + 1)
    case("too many copies", reason(a1_emit.emit, nested(16), "production"), "so many copies of a shared operand not supported yet")
    case("so many levels that nobody could write the copies", reason(a1_emit.emit, nested(3000), "production"), "so many copies of a shared operand not supported yet")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("folder", type=Path, help="new folder for the builds and report.json, outside the repository")
    out = parser.parse_args().folder
    out.mkdir()
    began = time.perf_counter()
    build = a1_offer.workshop(out)[0]
    rows = json.loads((HERE / "e3_shared.json").read_bytes())
    for r in rows:
        if "file" in r:
            r["start"] = json.loads((E3 / r["file"]).read_bytes())
    report = without_build(rows)
    starts = {r["start"]["start"]: r for r in rows}

    def run(image, start, observer):
        return a1_offer.child(image, a1_emit.prepare(a1_offer.raw(start), observer)[1])
    with ThreadPoolExecutor(3) as pool:
        plans = [(n, mode) for n in starts for mode in ("development", "production")]
        made = dict(zip(plans, pool.map(lambda p: build(" ".join(p), starts[p[0]]["start"], p[1], []), plans)))
        jobs = [(n, m, o, None, None, digest) for n, m in plans for o, digest in starts[n]["streams"].items()]
        jobs += [(n, m, "ordinary", *stop) for n, m in plans for stop in starts[n]["stops"]]

        def go(job):
            n, mode, observer, selection, boundary, digest = job
            start = starts[n]["start"]
            if boundary:
                start = json.loads(json.dumps(start))
                start["context"]["schedule"] = dict(selection=selection, after=boundary, cause="timer")
            code, text, err, live = run(made[n, mode], start, observer)
            differ = {} if (code, err) == (0, "") else dict(exit=[code, err[-200:]])
            if hashlib.sha256(text.encode("utf-8")).hexdigest() != digest:
                differ["stream"] = text[-300:]
            if a1_form.misnamed(text):
                differ["names"] = a1_form.misnamed(text)
            want = a1_order.counts(start, list(map(json.loads, a1_offer.split(text))))
            differ.update({k: [v, live.get(k)] for k, v in want.items() if live.get(k) != v})
            return dict(case=" ".join(map(str, job[:5])), differ=differ), text
        done = list(pool.map(go, jobs))
        report += [row for row, _ in done]
        good = {job[0]: text for job, (row, text) in zip(jobs, done) if job[2] == "ordinary" and not job[4] and not row["differ"]}

        def twin(row):
            name, edits, n, code, err, want = row
            seen = run(build("twin " + name, starts[n]["start"], "development", edits), starts[n]["start"], "ordinary")
            differ = {}
            if seen[0] != code or err is not None and seen[2] != err:
                differ["exit"] = [code, seen[0], seen[2][-200:]]
            if want is not None and (seen[1] == good.get(n) or not seen[1] if want == OTHER else seen[1] != want):
                differ["stream"] = seen[1][-300:]
            return dict(case="twin " + name, differ=differ)
        report += pool.map(twin, TWINS)
    failed = [r["case"] for r in report if r["differ"]]
    summary = dict(seconds=round(time.perf_counter() - began, 1), images=len(plans) + len(TWINS), starts=len(starts), runs=len(jobs), twins=len(TWINS), failed=failed)
    (out / "report.json").write_text(json.dumps(dict(summary, rows=report), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for r in report:
        if r["differ"]:
            print("BAD", json.dumps(r, ensure_ascii=False)[:900])
    print(json.dumps(summary))
    return int(bool(failed))


if __name__ == "__main__":
    sys.exit(main())
