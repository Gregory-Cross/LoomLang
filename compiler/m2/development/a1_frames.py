"""Frames, the stack bound and the fill of programs with calls (A-1, B4b). No build, no decoder, no image of ours.

Run: python -B compiler/m2/development/a1_frames.py NEW_DIR
NEW_DIR is a fresh absolute path.

Parts:
  generated  which functions are printed, and so in the image, and what each calls, in order
  handed     the calls that the manifest names as handed over (E4)
  bound      the largest chain of frames, and its refusals
  finish     the bundler with measured frames: B, the fill, and every refusal
  fill       the printed fill before each call: the printer's check refuses it missing, doubled or misplaced
  compare    check_image.planned_frames and planned_bound on constructed records
  jumps      check_image.planned_jumps on constructed functions: which site jumps, which calls, and every way into the head (A-1c, A-3b), and the drivers (E4)
  changed    one call of an image removed or sent elsewhere: each gives the refusal derived for it, also where B stays
  reserve    check_image.planned_reserve: the bound, the fill and the margin within the image's stack
  entry      check_image.main calls all three, and the receipt keeps the stack numbers
  options    a1_bundle.main as run: a repeated --frame, --fill-frame or --plant refuses before any output; a plan that
             names a frame twice refuses in check_image.main
Exit 0 when every case gives its expected result, 1 otherwise."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine")]
import check_image as CI
import a1_bundle as A
import calls as C
from a1_emit import DEPTH, encode
from image import GateError, digest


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
    return encode(dict(context=dict(descriptors=dict(canonical="K0", hash="H0", profile="b13-pair")), reading="metered",
                       program=dict(entry="d0", definitions=definitions)))


SINGLE = program(d0=[])
CHAIN = program(d0=["d1"], d1=["d2"], d2=[])
DIAMOND = program(d0=["d1", "d2", "d1"], d1=["d3"], d2=["d3"], d3=[])
# Nothing calls d2. It calls d3 and the entry, so the entry is printed twice.
UNUSED = program(d0=["d1"], d1=[], d2=["d0", "d3"], d3=["d1"])
# The last call of a definition is its tail. LOOP jumps, MIXED calls itself and then jumps, PAIR is a mutual cycle.
LOOP = program(d0=["d0"])
MIXED = program(d0=["d0", "d0"])
PAIR = program(d0=["d1"], d1=["d0"])


def outcome(act):
    """None, the refusal's record, or the text of another refusal."""
    try:
        act()
    except GateError as error:
        return {k: v for k, v in error.record.items() if k != "difference_path"}
    except ValueError as error:
        return str(error)
    return None


def generated(report):
    one, two, three = "definition_1", "definition_2", "definition_3"
    for name, raw, want in (
            ("one definition", SINGLE, {"root": []}),
            ("a chain", CHAIN, {"root": [one], one: [two], two: []}),
            ("a diamond", DIAMOND, {"root": [one, two, one], one: [three], two: [three], three: []}),
            ("two that nothing calls", UNUSED, {"root": [one], "definition_0": [one], one: [], two: ["definition_0", three], three: [one]}),
            ("a self tail call is no call", LOOP, {"root": []}),
            ("an inner self call is one", MIXED, {"root": ["definition_0"], "definition_0": ["definition_0"]}),
            ("a mutual cycle", PAIR, {"root": [one], "definition_0": [one], one: ["definition_0"]})):
        got = A.generated(raw)
        report(name, got == want, observed=got)
    for name, raw, want in (("a chain", CHAIN, []), ("one jump", LOOP, ["root"]), ("the jump printed twice", MIXED, ["root", "definition_0"]), ("a mutual cycle", PAIR, [])):
        got = A.jumping(raw)
        report(name + ", functions that jump", got == want, observed=got)
    three = program(d0=["d1", "d2"], d1=["d1"], d2=["d2"])
    reads, real = [], A.generated
    A.generated = lambda raw: reads.append(raw) or real(raw)
    try:
        got = A.jumping(three)
    finally:
        A.generated = real
    report("two that jump, from one reading", (got, len(reads)) == ([one, two], 1), observed=[got, len(reads)])
    pair = json.loads(CHAIN)
    pair["context"]["descriptors"]["profile"] = "b3-pair"
    pair["program"]["definitions"]["d2"]["parameters"] = ["p", "q"]
    pair["program"]["definitions"]["d1"]["sites"]["c0"][2] = ["a", "a2"]
    pair["program"]["definitions"]["d1"]["sites"]["a2"] = ["local", "d1.p"]
    for name, raw, want in (("one definition", SINGLE, {}), ("a chain with a binary callee", encode(pair), {one: 1, two: 2})):
        got = {k: v["parameters"] for k, v in A.call_sites(raw).items() if k != "root"}
        report(name + ", parameters", got == want, observed=got)
    for name, raw, want in (
            ("one definition", SINGLE, {}), ("one jump", LOOP, dict(root=([2], []))),
            ("a call and a jump", MIXED, dict(root=([3], [[2, "definition_0"]]), definition_0=([3], [[2, "definition_0"]]))),
            ("a mutual cycle", PAIR, dict(root=([], [[2, one]]), definition_0=([], [[2, one]]), definition_1=([], [[4, "definition_0"]])))):
        got = {k: (v["jumps"], v["calls"]) for k, v in A.call_sites(raw).items()}
        report(name + ", sites", got == want, observed=got)
    # The binder of a let, then that of the arm around it, then the parameters from the last to the first.
    starts = {row["name"]: row["start"] for row in json.loads((HERE / "a1_jumps.json").read_bytes()) if "start" in row}
    for name, raw, want in (("one jump", LOOP, [[2, [0]]]), ("a call and a jump", MIXED, [[3, [0]]]), ("a mutual cycle", PAIR, []),
                            ("a let in an arm", encode(starts["last-owner"]), [[21, [4, 3, 2, 1, 0]]]), ("the second arm", encode(starts["three-ways"]), [[12, [2, 1, 0]], [17, [1, 0]]])):
        rows = A.call_sites(raw)
        got = rows["definition_1" if len(want) and want[0][0] > 9 else "root"]["releases"]
        report(name + ", releases before a jump", got == want, observed=got)
    # Out of a rule: first a place without a variable beside one with a variable, then two variables, a let and an arm, then the else, then a rule that binds nothing.
    ruled = {row["name"]: row["start"] for row in json.loads((HERE / "a1_rules.json").read_bytes()) if "start" in row}
    rows = A.call_sites(encode(ruled["jump-past-every-kind"]))
    got = [rows["root"]["match"], rows["definition_1"]["match"], rows["definition_1"]["releases"]]
    report("rules, releases before a jump", got == [None, 24, [[7, [2, 1, 0]], [14, [5, 4, 3, 2, 1, 0]], [17, [4, 3, 2, 1, 0]], [22, [1, 0]]]], observed=got)


def handed(report):
    """E4: the manifest names each call that is handed over, by its function, its site there, its name in the program and the definition called."""
    one, two = "definition_1", "definition_2"
    starts = {row["name"]: row["start"] for row in json.loads((HERE / "a1_hand.json").read_bytes())}
    older = json.loads(json.dumps(starts["pass-on"]))
    older["context"]["descriptors"]["profile"] = "a3b-pair"
    for name, start, want in (
            ("two that hand over", starts["pass-on"], [[one, 17, "f.n8", "g"], [two, 23, "g.n0", "f"]]),
            ("the entry makes its last call as root", starts["entry-in-it"], [["definition_0", 8, "d.n4", "f"], ["definition_0", 11, "d.n9", "h"], [one, 17, "f.n4", "d"]]),
            ("the same program in E3", older, None)):
        raw = encode(start)
        frames = {f: 304 for f in A.generated(raw)}
        meta = A.finish(raw, "production", None, frames, 0)[1]
        report(name + ", in the manifest", meta.get("hands") == want, observed=meta.get("hands"))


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
    for name, frames, called, want in (
            ("a cycle of two", dict(root=8, a=16), dict(root=["a"], a=["root"]), 32 * 24),
            ("a cycle of one", dict(root=100, a=16), dict(root=["a"], a=["a"]), 100 + 63 * 16),
            ("the larger of two cycles", dict(root=8, a=16, b=24), dict(root=["a", "b"], a=["a"], b=["b"]), 8 + 63 * 24),
            ("64 functions in a chain", dict(root=1, **{"f%d" % i: 1 for i in range(63)}), dict(root=["f0"], **{"f%d" % i: ["f%d" % (i + 1)] if i < 62 else [] for i in range(63)}), 64),
            ("70 functions in a chain", dict(root=1, **{"f%d" % i: 1 for i in range(69)}), dict(root=["f0"], **{"f%d" % i: ["f%d" % (i + 1)] if i < 68 else [] for i in range(69)}), 64)):
        total, walk = A.stack_walk(frames, called)
        report(name, total == want == sum(frames[f] for f in walk) and len(walk) <= 64 and walk[0] == "root"
               and all(b in called[a] for a, b in zip(walk, walk[1:])), observed=[total, len(walk)])
    # A driver stands between a call and the definition that has the frame. It adds its own bytes, the largest member counts, and it is no layer.
    frames = dict(root=8, definition_1=16, definition_2=40, definition_3=24, group_1=4)
    called = dict(root=["group_1"], definition_1=[], definition_2=["group_1"], definition_3=[], group_1=["definition_1", "definition_2", "definition_3"])
    total, walk = A.stack_walk(frames, called)
    report("a cycle through a driver", total == 8 + 63 * (4 + 40) == sum(frames[f] for f in walk) and sum(f != "group_1" for f in walk) == 64, observed=[total, len(walk)])
    # The member with the largest frame ends the chain, and a smaller one goes on: so it is the sum that counts.
    called.update(definition_2=[], definition_3=["group_1"])
    total, walk = A.stack_walk(frames, called)
    report("a cycle through the smaller member", total == 8 + 62 * (4 + 24) + 4 + 40 == sum(frames[f] for f in walk), observed=[total, len(walk)])
    refusal = outcome(lambda: A.stack_bound(dict(root=8, a=2**58), dict(root=["a"], a=["a"])))
    report("a cycle past the limit", refusal == "stack bound overflow at a", observed=refusal)


def deepest(report):
    """How many frames edition 3 may open, against `heaviest`, which counts from the root down. The room is 1,044,576 bytes."""
    room = (1 << 20) - 4000
    line = lambda n, size: (dict(root=1, **{"f%d" % i: size for i in range(n - 1)}), dict(root=["f0"], **{"f%d" % i: ["f%d" % (i + 1)] if i < n - 2 else [] for i in range(n - 1)}))
    for name, frames, called, want in (
            ("a cycle of one", dict(root=576, a=3000), dict(root=["a"], a=["a"]), 349),
            ("one byte too many", dict(root=577, a=3000), dict(root=["a"], a=["a"]), 348),
            ("the larger of two cycles", dict(root=3000, a=2000, b=3900), dict(root=["a", "b"], a=["a"], b=["b"]), 268),
            ("a cycle of two", dict(root=3000, a=3900, b=2000), dict(root=["a"], a=["b"], b=["a"]), 353),
            ("a large function on the way to a small cycle", dict(root=3000, a=3900, b=2500), dict(root=["a"], a=["b"], b=["b"]), 417),
            ("two large functions beside a small cycle", dict(root=576, a=3900, c=3900, b=2590), dict(root=["a", "b"], a=["c"], c=[], b=["b"]), 404),  # the root's sum stands still for one layer
            ("no calls", dict(root=224), dict(root=[]), 64),
            ("a cycle that nothing enters", dict(root=224, a=160), dict(root=[], a=["a"]), 64),
            ("a chain of 64", *line(64, 3000), 64),
            ("a chain of 70", *line(70, 3000), 70),
            ("a chain that doesn't fit", *line(400, 3000), 349)):
        got = A.deepest(frames, called)
        fits, over = (heaviest(frames, called, depth=got + k) for k in (0, 1))
        report(name, got == want and fits <= room and (over > room or over == fits), observed=[got, fits, over])
    deep = next(row["start"] for row in json.loads((HERE / "a1_jumps.json").read_bytes()) if row["name"] == "M1-1")  # calls itself, once in last place and once not
    frames = dict(root=576, definition_0=3000)
    plain = dict(deep, program=json.loads(MIXED)["program"], selection=["d0", "entry", 1], context=dict(deep["context"], descriptors=dict(deep["context"]["descriptors"], profile="a3a-pair")))
    for name, raw, want in (("edition 3", encode(deep), 349), ("edition 3 without analyses", encode(plain), 349), ("edition 1 keeps its number", MIXED, 64)):
        metas = [A.finish(raw, mode, None, frames, fill) for mode, fill in (("production", 0), ("development", 3000))]
        text = b"#define A1_DEPTH %d\n" % want
        report(name + ", in both modes", all(m["stack"]["D"] == want and m["B"] == 576 + (want - 1) * 3000 and all(b.count(text) == 1 for n, b in units.items() if n.endswith(".c")) and m["T"] == 1 + want * m["entry_cells"]
                                             for units, m in metas), observed=[m["stack"] and [m["stack"]["D"], m["B"], m["T"]] for _, m in metas])
    # The check of an image takes the number from the manifest.
    frames, called = dict(root=576, definition_1=3000), dict(root=["definition_1"], definition_1=["definition_1"])
    made = record(frames, ("a1_root", "call", "root"), ("root", "call", "definition_1"), ("definition_1", "call", "definition_1"))
    for D, want in ((349, None), (348, dict(status="MISMATCH", check="planned stack bound", unit="program.o", symbol="root", actual=576 + 347 * 3000, expected=576 + 348 * 3000))):
        got = outcome(lambda: CI.planned_bound(dict(a1={}), dict(B=576 + 348 * 3000, calls=called, stack=dict(D=D)), made))
        report("the image's bound at %d" % D, got == want, observed=got)


def finish(report):
    sizes = dict(root=160, definition_1=176, definition_2=512)
    uncalled = dict(root=160, definition_0=168, definition_1=176, definition_2=184, definition_3=192)
    def run(raw, frames, fill, mode="development"):
        return A.finish(raw, mode, None, frames, fill)[1]
    for name, raw, frames, fill, mode, want in (
            ("one definition", SINGLE, dict(root=224), 0, "production", (224, 0)),
            ("production", CHAIN, sizes, 0, "production", (848, 0)),
            ("the fill covers a definition larger than root", CHAIN, sizes, 544, "development", (848, 512)),
            ("the uncalled count for the fill, not for B", UNUSED, dict(uncalled, definition_3=512), 544, "development", (336, 512)),
            ("a jump adds no frame", LOOP, dict(root=256), 0, "production", (256, 0)),
            ("a self call fills the depth", MIXED, dict(root=256, definition_0=272), 0, "production", (256 + 63 * 272, 0))):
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


HELPERS = {name: [100000 + 100 * i, 100100 + 100 * i] for i, name in enumerate(("a1_step", "a1_open", "a1_receive", "a1_close", "a1_tail", "a1_jump", "a1_enter", "a1_match", "a1_select",
                                                                            "a1_return", "a1_release", "a1_abandon", "a1_project", "fill", "a1_hand", "a1_carry", "a1_lost", "a1_bind", "a1_move"))}


def record(frames, *calls, reserve=2 << 20):
    names = ["a1_root", *frames]
    spans = {name: [100 * i, 100 * i + 100] for i, name in enumerate(names)}
    edges = [dict(rva=spans[f][0] + 10 + i, kind="direct", operation=op, target_rva={**HELPERS, **spans}[g][0]) for i, (f, op, g) in enumerate(calls)]
    return dict(status="MATCH", ranges=[dict(field="SizeOfStackCommit", **{"class": "compared"}, actual=4096), reserved(reserve)], owned_assembly={"program.o": dict(functions=spans, frames=dict(frames, a1_root=48), control_edges=edges),
                                                        "m1_runtime.o": dict(functions=HELPERS, frames={}, control_edges=[], named_labels={k: v[0] for k, v in HELPERS.items()})})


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
        return outcome(lambda: CI.planned_bound(of, dict(B=B, calls=planned, stack=dict(D=DEPTH)), made))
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
    report("the image's calls form a cycle", got == off(21 * 848 + 160, 848), observed=got)


def listing(name, *lines):
    """A function's assembly. "?a1_step 3" is a call for site 3 with GCC's test after it, which leaves for .L9 if the helper says no."""
    out = []
    for line in lines:
        word, _, site = line.partition(" ")
        if not word.startswith("?"):
            out.append(line)
            continue
        out += ["movl $%s, %%r8d" % site] * bool(site) + ["call " + word[1:], "xorl $1, %eax", "testb %al, %al", "jne .L9"]
    return "\n%s:\n%s\n\t.seh_endproc\n" % (name, "\n".join(x if x.endswith(":") else "\t" + x.replace(" ", "\t", 1) for x in out))


def jumps(report):
    def ask(name, lines, sites, parameters=1, manifest=None, changed=None, ends="\n", releases=None, plant=None, match=None, hands=()):
        """The verdict on one function whose program has these sites. changed: the edges of the image, if they aren't the text's.
        releases: the cells that go before each jump, if they aren't cell 0, and none at site 7."""
        text = listing(name, *lines)
        spans = {name: [0, 1000], "definition_2": [2000, 2100]}
        targets = {"memset": 9000, "*%rax": 9100, "__mingw_fprintf": 9200, "memcpy": 9300, **{k: v[0] for k, v in HELPERS.items()}, **{k: v[0] for k, v in spans.items()}}
        edges = [dict(rva=i, operation="call", target_rva=targets[x.split("\t")[2]]) for i, x in enumerate(text.splitlines()) if x.startswith("\tcall\t")]
        made = dict(owned_assembly={"program.o": dict(functions=spans, control_edges=changed(edges) if changed else edges), "m1_runtime.o": dict(functions=HELPERS)})
        plan = dict(parameters=parameters, jumps=sites[0], calls=sites[1], match=match, hands=list(hands), releases=releases or [[site, [0] if site != 7 else []] for site in sites[0]])
        planned = [name] if sites[0] else []
        got = outcome(lambda: CI.planned_jumps(dict(a1=dict(plant=plant)), dict(jumps=planned if manifest is None else manifest), made,
                                               ("x:\n" + text + listing("definition_2", "ret")).replace("\n", ends), {name: plan}))
        return got["check"] if isinstance(got, dict) else got

    def put(lines, old, *new):
        assert lines.count(old) == 1, old
        i = lines.index(old)
        return [*lines[:i], *new, *lines[i + 1:]]
    # A branch: site 4 calls definition 2 and goes on, site 8 jumps, and the other way returns.
    stop = [".L9:", "movl $7, %ebx", "jmp .L8", ".L7:", "movq %rbx, %r8", "call a1_release", ".L8:", "testq %rax, %rax", "jne .L7", "call a1_abandon", "movl $0, %eax", "ret"]
    turn = ["?a1_tail 8", "movl $0, %r8d", "?a1_release", "?a1_jump 8", "jmp .L5"]
    work = ["?a1_enter 9", "?a1_step 3", "movl $9, %r8d", "call a1_select", "cmpl $0, %eax", "jne .L6", "?a1_step 4", "?definition_2 4", *turn, ".L6:", "?a1_step 5", "?a1_return 9", "ret"]
    one = ["?a1_receive", "call a1_close", ".L5:", *work, *stop]
    root = ["?a1_step 0", "nop", ".L5:", *work, *stop]
    planned = [8], [[4, "definition_2"]]
    plain = [x for x in one if x not in turn]
    two = put(put(one, "?a1_step 5", "?a1_tail 7", "?a1_jump 7", "jmp .L5"), "?a1_return 9")
    both = [7, 8], planned[1]
    site, sites, calls, way = "paid site of a jump", "planned jump sites", "planned call sites", "way after the transfer"
    entry, head = "entry sequence before the jump head", "way into the jump head"
    # A definition by rules: the search of node 2 stands at the head.
    search = ["movl $2, %r8d", "call a1_match", "testl %eax, %eax", "js .L9"]
    ruled = put(one, ".L5:", ".L5:", *search)
    still, start, before, found = [x for x in ruled if x not in turn], "first helper at the jump head", "helper before the search of the rules", "planned search of the rules"
    # The same, but both jumps leave through one instruction, and then through one call whose number comes from either way.
    shared = put(two, "?a1_jump 7", "?a1_jump 7", "jmp .L4", ".L5x:")
    shared = [x for i, x in enumerate(shared) if x != ".L5x:" and not (x == "jmp .L5" and shared[i - 1] == ".L5x:")]
    shared = put(shared, "jmp .L5", ".L4:", "jmp .L5")
    merged = put([x for x in two if x != "jmp .L5"], "?a1_jump 7", "movl $7, %r8d", "jmp .L4")
    merged = put(merged, "?a1_jump 8", "movl $8, %r8d", ".L4:", "?a1_jump", "jmp .L5")
    # A jump that releases cells 2, 1 and 0
    order = "order of the releases before a jump"
    first = ["movl $2, %r8d", "?a1_release", "movl $1, %r8d", "?a1_release"]
    three, freed = put(one, "?a1_tail 8", "?a1_tail 8", *first), dict(releases=[[8, [2, 1, 0]]])
    around = "testl %ebx, %ebx", "jne .L2"
    # What an image with a planted fault prints
    line = "call *%rax", "call __mingw_fprintf"
    # A call that is handed over, and a driver as GCC writes it without optimisation
    given = dict(releases=[[8, [0]]], hands=[8])
    over = ["?a1_receive", "call a1_close", ".L2:", "?a1_step 3", "?a1_tail 8", "movl $0, %r8d", "?a1_release", "?a1_hand 8", "movl $1, %eax", "jmp .L4", *stop[:-1], ".L4:", "ret"]
    driver = ["movq %r8, 32(%rbp)", "call a1_carry", ".L5:", "cmpq $4, 32(%rbp)", "jne .L6", "movl $4, %r8d", "call definition_2", "xorl $1, %eax", "testb %al, %al", "je .L7", "movl $0, %eax", "jmp .L8",
              ".L6:", "call a1_lost", "jmp .L8", ".L7:", "movq 144(%rcx), %rax", "movq %rax, 32(%rbp)", "cmpq $0, 32(%rbp)", "jne .L5", "movl $1, %eax", ".L8:", "ret"]
    turned = put(driver, "jne .L5", "je .L3", "jmp .L5", ".L3:")
    carry, answer, early, unread, driven = "carry of a driver", "answer at the end", "end before the transfer", "answer of a helper", ([], planned[1])
    gone_on = "call after a refusal"
    unheard = lambda call: ["movl $%s, %%r8d" % call.split()[-1]] * (" " in call) + ["call " + call.split()[0], "testb %al, %al", "je .L3", ".L3:"]  # goes on after a yes and after a no
    past, ended = ("testq %rcx, %rcx", "je .L5"), ("cmpq $0, 32(%rbp)", "je .L3")
    for name, got, want in (
            ("a definition with a call and a jump", ask("definition_1", one, planned), None),
            ("the entry function", ask("root", root, planned), None),
            ("CR LF line ends", ask("root", root, planned, ends="\r\n"), None),
            ("a definition of two", ask("definition_1", ["?a1_receive", *one], planned, parameters=2), None),
            ("a large frame, cleared at the entry", ask("definition_1", ["call memset", *one], planned), None),
            ("a large frame of the entry function", ask("root", ["call memset", *root], planned), None),
            ("a large frame cleared twice", ask("definition_1", ["call memset", "call memset", *one], planned), entry),
            ("a frame cleared after the first argument", ask("definition_1", put(one, "?a1_receive", "?a1_receive", "call memset"), planned), entry),
            ("a frame cleared at each turn", ask("definition_1", put(one, ".L5:", ".L5:", "call memset"), planned), "first helper at the jump head"),
            ("a frame cleared in a branch", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", "call memset"), planned), "clearing of the frame"),
            ("the same without a jump", ask("definition_1", put(plain, "?a1_step 5", "?a1_step 5", "call memset"), ([], planned[1])), "clearing of the frame"),
            ("no jump at all", ask("definition_1", plain, ([], planned[1])), None),
            ("rules with a jump", ask("definition_1", ruled, planned, match=2), None),
            ("rules without a jump", ask("definition_1", still, ([], planned[1]), match=2), None),
            ("a jump past the search", ask("definition_1", put(put(ruled, "?a1_enter 9", ".L2:", "?a1_enter 9"), "jmp .L5", "jmp .L2"), planned, match=2), way),
            ("no search where rules are planned", ask("definition_1", one, planned, match=2), start),
            ("no search and no jump where rules are planned", ask("definition_1", plain, ([], planned[1]), match=2), found),
            ("a search where no rules are planned", ask("definition_1", ruled, planned), start),
            ("a search where neither rules nor a jump are planned", ask("definition_1", still, ([], planned[1])), found),
            ("the search of another node", ask("definition_1", ruled, planned, match=3), found),
            ("a step before the search", ask("definition_1", put(still, "movl $2, %r8d", "?a1_step 3", "movl $2, %r8d"), ([], planned[1]), match=2), before),
            ("a second search", ask("definition_1", put(ruled, "js .L9", "js .L9", *search), planned, match=2), before),
            ("a search whose node nobody can read", ask("definition_1", put(ruled, "movl $2, %r8d"), planned, match=2), "site of a call"),
            ("a line printed before the search", ask("definition_1", put(still, ".L5:", ".L5:", *line), ([], planned[1]), match=2, plant="A9"), None),
            ("the variables of a head before a jump", ask("definition_1", put(ruled, "?a1_tail 8", "?a1_tail 8", *first), planned, match=2, **freed), None),
            ("two variables of a head change places", ask("definition_1", put(ruled, "?a1_tail 8", "?a1_tail 8", *first[2:], *first[:2]), planned, match=2, **freed), order),
            ("back to the search from a paid jump", ask("definition_1", put(ruled, "?a1_tail 8", "?a1_tail 8", "jmp .L5"), planned, match=2), head),
            ("into the search from a paid jump", ask("definition_1", put(put(ruled, "call a1_match", ".L2:", "call a1_match"), "?a1_tail 8", "?a1_tail 8", *search[:1], "jmp .L2"), planned, match=2), "step after a paid jump"),
            ("two sites that jump", ask("definition_1", two, both), None),
            ("two sites through one jump instruction", ask("definition_1", shared, both), None),
            ("two sites through one transfer", ask("definition_1", merged, both), None),
            ("one site printed twice", ask("definition_1", put(one, "?a1_tail 8", "testl %ebx, %ebx", "jne .L3", *turn, ".L3:", "?a1_tail 8"), planned), None),
            ("the other test of the answer", ask("definition_1", put(one, "?a1_jump 8", "movl $8, %r8d", "call a1_jump", "testb %al, %al", "je .L9"), planned), None),
            ("site 0 by exclusive or", ask("definition_1", put(put(one, "?a1_tail 8", "xorl %r8d, %r8d", "?a1_tail"), "?a1_jump 8", "xorl %r8d, %r8d", "?a1_jump"), ([0], planned[1])), None),
            ("a receive too few", ask("definition_1", one, planned, parameters=2), entry),
            ("a receive too many", ask("definition_1", ["?a1_receive", *one], planned), entry),
            ("no receive", ask("definition_1", one[1:], planned), entry),
            ("no jump where one is planned", ask("definition_1", plain, planned), sites),
            ("a jump where none is planned", ask("definition_1", one, ([], planned[1])), sites),
            ("a call where a jump is planned", ask("definition_1", put([x for x in one if x not in turn[1:]], "?a1_tail 8", "?a1_step 8", "?definition_1 8"), planned), calls),
            ("a jump where a call is planned", ask("definition_1", put(one, "?definition_2 4", "?a1_tail 4", "?a1_jump 4", "jmp .L5"), planned), sites),
            ("another jump besides the call", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", "?a1_tail 5", "?a1_jump 5", "jmp .L5"), planned), sites),
            ("a call of another definition", ask("definition_1", put(one, "?definition_2 4", "?definition_1 4"), planned), calls),
            ("a call for another site", ask("definition_1", put(one, "?definition_2 4", "?definition_2 5"), planned), calls),
            ("a jump for another site", ask("definition_1", put(one, "?a1_jump 8", "?a1_jump 4"), planned), sites),
            ("a jump for the site of the other jump", ask("definition_1", put(two, "?a1_jump 7", "?a1_jump 8"), both), site),
            ("a jump that has not paid", ask("definition_1", put(one, "?a1_tail 8"), planned), site),
            ("a jump paid as a step", ask("definition_1", put(one, "?a1_tail 8", "?a1_step 8"), planned), site),
            ("a step after a paid jump", ask("definition_1", put(one, "?a1_tail 8", "?a1_tail 8", "?a1_step 3"), planned), "step after a paid jump"),
            ("a site that nobody can read", ask("definition_1", put(one, "?a1_jump 8", "movq %rbx, %r8", "?a1_jump"), planned), "site of a call"),
            ("a site from before another call", ask("definition_1", put(one, "?a1_jump 8", "?a1_jump"), planned), "site of a call"),
            ("a call whose site nobody can read", ask("definition_1", put(one, "?definition_2 4", "?definition_2"), planned), "site of a call"),
            ("two sites through one transfer, one with the wrong number", ask("definition_1", put(merged, "movl $7, %r8d", "movl $8, %r8d"), both), site),
            ("a jump to the entry", ask("definition_1", put(put(one, "?a1_receive", ".L2:", "?a1_receive"), "jmp .L5", "jmp .L2"), planned), way),
            ("a jump past the first helper", ask("definition_1", put(put(one, "?a1_step 3", ".L2:", "?a1_step 3"), "jmp .L5", "jmp .L2"), planned), way),
            ("a jump inside the first helper's arguments", ask("definition_1", put(one, ".L5:", "leaq 8(%rbp), %rdx", ".L5:"), planned), way),
            ("no jump after the transfer", ask("definition_1", put(one, "jmp .L5"), planned), way),
            ("the answer read the wrong way", ask("definition_1", put(one, "?a1_jump 8", "movl $8, %r8d", "call a1_jump", "testb %al, %al", "jne .L9"), planned), way),
            ("the answer not read", ask("definition_1", put(one, "?a1_jump 8", "movl $8, %r8d", "call a1_jump"), planned), "answer of a helper"),
            ("into the head without a transfer", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", "testl %ebx, %ebx", "je .L5"), planned), head),
            ("a loop of its own", ask("definition_1", put(one, "?a1_step 5", ".L2:", "?a1_step 5", "testl %ebx, %ebx", "je .L2"), planned), "other way back"),
            ("a loop of its own without a jump", ask("definition_1", put(plain, "?a1_step 5", ".L2:", "?a1_step 5", "jmp .L2"), ([], planned[1])), "other way back"),
            ("a set closed after a paid jump", ask("definition_1", put(one, "?a1_tail 8", "?a1_tail 8", "call a1_close"), planned), "step after a paid jump"),
            ("a loop without a call", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", ".L2:", "testl %ebx, %ebx", "jne .L2"), planned), "other way back"),
            ("a loop without a call or a jump", ask("definition_1", put(plain, "?a1_step 5", ".L2:", "jmp .L2"), ([], planned[1])), "other way back"),
            ("a release that comes again", ask("definition_1", put(plain, "?a1_step 5", "?a1_step 5", ".L2:", "?a1_release 4", "testl %ebx, %ebx", "jne .L2"), ([], planned[1])), "other way back"),
            ("a step that comes again past a release without a number", ask("definition_1", put(plain, "?a1_step 5", ".L2:", "?a1_step 5", "movq %rbx, %r8", "call a1_release", "testl %ebx, %ebx", "jne .L2"), ([], planned[1])), "other way back"),
            ("a release that comes again past one without a number", ask("definition_1", put(plain, "?a1_step 5", "?a1_step 5", ".L2:", "?a1_release 4", "movq %rbx, %r8", "call a1_release", "testl %ebx, %ebx", "jne .L2"), ([], planned[1])), "other way back"),
            ("the entry function goes on at its head after a step", ask("root", put(root, "?a1_step 3", "?a1_step 3", "testl %ebx, %ebx", "jne .L5"), planned), "other way back"),
            ("a definition begins again after a step", ask("definition_1", [".L2:", *put(one, "?a1_step 3", "?a1_step 3", *around)], planned), "other way back"),
            ("a definition closes its arguments again", ask("definition_1", put(put(one, "call a1_close", ".L2:", "call a1_close"), "?a1_step 3", "?a1_step 3", *around), planned), "other way back"),
            ("three releases before a jump", ask("definition_1", three, planned, **freed), None),
            ("two releases change places", ask("definition_1", put(put(three, "movl $2, %r8d", "movl $5, %r8d"), "movl $1, %r8d", "movl $2, %r8d"), planned, releases=[[8, [2, 5, 0]]]), order),
            ("a release before a jump is left out", ask("definition_1", put(one, "?a1_tail 8", "?a1_tail 8", *first[2:]), planned, **freed), order),
            ("a release before a jump comes twice", ask("definition_1", put(one, "?a1_tail 8", "?a1_tail 8", *first, *first[2:]), planned, **freed), order),
            ("a release before a jump without a number", ask("definition_1", put(one, "?a1_tail 8", "?a1_tail 8", "movq %rbx, %r8", "?a1_release", *first[2:]), planned, **freed), order),
            ("another release before a jump, without a number", ask("definition_1", put(one, "?a1_tail 8", "?a1_tail 8", *first, "movq %rbx, %r8", "?a1_release"), planned, **freed), order),
            ("one of two ways to a jump releases less", ask("definition_1", put(one, "?a1_tail 8", "?a1_tail 8", "testl %ebx, %ebx", "jne .L3", *first[:2], ".L3:", *first[2:]), planned, **freed), order),
            ("a call that has not paid", ask("definition_1", put(one, "?a1_step 4"), planned), "a call and its payment"),
            ("a call that paid for another site", ask("definition_1", put(one, "?a1_step 4", "?a1_step 3"), planned), "a call and its payment"),
            ("a call that pays on one of two ways", ask("definition_1", put(one, "?a1_step 4", "testl %ebx, %ebx", "jne .L3", "?a1_step 4", ".L3:"), planned), "a call and its payment"),
            ("a call with another helper after its payment", ask("definition_1", put(one, "?definition_2 4", "movl $0, %r8d", "?a1_release", "?definition_2 4"), planned), "a call and its payment"),
            ("a line printed after the payment", ask("definition_1", put(one, "?definition_2 4", *line, "?definition_2 4"), planned, plant="A9"), None),
            ("a line printed after the cleanup", ask("definition_1", put(one, "call a1_abandon", *line, "call a1_abandon"), planned, plant="A9"), None),
            ("a line printed in a branch", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", *line), planned, plant="A9"), None),
            ("a line printed without a planted fault", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", *line), planned), "calls of the assembly"),
            ("a refused transfer goes back into the body", ask("definition_1", put(put(one, "?a1_step 4", ".L2:", "?a1_step 4"), "?a1_jump 8", "movl $8, %r8d", "call a1_jump", "testb %al, %al", "je .L2"), planned), "call after a refusal"),
            ("another call of the C library", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", "call memcpy"), planned), "calls of the assembly"),
            ("a printed line for a step", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", "call memset"), planned, changed=lambda e: [dict(x, target_rva=HELPERS["a1_step"][0]) if x["target_rva"] == 9000 else x for x in e]), "calls of the assembly"),
            ("a call of the fill after the payment", ask("definition_1", put(one, "?definition_2 4", "call fill", "?definition_2 4"), planned), None),
            ("a release without a number in the body", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", "movq %rbx, %r8", "call a1_release"), planned), "call after the cleanup"),
            ("a function without its cleanup", ask("definition_1", put(put(one, "jne .L7"), "call a1_release", "nop"), planned), "releases without a number"),
            ("a cleanup of one cell", ask("definition_1", put(one, "jne .L7", "nop"), planned), "releases without a number"),
            ("a cleanup that is no loop", ask("definition_1", put(put(one, "jmp .L8"), "jne .L7", "nop"), planned), "cleanup without a loop"),
            ("a release after the cleanup", ask("definition_1", put(one, "call a1_abandon", "call a1_abandon", "movl $0, %r8d", "call a1_release"), planned), gone_on),
            ("the projection released after the cleanup", ask("root", put(root, "call a1_abandon", "call a1_abandon", "movq $-1, %r8", "call a1_release", "call a1_project"), planned), None),
            ("the projection released in the cleanup", ask("root", put(root, "movq %rbx, %r8", "movq $-1, %r8", "call a1_release", "movq %rbx, %r8"), planned), "other way back"),
            ("a jump that takes more stack", ask("definition_1", put(one, "?a1_tail 8", "?a1_tail 8", "subq $16, %rsp"), planned), "stack pointer inside the body"),
            ("the stack pointer before the first call and at the end", ask("definition_1", ["pushq %rbp", "subq $240, %rsp", *put(one[:-1], "?a1_return 9", "?a1_return 9", "addq $240, %rsp", "popq %rbp"), "addq $240, %rsp", "popq %rbp", "ret"], planned), None),
            ("a cleanup that gives up in its loop", ask("definition_1", put(put(plain, "call a1_abandon"), "jne .L7", "call a1_abandon", "jne .L7"), ([], planned[1])), "other way back"),
            ("a cleanup without an end", ask("definition_1", put(plain, "jne .L7", "jmp .L7"), ([], planned[1])), "way without an end"),
            ("a small frame, cleared by a loop at the entry", ask("definition_1", [".L2:", "movups %xmm0, 48(%rbp,%rdx)", "cmpl %r9d, %edx", "jb .L2", *one], planned), None),
            ("a loop back to before the clearing", ask("definition_1", [".L2:", "movups %xmm0, 48(%rbp,%rdx)", *put(plain, "?a1_step 5", "?a1_step 5", "testl %ebx, %ebx", "jne .L2")], ([], planned[1])), "other way back"),
            ("a selection first in the loop", ask("definition_1", put(one, "?a1_enter 9"), planned), None),
            ("a return first in the loop", ask("definition_1", put(one, "?a1_enter 9", "?a1_return 9"), planned), "first helper at the jump head"),
            ("an image with another call than its text", ask("definition_1", one, planned, changed=lambda e: [dict(e[0], target_rva=HELPERS["a1_step"][0]), *e[1:]]), "calls of the assembly"),
            ("an image with a call more than its text", ask("definition_1", one, planned, changed=lambda e: [*e, dict(e[0], rva=999)]), "calls of the assembly"),
            ("a manifest without the jump", ask("definition_1", one, planned, manifest=[]), "planned jumps"),
            ("a manifest with a jump too many", ask("definition_1", plain, ([], planned[1]), manifest=["definition_1"]), "planned jumps"),
            ("a jump out of the function", ask("definition_1", put(one, "jmp .L5", "jmp a1_step"), planned), "jump to no label of the function"),
            ("no end", ask("definition_1", one[:-1], planned), "end without a return"),
            ("a call that is handed over", ask("definition_1", over, ([], []), **given), None),
            ("a paid call that ends the function on one of two ways", ask("definition_1", put(over, "?a1_tail 8", "?a1_tail 8", "movl $1, %eax", "testl %ebx, %ebx", "jne .L4"), ([], []), **given), early),
            ("the same after the release", ask("definition_1", put(over, "?a1_hand 8", "testl %ebx, %ebx", "jne .L4", "?a1_hand 8"), ([], []), **given), early),
            ("a refused payment that hands over", ask("definition_1", put(over, "?a1_tail 8", *unheard("a1_tail 8")), ([], []), **given), gone_on),
            ("a refused release that hands over", ask("definition_1", put(over, "?a1_release", *unheard("a1_release")), ([], []), **given), gone_on),
            ("a refused payment that jumps", ask("definition_1", put(one, "?a1_tail 8", *unheard("a1_tail 8")), planned), gone_on),
            ("a call that is also made when its payment is refused", ask("definition_1", put(one, "?a1_step 4", *unheard("a1_step 4")), planned), gone_on),
            ("a refused call that goes on", ask("definition_1", put(one, "?definition_2 4", *unheard("definition_2 4")), planned), gone_on),
            ("a paid call that the function does not make on one of two ways", ask("definition_1", put(one, "?a1_step 4", "?a1_step 4", *around, "movl $1, %eax", "ret", ".L2:"), planned), "end before a paid call"),
            ("a paid call that another step follows on one of two ways", ask("definition_1", put(one, "?a1_step 4", "?a1_step 4", "testl %ebx, %ebx", "jne .L6"), planned), "a call and its payment"),
            ("a refused step of an analysis that goes on", ask("definition_1", put(one, "?a1_enter 9", *unheard("a1_enter 9")), planned), gone_on),
            *(("a refused %s that goes on" % h, ask("definition_1", put(one, "?a1_step 5", *unheard(h + " 5"), "?a1_step 5"), planned), gone_on) for h in ("a1_open", "a1_bind", "a1_move")),
            ("a refused argument that goes on", ask("definition_1", put(one, "?a1_receive", *unheard("a1_receive")), planned), gone_on),
            ("a refused release in the body that goes on", ask("definition_1", put(one, "?a1_step 5", "?a1_step 5", *unheard("a1_release 4")), planned), gone_on),
            ("a refused step of the entry function before a release", ask("root", put(root, "?a1_return 9", *unheard("a1_return 9"), "?a1_release 0"), planned), gone_on),
            ("a definition that says yes after a refusal", ask("definition_1", put(one, "movl $0, %eax", "movl $1, %eax"), planned), answer),
            ("a refusal without its answer in a definition, on one of two ways", ask("definition_1", put(one, "movl $0, %eax", *around, "movl $0, %eax", ".L2:"), planned), answer),
            ("a paid call that goes to the cleanup without a refusal", ask("definition_1", put(over, "?a1_hand 8", "testl %ebx, %ebx", "jne .L9", "?a1_hand 8"), ([], []), **given), unread),
            ("a paid jump that goes to the cleanup without a refusal", ask("definition_1", put(one, "?a1_tail 8", "?a1_tail 8", "testl %ebx, %ebx", "jne .L9"), planned), unread),
            ("a refused hand over goes back into the body", ask("definition_1", put(over, "?a1_hand 8", "movl $8, %r8d", "call a1_hand", "testb %al, %al", "je .L2"), ([], []), **given), "call after a refusal"),
            ("no end after the hand over", ask("definition_1", put(over, "movl $1, %eax", ".L3:", "testl %ebx, %ebx", "jne .L3", "movl $1, %eax"), ([], []), **given), "way without an end"),
            ("a driver", ask("group_1", driver, driven), None),
            ("a driver with two ways that meet again", ask("group_1", put(driver, ".L5:", ".L5:", "testb %cl, %cl", "je .L2", "nop", ".L2:"), driven), None),
            ("a driver that tests its end the other way", ask("group_1", turned, driven), None),
            ("a driver without the carry", ask("group_1", put(driver, "call a1_carry"), driven), carry),
            ("the carry twice", ask("group_1", put(driver, "call a1_carry", "call a1_carry", "call a1_carry"), driven), carry),
            ("the carry at each turn", ask("group_1", put(put(driver, ".L5:"), "call a1_carry", ".L5:", "call a1_carry"), driven), carry),
            ("one of two ways goes past the carry", ask("group_1", put(driver, "call a1_carry", *past, "call a1_carry"), driven), carry),
            ("a way past the carry to a1_lost", ask("group_1", put(driver, "call a1_carry", *past[:1], "je .L6", "call a1_carry"), driven), carry),
            ("a way past the carry to the end", ask("group_1", put(turned, "call a1_carry", *ended, "call a1_carry"), driven), carry),
            ("the carry on each of two ways", ask("group_1", put(driver, "call a1_carry", "testq %rcx, %rcx", "je .L2", "call a1_carry", "jmp .L5", ".L2:", "call a1_carry"), driven), None),
            ("a refusal that may never end", ask("group_1", put(driver, "movl $0, %eax", ".L2:", "testq %rcx, %rcx", "jne .L2", "movl $0, %eax"), driven), "way without an end"),
            ("a refusal without its answer on one of two ways", ask("group_1", put(driver, "movl $0, %eax", "testq %rcx, %rcx", "jne .L8", "movl $0, %eax"), driven), answer),
            ("the answer of a1_lost written over", ask("group_1", put(driver, "call a1_lost", "call a1_lost", "movl $1, %eax"), driven), answer),
            ("a driver that says no at its end", ask("group_1", put(driver, "movl $1, %eax", "movl $0, %eax"), driven), answer),
            ("the same after the other test", ask("group_1", put(turned, "movl $1, %eax", "movl $0, %eax"), driven), answer)):
        report(name, got == want, observed=got)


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


def heaviest(frames, calls, f="root", depth=DEPTH):
    """The largest sum of frames over a chain of at most depth frames from f, f included. Top down over (function,
    frames left), each pair once; a1_bundle.stack_walk builds the same number bottom up, layer by layer."""
    memo = {}
    def best(g, left):
        if (g, left) not in memo:
            memo[g, left] = frames[g] + (max((best(h, left - 1) for h in calls[g]), default=0) if left > 1 else 0)
        return memo[g, left]
    return best(f, depth)


def changed(report):
    """Each change derives its refusal from its own calls, without check_image or stack_walk, in planned_bound's order:
    another B than the manifest's refuses first, at root, with both numbers; else the first list in name order that
    differs, which is the changed caller's, with the image's list and the planned one. A cycle has a bound (A-1c)."""
    plan = dict(a1=dict(mode="production"))
    full = lambda name: name.replace("d", "definition_")
    total = hidden = 0
    kinds = dict(bound=0, calls=0)
    movers = {}
    for program_name, (sizes, short) in BUILT.items():
        frames = {full(k): v for k, v in sizes.items()}
        planned = {full(k): ["definition_%d" % g for g in short.get(k, [])] for k in sizes}
        B = heaviest(frames, planned)
        manifest = dict(B=B, calls=planned, stack=dict(D=DEPTH))
        def ask(calls):
            edges = [(f, "call", g) for f, callees in calls.items() for g in callees]
            return outcome(lambda: CI.planned_bound(plan, manifest, record(frames, ("a1_root", "call", "root"), *edges)))
        wrong = []
        count = same = 0
        for f, callees in planned.items():
            for i, callee in enumerate(callees):
                for to in (None, *(g for g in frames if g != callee)):
                    calls = dict(planned, **{f: callees[:i] + ([to] if to else []) + callees[i + 1:]})
                    got = ask(calls)
                    check = got.get("check") if isinstance(got, dict) else got
                    count += 1
                    same += check == "planned calls"
                    bound = heaviest(frames, calls)
                    if bound != B:
                        kind, want = "bound", dict(check="planned stack bound", symbol="root", actual=bound, expected=B)
                        if f != "root":
                            movers[program_name + " " + f] = movers.get(program_name + " " + f, 0) + 1
                    else:
                        kind, want = "calls", dict(check="planned calls", symbol=f, actual=calls[f], expected=callees)
                    kinds[kind] += 1
                    if got != dict(status="MISMATCH", unit="program.o", **want):
                        wrong.append([f, i, to, kind, got])
        total, hidden = total + count, hidden + same
        report(program_name, ask(planned) is None and B == A.stack_bound(frames, planned) and not wrong and count,
               changes=count, same_bound=same, wrong=wrong)
    report("sixty changes, thirty-one with the same B", (total, hidden) == (60, 31), observed=[total, hidden])
    report("twenty-nine with another B, thirty-one with other calls", kinds == dict(bound=29, calls=31), observed=kinds)
    report("a change of a caller other than root moves B", movers == {"BIG definition_1": 6}, observed=movers)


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


STOP = [".L9:", "movl $7, %ebx", "jmp .L8", ".L7:", "movq %rbx, %r8", "call a1_release", ".L8:", "testq %rax, %rax", "jne .L7", "movl $0, %eax", "ret"]
TEXT = "".join(listing(name, *lines, *STOP) for name, lines in dict(root=["?a1_step 2", "?definition_1 2"], definition_1=["?a1_step 4", "?definition_2 4"], definition_2=["?a1_step 5"]).items()).encode()


def entry(report, root):
    """main with stand-ins for the plan, the manifest and the decode."""
    symbols = {"program.o": dict(symbols=dict.fromkeys(["a1_root", *SIZES], "code")), "m1_runtime.o": dict(symbols=dict.fromkeys(HELPERS, "code"))}
    sound = dict(frames=SIZES, B=848, calls=CHAINED, S_fill=0, jumps=[], stack=dict(D=DEPTH))
    least = (1 << 20) + 848
    for name, manifest, size, want in (
            ("sound", sound, least, (0, "MATCH", None)),
            ("a wrong definition", dict(sound, frames=dict(SIZES, definition_1=192)), least, (1, "MISMATCH", "planned frame")),
            ("a wrong bound", dict(sound, B=336), least, (1, "MISMATCH", "planned stack bound")),
            ("a wrong call", dict(sound, calls=dict(CHAINED, root=["definition_1"] * 2)), least, (1, "MISMATCH", "planned calls")),
            ("a missing jump", dict(sound, jumps=["root"]), least, (1, "MISMATCH", "planned jumps")),
            ("a call that isn't handed over", dict(sound, hands=[["definition_1", 4, "d1.c0", "d2"]]), least, (1, "MISMATCH", "planned calls handed over")),
            ("a short reserve", sound, least - 1, (1, "INCOMPLETE", "stack reserve"))):
        image = record(SIZES, *((f, "call", g) for f, own in (("a1_root", ["root"]), ("root", ["a1_step", "definition_1", "a1_release"]),
                                                              ("definition_1", ["a1_step", "definition_2", "a1_release"]), ("definition_2", ["a1_step", "a1_release"])) for g in own), reserve=size)
        unit = image["owned_assembly"]["program.o"]
        unit["named_labels"] = {k: v[0] for k, v in unit["functions"].items()}
        stand = dict(checked_file=lambda item: CHAIN if item == "source" else TEXT if item == "text" else b'{"outputs":{"program.s":"text"}}',
                     read_plan=lambda *_: dict(a1=dict(mode="production", source="source"), build=None, objects=symbols),
                     edition=lambda plan: manifest, decode=lambda *_: image)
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


def options(report, root):
    """a1_bundle.main as run, then check_image.main on a written plan. A repeated --frame is refused before the
    options become a map: equal or not, either way round, with or without --fill-frame, and before coverage. A
    repeated --fill-frame or --plant is refused too, equal or not, before any output (Rev2's O1)."""
    data = json.loads(CHAIN)
    data.update(pool={}, start="options", batch="a1", declarations=[])
    source = root / "options.json"
    source.write_bytes(encode(data))
    whole = ["root=160", "definition_1=176", "definition_2=512"]
    final = dict(B=848, frames=SIZES)
    twice = "more than one frame for "
    for case, (name, mode, frames, more, want) in enumerate((
            ("each once, final", "production", whole, ["--fill-frame", "0"], dict(final, S_fill=0, fill_bytes=0)),
            ("each once, final, development", "development", whole, ["--fill-frame", "544"], dict(final, S_fill=544, fill_bytes=512)),
            ("each once, sizing", "development", whole, [], dict(sizing_only=True, fill_bytes=512)),
            ("none, sizing", "development", [], [], dict(sizing_only=True, fill_bytes=1)),
            ("equal, final", "production", [*whole, "root=160"], ["--fill-frame", "0"], twice + "root"),
            ("smaller first, final", "production", ["root=160", *whole[1:], "root=176"], ["--fill-frame", "0"], twice + "root"),
            ("larger first, final", "production", ["root=176", *whole[1:], "root=160"], ["--fill-frame", "0"], twice + "root"),
            ("larger first, final, development", "development", ["definition_2=600", *whole], ["--fill-frame", "600"], twice + "definition_2"),
            ("equal, sizing", "development", [*whole, "definition_2=512"], [], twice + "definition_2"),
            ("smaller first, sizing", "development", [*whole, "definition_2=600"], [], twice + "definition_2"),
            ("larger first, sizing", "development", ["definition_2=600", *whole], [], twice + "definition_2"),
            ("equal, sizing, production", "production", [*whole, "root=160"], [], twice + "root"),
            ("twice, not generated", "production", [*whole, "definition_3=8", "definition_3=8"], ["--fill-frame", "0"], twice + "definition_3"),
            ("one missing", "production", whole[:2], ["--fill-frame", "0"], "no frame for generated function definition_2"),
            ("one too many", "production", [*whole, "definition_3=8"], ["--fill-frame", "0"], "frame for a function that is not generated: definition_3"),
            ("fill frame twice, equal", "development", whole, ["--fill-frame", "544", "--fill-frame", "544"], "more than one --fill-frame"),
            ("fill frame twice, smaller first", "development", whole, ["--fill-frame", "0", "--fill-frame", "544"], "more than one --fill-frame"),
            ("fill frame twice, larger first", "development", whole, ["--fill-frame", "544", "--fill-frame", "0"], "more than one --fill-frame"),
            ("fill frame twice, no frames", "development", [], ["--fill-frame", "544", "--fill-frame", "600"], "more than one --fill-frame"),
            ("plant twice, equal", "development", whole, ["--fill-frame", "544", "--plant", "A9", "--plant", "A9"], "more than one --plant"),
            ("plant twice, other", "development", whole, ["--fill-frame", "544", "--plant", "A9", "--plant", "A10"], "more than one --plant"),
            ("plant twice, sizing", "development", [], ["--plant", "A9", "--plant", "A10"], "more than one --plant"),
            ("plant before fill frame and frames", "production", [*whole, "root=160"], ["--fill-frame", "0", "--fill-frame", "0", "--plant", "A9", "--plant", "A9"], "more than one --plant"),
            ("fill frame before frames", "production", [*whole, "root=160"], ["--fill-frame", "0", "--fill-frame", "0"], "more than one --fill-frame"))):
        out = root / ("options-%d" % case)
        argv = [str(source), str(out), mode, *(x for f in frames for x in ("--frame", f)), *more]
        kept, sys.argv = sys.argv, ["a1_bundle.py", *argv]
        try:
            got = outcome(A.main)
        finally:
            sys.argv = kept
        made = json.loads((out / "manifest.json").read_bytes()) if (out / "manifest.json").exists() else None
        if isinstance(want, str):
            ok = got == want and not out.exists()
        else:
            ok = got is None and made is not None and all(made.get(k) == v for k, v in want.items()) and ("B" in made) != ("sizing_only" in made)
        report(name, ok, observed=got if got is not None else made and {k: made[k] for k in ("B", "frames", "S_fill", "fill_bytes", "sizing_only") if k in made})
    for name, members in (("equal", (160, 160)), ("smaller first", (160, 176)), ("larger first", (176, 160))):
        plan = ('{"format":"m1-machine-plan-1","a1":{"frames":{"root":%d,"root":%d},"S_fill":0}}\n' % members).encode()
        path, receipt = root / ("plan-%d-%d.json" % members), root / ("plan-%d-%d-receipt.json" % members)
        path.write_bytes(plan)
        kept, sys.argv = sys.argv, ["check_image.py", str(path), digest(plan), str(root / "decode"), str(receipt)]
        try:
            code = CI.main()
        finally:
            sys.argv = kept
        got = json.loads(receipt.read_bytes())
        want = dict(status="INCOMPLETE", check="duplicate JSON member", member="root", plan_sha256=digest(plan))
        report("a plan names root twice, " + name, code == 1 and {k: v for k, v in got.items() if k != "content"} == want, observed=got)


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
    for act in (generated, handed, bound, deepest, finish, fill, compare, jumps, changed, reserve):
        act(part(act.__name__))
    entry(part("entry"), root)
    options(part("options"), root)
    result["counts"] = {k: len(v) for k, v in result.items() if isinstance(v, list) and k != "failed"}
    print(json.dumps(result, indent=1))
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
