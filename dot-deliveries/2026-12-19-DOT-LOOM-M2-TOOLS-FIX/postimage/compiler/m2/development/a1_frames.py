"""Frames, the stack bound and the fill of programs with calls (A-1, B4b). No build, no decoder, no image of ours.

Run: python -B compiler/m2/development/a1_frames.py NEW_DIR
NEW_DIR is a fresh absolute path.

Parts:
  generated  which functions are printed, and so in the image, and what each calls, in order
  bound      the largest chain of frames, and its refusals
  finish     the bundler with measured frames: B, the fill, and every refusal
  fill       the printed fill before each call: the printer's check refuses it missing, doubled or misplaced
  compare    check_image.planned_frames and planned_bound on constructed records
  changed    one call of an image removed or sent elsewhere: each refuses, also where B stays
  reserve    check_image.planned_reserve: the bound, the fill and the margin within the image's stack
  entry      check_image.main calls all three, and the receipt keeps the stack numbers
Exit 0 when every case gives its expected result, 1 otherwise."""
from graphlib import CycleError
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine")]
import check_image as CI
import a1_bundle as A
import calls as C
from a1_emit import encode
from image import GateError


def program(**calls):
    """d0(p) is the entry. Each definition d takes p and returns its last call, or p: d0=["d1", "d1"]."""
    definitions = {}
    for name, callees in calls.items():
        sites = {"a": ["local", name + ".p"]}
        last = "a"
        for i, callee in enumerate(callees):
            sites["c%d" % i] = ["call", callee, [last]]
            last = "c%d" % i
        definitions[name] = dict(parameters=["p"], root=last, sites=sites)
    return encode(dict(context=dict(descriptors=dict(profile="b13-pair")), reading="metered",
                       program=dict(entry="d0", definitions=definitions)))


SINGLE = program(d0=[])
CHAIN = program(d0=["d1"], d1=["d2"], d2=[])
DIAMOND = program(d0=["d1", "d2", "d1"], d1=["d3"], d2=["d3"], d3=[])
# Nothing calls d2. It calls d3 and the entry, so the entry is printed twice.
UNUSED = program(d0=["d1"], d1=[], d2=["d0", "d3"], d3=["d1"])


def outcome(act, *, cycle_witness=False):
    """None, the refusal's record, or the text of another refusal."""
    try:
        act()
    except GateError as error:
        return {k: v for k, v in error.record.items() if k != "difference_path"}
    except ValueError as error:
        if cycle_witness and isinstance(error, CycleError):
            return {"cycle": error.args[1] if len(error.args) == 2 else None}
        return str(error)
    return None


def generated(report):
    one, two, three = "definition_1", "definition_2", "definition_3"
    for name, raw, want in (
            ("one definition", SINGLE, {"root": []}),
            ("a chain", CHAIN, {"root": [one], one: [two], two: []}),
            ("a diamond", DIAMOND, {"root": [one, two, one], one: [three], two: [three], three: []}),
            ("two that nothing calls", UNUSED, {"root": [one], "definition_0": [one], one: [], two: ["definition_0", three], three: [one]})):
        got = A.generated(raw)
        report(name, got == want, observed=got)


def bound(report):
    called = dict(root={"a", "b"}, a={"c"}, b=set(), c=set())
    for name, frames, want in (
            ("the longer chain", dict(root=100, a=16, b=32, c=24), 140),
            ("the larger callee", dict(root=100, a=16, b=64, c=24), 164),
            ("at the limit", dict(root=2**62, a=2**61, b=8, c=2**61 - 1), 2**63 - 1),
            ("past the limit", dict(root=2**62, a=2**61, b=8, c=2**61), "stack bound overflow at root")):
        seen = []
        refusal = outcome(lambda: seen.append(A.stack_bound(frames, called)))
        report(name, (refusal or seen[0]) == want, observed=refusal or seen[0])
    report("no calls", A.stack_bound(dict(root=224), dict(root=set())) == 224)
    refusal = outcome(lambda: A.stack_bound(dict(root=8, a=8), dict(root={"a"}, a={"root"})))
    report("a cycle", isinstance(refusal, str), observed=refusal)


def finish(report):
    sizes = dict(root=160, definition_1=176, definition_2=512)
    uncalled = dict(root=160, definition_0=168, definition_1=176, definition_2=184, definition_3=192)
    def run(raw, frames, fill, mode="development"):
        return A.finish(raw, mode, None, frames, fill)[1]
    for name, raw, frames, fill, mode, want in (
            ("one definition", SINGLE, dict(root=224), 0, "production", (224, 0)),
            ("production", CHAIN, sizes, 0, "production", (848, 0)),
            ("the fill covers a definition larger than root", CHAIN, sizes, 544, "development", (848, 512)),
            ("the uncalled count for the fill, not for B", UNUSED, dict(uncalled, definition_3=512), 544, "development", (336, 512))):
        meta = run(raw, frames, fill, mode)
        report(name, (meta["B"], meta["fill_bytes"]) == want and meta["frames"] == frames and meta["S_fill"] == fill
               and meta["calls"] == A.generated(raw)
               and "root_frame" not in meta and "sizing_only" not in meta, B=meta["B"], fill=meta["fill_bytes"])
    short = {k: v for k, v in sizes.items() if k != "definition_2"}
    for name, raw, frames, fill, mode, want in (
            ("a frame missing", CHAIN, short, 208, "development", "no frame for generated function definition_2"),
            ("root missing", SINGLE, {}, 0, "production", "no frame for generated function root"),
            ("one too many", CHAIN, dict(sizes, definition_3=8), 544, "development",
             "frame for a function that is not generated: definition_3"),
            ("no frame for an uncalled definition", UNUSED, {k: v for k, v in uncalled.items() if k != "definition_2"}, 208, "development",
             "no frame for generated function definition_2"),
            ("no frame for the entry as a callee", UNUSED, {k: v for k, v in uncalled.items() if k != "definition_0"}, 208, "development",
             "no frame for generated function definition_0"),
            ("a frame for an entry that nothing calls", CHAIN, dict(sizes, definition_0=160), 544, "development",
             "frame for a function that is not generated: definition_0"),
            ("a frame of 4,000", CHAIN, dict(sizes, definition_1=4000), 544, "development",
             "definition_1 frame reaches stack probe boundary"),
            ("a fill frame of 4,000", CHAIN, sizes, 4000, "development", "fill frame reaches stack probe boundary"),
            ("a frame of 0", CHAIN, dict(sizes, definition_1=0), 544, "development", "frame measurement of definition_1"),
            ("a frame that is true", CHAIN, dict(sizes, definition_1=True), 544, "development", "frame measurement of definition_1"),
            ("one number, as before", CHAIN, 160, 544, "development", "frame measurements"),
            ("a fill smaller than the largest", CHAIN, sizes, 511, "development", "fill measurement"),
            ("a fill sized by root", CHAIN, sizes, 192, "development", "fill measurement"),
            ("no fill in development", CHAIN, sizes, 0, "development", "fill measurement"),
            ("a fill in production", CHAIN, sizes, 544, "production", "fill measurement")):
        got = outcome(lambda: run(raw, frames, fill, mode))
        report(name, got == want, observed=got)


def fill(report):
    line = "A1_GUARD(stack_call,fill();)"
    data = json.loads(CHAIN)
    data["context"]["descriptors"]["profile"] = "b3-pair"
    data["program"]["definitions"] = {
        "d0": dict(parameters=["p"], root="r", sites=dict(x=["local", "d0.p"], y=["local", "d0.p"], r=["call", "d1", ["x", "y"]])),
        "d1": dict(parameters=["p", "q"], root="r", sites=dict(r=["local", "d1.q"]))}
    definitions, nodes, _ = C.resolve(C.read(data))
    code = C.lower(definitions, nodes)
    body = C.print_body(0, definitions[0], nodes, code[0], top=True)
    at = body.index(line)
    report("between the last emptying and the call", body[at - 1] == "frame[2]=(cell){0};"
           and body[at + 1] == "if(!definition_1(r,&f,3,pass)) goto stop; }", around=body[at - 4:at + 2])
    def check(lines):
        return outcome(lambda: C.verify_body(0, definitions[0], nodes, code[0], lines, top=True))
    without = body[:at] + body[at + 1:]
    report("as printed", check(body) is None)
    for name, lines, want in (
            ("removed", without, "Print stack fill"),
            ("doubled", body[:at] + [line] + body[at:], "Print O5 callee"),
            ("above the last emptying", without[:at - 1] + [line] + without[at - 1:], "Print O5 clear"),
            ("above the copy", without[:at - 3] + [line] + without[at - 3:], "Print O5 copy"),
            ("after the call", without[:at + 1] + [line] + without[at + 1:], "Print stack fill"),
            ("one more, after the call", body[:at + 2] + [line] + body[at + 2:], "Print instructions outside sequence"),
            ("another guard name", body[:at] + ["A1_GUARD(move_empty,fill();)"] + body[at + 1:], "Print stack fill"),
            ("another statement", body[:at] + ["A1_GUARD(stack_call,(void)0;)"] + body[at + 1:], "Print stack fill"),
            ("an empty line", body[:at] + [""] + body[at + 1:], "Print stack fill"),
            ("outside the guard", body[:at] + ["fill();"] + body[at + 1:], "Print stack fill")):
        got = check(lines)
        report(name, got == want, observed=got)
    for name, raw, calls in (("no call", SINGLE, 0), ("a diamond", DIAMOND, 5), ("the entry printed twice", UNUSED, 5)):
        texts = [A.bundle(raw, mode, None, size)[0]["program.c"].decode() for mode, size in (("development", 1), ("production", 0))]
        counts = [text.count(line) for text in texts]
        same = texts[0].replace("#define A1_FILL 1\n", "#define A1_FILL 0\n") == texts[1]
        report(name + ", in both builds", counts == [calls, calls] and same, observed=counts)


# Functions of 100 bytes each. The first is not generated, as a1_root.
def reserved(size):
    return dict(field="SizeOfStackReserve", **{"class": "compared"}, actual=size)


def record(frames, *calls, reserve=2 << 20):
    names = ["a1_root", *frames]
    spans = {name: [100 * i, 100 * i + 100] for i, name in enumerate(names)}
    edges = [dict(rva=spans[f][0] + 10 + i, kind="direct", operation=op, target_rva=spans[g][0]) for i, (f, op, g) in enumerate(calls)]
    return dict(status="MATCH", ranges=[dict(field="SizeOfStackCommit", **{"class": "compared"}, actual=4096), reserved(reserve)], owned_assembly={"program.o": dict(functions=spans, frames=dict(frames, a1_root=48), control_edges=edges)})


SIZES = dict(root=160, definition_1=176, definition_2=512)
CALLS = [("a1_root", "call", "root"), ("root", "call", "definition_1"), ("definition_1", "call", "definition_2")]
CHAINED = dict(root=["definition_1"], definition_1=["definition_2"], definition_2=[])


def compare(report):
    plan = dict(a1=dict(mode="production"))
    def frames(planned, image):
        return outcome(lambda: CI.planned_frames(plan, dict(frames=planned, S_fill=0), record(image)))
    def refusal(status, check, name, actual, expected):
        return dict(status=status, check=check, unit="program.o", symbol=name, actual=actual, expected=expected)
    short = {k: v for k, v in SIZES.items() if k != "definition_2"}
    for name, got, want in (
            ("every frame", frames(SIZES, SIZES), None),
            ("a definition 16 too large", frames(dict(SIZES, definition_1=192), SIZES), refusal("MISMATCH", "planned frame", "definition_1", 176, 192)),
            ("root 16 too large", frames(dict(SIZES, root=176), SIZES), refusal("MISMATCH", "planned frame", "root", 160, 176)),
            ("a planned definition is absent", frames(SIZES, short), refusal("INCOMPLETE", "planned frame is absent", "definition_2", None, 512)),
            ("an unplanned definition is there", frames(short, SIZES), refusal("INCOMPLETE", "unplanned generated function", "definition_2", 512, None)),
            ("an unplanned tenth definition is there", frames(SIZES, dict(SIZES, definition_10=8)), refusal("INCOMPLETE", "unplanned generated function", "definition_10", 8, None)),
            ("another function is not planned", frames(SIZES, dict(SIZES, definition_x=8, roots=8, a1_empty=16)), None)):
        report(name, got == want, observed=got)
    def chain(B, *calls, of=plan, planned=CHAINED, image=SIZES, backwards=False):
        made = record(image, *calls)
        if backwards:
            made["owned_assembly"]["program.o"]["control_edges"].reverse()
        return outcome(lambda: CI.planned_bound(of, dict(B=B, calls=planned), made))
    def listed(name, actual, expected):
        return refusal("MISMATCH", "planned calls", name, actual, expected)
    alone = dict(root=[], definition_1=[], definition_2=[])
    both = dict(alone, root=["definition_1", "definition_2"])
    twice = [CALLS[0], ("root", "call", "definition_2"), ("root", "call", "definition_1")]
    def off(actual, expected):
        return dict(status="MISMATCH", check="planned stack bound", unit="program.o", symbol="root", actual=actual, expected=expected)
    for name, got, want in (
            ("B over the chain", chain(848, *CALLS), None),
            ("B short by one function", chain(336, *CALLS), off(848, 336)),
            ("B too large", chain(864, *CALLS), off(848, 864)),
            ("the image lacks a call", chain(848, *CALLS[:2]), off(336, 848)),
            ("the image has one more call", chain(336, *CALLS[:2], ("definition_1", "call", "definition_2")), off(848, 336)),
            ("the same calls in another order", chain(672, *twice, planned=both), listed("root", ["definition_2", "definition_1"], both["root"])),
            ("the record lists the calls backwards", chain(672, CALLS[0], *reversed(twice[1:]), planned=both, backwards=True), None),
            ("a call after the last definition's end", chain(848, *CALLS, ("a1_empty", "call", "definition_2"), image=dict(SIZES, a1_empty=16)), None),
            ("a call planned once and made twice", chain(848, *CALLS, CALLS[2]), listed("definition_1", ["definition_2"] * 2, ["definition_2"])),
            ("a function without planned calls", chain(848, *CALLS, planned=dict(root=["definition_1"], definition_1=["definition_2"])), listed("definition_2", [], None)),
            ("a jump is not a call", chain(160, CALLS[0], ("root", "jmp", "definition_1"), planned=alone), None),
            ("a1_root is outside the chain", chain(160, CALLS[0], planned=alone), None),
            ("a plan without a1", chain(1, *CALLS, of={}), None)):
        report(name, got == want, observed=got)
    got = chain(848, *CALLS, ("definition_2", "call", "root"))
    report("the image's calls form a cycle", isinstance(got, str), observed=got)


# The frames and calls of eight built images, the same in both builds. Definition N is written N.
BUILT = dict(
    CB1=(dict(root=416, d1=224), dict(root=[1])),
    CA1=(dict(root=352, d1=176, d2=176), dict(root=[1, 2])),
    G18=(dict(root=512, d1=192, d2=176), dict(root=[2, 2, 1])),
    G01=(dict(root=336, d1=192), dict(root=[1])),
    CP1=(dict(root=304, d1=176), dict(root=[1])),
    G35=(dict(root=256, d1=224), dict(root=[1])),
    BIG=(dict(root=256, d1=560, d2=192), dict(root=[1], d1=[2, 2, 2])),
    UNUSED=(dict(root=256, d0=256, d1=176, d2=352, d3=256), dict(root=[1], d0=[1], d2=[0, 3], d3=[1])))


def fixture_bounds(frames, called):
    """Directly count the tiny fixture paths; None marks a reachable cycle."""
    def walk(f, path):
        if f in path:
            return None
        bounds = [walk(g, (*path, f)) for g in called[f]]
        return None if None in bounds else frames[f] + max(bounds, default=0)

    # The checker orders every function, even ones not called from root.
    return {f: walk(f, ()) for f in frames}


def cycle_in(got, called):
    cycle = got.get("cycle") if isinstance(got, dict) else None
    # TopologicalSorter gives dependency-to-dependent order, hence callee-to-caller.
    return (isinstance(cycle, list) and len(cycle) > 1 and cycle[0] == cycle[-1]
            and all(isinstance(caller, str) and callee in called.get(caller, ())
                    for callee, caller in zip(cycle, cycle[1:])))


def changed(report):
    plan = dict(a1=dict(mode="production"))
    full = lambda name: name.replace("d", "definition_")
    total = hidden = 0
    for program_name, (sizes, short) in BUILT.items():
        frames = {full(k): v for k, v in sizes.items()}
        planned = {full(k): ["definition_%d" % g for g in short.get(k, [])] for k in sizes}
        manifest = dict(B=fixture_bounds(frames, planned)["root"], calls=planned)
        def ask(calls):
            edges = [(f, "call", g) for f, callees in calls.items() for g in callees]
            return outcome(lambda: CI.planned_bound(plan, manifest, record(frames, ("a1_root", "call", "root"), *edges)),
                           cycle_witness=True)
        wrong = []
        count = same = 0
        for f, callees in planned.items():
            for i, callee in enumerate(callees):
                for to in (None, *(g for g in frames if g != callee)):
                    actual = dict(planned, **{f: callees[:i] + ([to] if to else []) + callees[i + 1:]})
                    got = ask(actual)
                    bounds = fixture_bounds(frames, actual)
                    if None in bounds.values():
                        want = "a cycle of changed call dependencies"
                        correct = cycle_in(got, actual)
                    else:
                        if bounds["root"] != manifest["B"]:
                            want = dict(check="planned stack bound", symbol="root", actual=bounds["root"], expected=manifest["B"])
                        else:
                            want = dict(check="planned calls", symbol=f, actual=actual[f], expected=callees)
                        want.update(status="MISMATCH", unit="program.o")
                        correct = got == want
                    count += 1
                    same += isinstance(got, dict) and got.get("check") == "planned calls"
                    if not correct:
                        wrong.append([f, i, to, got, want])
        total, hidden = total + count, hidden + same
        report(program_name, ask(planned) is None and not wrong and count, changes=count, same_bound=same, wrong=wrong)
    report("sixty changes, twenty-five with the same B", (total, hidden) == (60, 25), observed=[total, hidden])


def reserve(report):
    margin, two = 1 << 20, 2 << 20
    def ask(B, fill, size, rows=None, plan=dict(a1={})):
        seen = []
        ranges = [dict(field="SizeOfImage")] + ([reserved(size)] if rows is None else rows)
        refusal = outcome(lambda: seen.append(CI.planned_reserve(plan, dict(B=B, S_fill=fill), dict(ranges=ranges))))
        return refusal or seen[0]
    def numbers(B, fill, size):
        return dict(R=size, M=margin, B=B, S_fill=fill)
    def short(B, fill, size):
        return dict(status="INCOMPLETE", check="stack reserve", **numbers(B, fill, size))
    row = dict(status="INCOMPLETE", check="stack reserve row")
    trusted = dict(reserved(two), **{"class": "trusted"})
    for name, got, want in (
            ("equal to the reserve", ask(848, 544, margin + 1392), numbers(848, 544, margin + 1392)),
            ("one byte less", ask(848, 544, margin + 1391), short(848, 544, margin + 1391)),
            ("fits only without the fill", ask(848, 544, margin + 848), short(848, 544, margin + 848)),
            ("production at that reserve", ask(848, 0, margin + 848), numbers(848, 0, margin + 848)),
            ("a reserve below the margin", ask(848, 0, 4096), short(848, 0, 4096)),
            ("no row", ask(848, 0, two, rows=[]), row),
            ("two rows", ask(848, 0, two, rows=[reserved(two)] * 2), row),
            ("a row that was not compared", ask(848, 0, two, rows=[trusted]), row),
            ("a plan without a1", ask(848, 0, 0, plan={}), None),
            ("12,000 functions of 176 bytes", ask(2112000, 0, two), short(2112000, 0, two))):
        report(name, got == want, observed=got)


def entry(report, root):
    """main with stand-ins for the plan, the manifest and the decode."""
    symbols = {"program.o": dict(symbols=dict.fromkeys(["a1_root", *SIZES], "code"))}
    sound = dict(frames=SIZES, B=848, calls=CHAINED, S_fill=0)
    least = (1 << 20) + 848
    for name, manifest, size, want in (
            ("sound", sound, least, (0, "MATCH", None)),
            ("a wrong definition", dict(sound, frames=dict(SIZES, definition_1=192)), least, (1, "MISMATCH", "planned frame")),
            ("a wrong bound", dict(sound, B=336), least, (1, "MISMATCH", "planned stack bound")),
            ("a wrong call", dict(sound, calls=dict(CHAINED, root=["definition_1"] * 2)), least, (1, "MISMATCH", "planned calls")),
            ("a short reserve", sound, least - 1, (1, "INCOMPLETE", "stack reserve"))):
        image = record(SIZES, *CALLS, reserve=size)
        unit = image["owned_assembly"]["program.o"]
        unit["named_labels"] = {k: v[0] for k, v in unit["functions"].items()}
        stand = dict(read_plan=lambda *_: dict(a1=dict(mode="production"), objects=symbols), edition=lambda plan: manifest, decode=lambda *_: image)
        kept, real = sys.argv, {k: getattr(CI, k) for k in stand}
        receipt = root / (name.replace(" ", "-") + ".json")
        sys.argv = ["check_image.py", "plan", "0" * 64, str(root / "decode"), str(receipt)]
        try:
            for k, v in stand.items():
                setattr(CI, k, v)
            code = CI.main()
        finally:
            sys.argv = kept
            for k, v in real.items():
                setattr(CI, k, v)
        got = json.loads(receipt.read_bytes())
        stack = dict(R=size, M=1 << 20, B=848, S_fill=0) if code == 0 else None
        report(name, (code, got["status"], got.get("check")) == want and got.get("stack") == stack, observed=[code, got["status"], got.get("check")])


def main(argv):
    if len(argv) != 1:
        raise SystemExit(__doc__)
    root = Path(argv[0])
    if not root.is_absolute() or root.exists():
        raise SystemExit("NEW_DIR must be a fresh absolute path")
    root.mkdir(parents=True)
    result = dict(failed=[])

    def part(name):
        rows = result[name] = []
        def report(case, ok, **details):
            rows.append(dict(case=case, result="pass" if ok else "FAIL", **details))
            if not ok:
                result["failed"].append(name + "/" + case)
        return report
    for act in (generated, bound, finish, fill, compare, changed, reserve):
        act(part(act.__name__))
    entry(part("entry"), root)
    result["counts"] = {k: len(v) for k, v in result.items() if isinstance(v, list) and k != "failed"}
    print(json.dumps(result, indent=1))
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
