"""The emitter's C text beside that of a second writer (layout_writer.py), byte for byte. No build, no image, nothing runs.
Run: python -B compiler/m2/development/layout_writer_test.py             some seconds
     python -B compiler/m2/development/layout_writer_test.py --faults    under a minute: slips in the emitter, each must be noticed

The programs: the sets of editions 3 and 4, the starts of a1_hand.json, the shelf, and the five of layout_writer_test.json, which try what
those have seldom or never. Each is written for two numbers of open calls. A difference says "look", not "wrong": layout_writer.py says why.

Who changes the emitter's text on purpose changes three things in this order: the rule in ../machine/LAYOUT.md, then layout_writer.py by that
rule, then the emitter, and runs this test. Never copy lines of the emitter into the writer: then they agree and say nothing."""
from collections import Counter
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent / "machine"), str(HERE)]
import a1_emit
import a2_export
import a2_subject
import arms
import calls
import layout_writer
import shared

sys.setrecursionlimit(20000)
REPORTS = b"m1_status root(run *r) { (void)r; return M1_INVALID; }"
DEPTHS = 64, 130
# What there must be at least, for each number of open calls. More is no fault.
LEAST = {
    "texts of edition 3's set": 233, "texts of edition 4's set": 703, "texts of the hand-over starts": 101,
    "texts of the shelf": 25, "texts of the kept programs": 5,
    "programs that only report, not asked": 54, "documents without a text, not asked": 270,
    "with a jump": 40, "with a call that is handed over": 100, "with a group of three": 1,
    "with the entry printed twice": 4, "where only definition_0 hands over": 1,
    "with a site at two places": 50, "with rules": 80, "with a screened operand": 60,
    "with one analysis in another's subject": 5, "whose tables grow with the depth": 20}


def documents():
    line = lambda start: (json.dumps(start, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
    for path in sorted((HERE.parent / "editions/E3/tests/documents").glob("*.json")):
        yield "edition 3's set", path.stem, path.read_bytes()
    for i, raw in enumerate((HERE.parent / "editions/E4/tests/starts.jsonl").read_bytes().split(b"\n")[:-1], 1):
        yield "edition 4's set", f"line {i}", raw + b"\n"
    for row in json.loads((HERE / "a1_hand.json").read_text(encoding="utf-8")):
        yield "the hand-over starts", row["name"], line(row["start"])
    for row in json.loads((HERE / "layout_writer_test.json").read_text(encoding="utf-8")):
        yield "the kept programs", row["name"], line(kept_start(row))
    shelf, examples = runpy.run_path(str(ROOT / "examples/run.py")), ROOT / "examples"
    for row in json.loads((examples / "catalogue.json").read_text(encoding="utf-8")):
        template, _ = shelf["read"](examples / row["name"] / "program.json", row["program_sha256"])
        answers, _ = shelf["read"](examples / row["name"] / "answers.json", row["answers_sha256"])
        value, _ = shelf["read"](examples / row["name"] / answers[0]["input"], answers[0]["sha256"])
        for profile in ("a4-pair",) if row.get("profile") == "a4-pair" else ("a3b-pair", "a4-pair"):
            yield "the shelf", f"{row['name']} {profile}", shelf["raw"](shelf["make_start"](template, row["kind"], value, profile)[0])


def kept_start(row):
    descriptors = dict(canonical="K0", hash="H0", profile=row["profile"])
    context = dict(admission="A", admission_map="M", build="B", program="P", export="b", scope="serial-root",
                   schedule="no-external-interruption", descriptors=descriptors)
    pool = dict(e=["tuple", []], none=["case", "option", 2, 0, "e"], zero=0, one=1, two=2)
    return dict(batch="L", start=row["name"], selection=[row["program"]["entry"], "", 1], admissions=dict(h="one"),
                offered=["h"], builtin_pool=["e", "none"], grant=dict(W=1000, C=1000), context=context, pool=pool,
                declarations=row["declarations"], program=row["program"])


def emitted(raw, depth):
    """The emitter's text, None if its image only reports, or the reason why there is none."""
    try:
        text = calls.emit(raw, "production", depth=depth)[0]
    except ValueError as fault:
        return str(fault)
    return None if REPORTS in text else text


def second(raw, depth):
    start = json.loads(raw)
    subject = hashlib.sha256(a2_subject.record(start)).hexdigest()
    return layout_writer.write(start, subject, depth)


def kinds(raw):
    """What of the page's rules this program tries. Counted on the writer's side, whose text is equal."""
    plan, deeper = (layout_writer.Plan(json.loads(raw), depth) for depth in (64, 65))
    members = Counter(plan.group.values())
    found = {
        "with a jump": plan.jumps,
        "with a call that is handed over": plan.handed,
        "with a group of three": max(members.values(), default=0) > 2,
        "with the entry printed twice": plan.entry_twice,
        "where only definition_0 hands over": 0 in plan.handing,
        "with a site at two places": len(set(plan.first)) < len(plan.first),
        "with rules": layout_writer.ruled(plan),
        "with a screened operand": plan.screened(),
        "with one analysis in another's subject": any(layout_writer.nesting(tree.root)[2] > 1 for tree in plan.trees),
        "whose tables grow with the depth": plan.tables != deeper.tables}
    return [kind for kind, there in found.items() if there]


def first_difference(one, other):
    pairs = zip(one.decode().split("\n"), other.decode().split("\n"))
    for i, (a, b) in enumerate(pairs, 1):
        if a != b:
            return f"line {i}: the emitter has {a[:150]!r}, the writer {b[:150]!r}"
    return "one text ends before the other"


def compare(starts):
    failed, tried = 0, {}
    for depth in DEPTHS:
        count = Counter()
        for at, (origin, name, raw) in enumerate(starts):
            text = emitted(raw, depth)
            if type(text) is not bytes:
                count["documents without a text, not asked" if text else "programs that only report, not asked"] += 1
                continue
            if (mine := second(raw, depth)) != text:
                failed += 1
                print(f"DIFFERENT with {depth} open calls: {origin}, {name}: {first_difference(text, mine)}")
                continue
            count["texts of " + origin] += 1
            if at not in tried:
                tried[at] = kinds(raw)
            count.update(tried[at])
        missing = [kind for kind, least in LEAST.items() if count[kind] < least]
        failed += len(missing)
        print(f"{depth} open calls: " + ", ".join(f"{count[kind]} {kind}" for kind in LEAST))
        for kind in missing:
            print(f"TOO FEW: {count[kind]} {kind}, wanted {LEAST[kind]}")
    print(f"layout writer: {failed} wrong")
    return failed


# The slips of --faults. Each puts another function in the place of one of the emitter's, so no text of the emitter stands here.

def nodes_after(change):
    """The tree of rows, with this change made to it."""
    def slip(old):
        def resolve(written, trace):
            definitions, nodes, order = old(written, trace)
            return definitions, tuple(change(definitions, nodes)), order
        return resolve
    return calls, "_resolve", slip


def each_node(change):
    return nodes_after(lambda definitions, nodes: (change(node) for node in nodes))


def other_callee(definitions, nodes):
    width = lambda f: len(definitions[f].parameters)
    for node in nodes:
        others = range(len(definitions)) if node.op == "call" else ()
        same = [f for f in others if f != node.callee and width(f) == width(node.callee)]
        yield replace(node, callee=same[-1]) if same else node


def rules_backwards(definitions, nodes):
    nodes = list(nodes)
    for i, node in enumerate(nodes):
        if node.op == "rules":
            nodes[i] = replace(node, args=node.args[::-1], heads=node.heads[::-1])
            for k, body in enumerate(nodes[i].args, 1):
                nodes[body] = replace(nodes[body], position=k)
    return nodes


def parameters_forwards(old):
    def lower_body(f, definition, nodes, top, last=False):
        code, count = list(old(f, definition, nodes, top, last)), len(definition.parameters)
        for i, (action, _) in enumerate(code):
            if action in ("move", "return"):
                code[i + 1:i + 1 + count] = reversed(code[i + 1:i + 1 + count])
        return tuple(code)
    return lower_body


def names_from_0(old):
    less = lambda name: re.sub(r"(?:^|(?<=\.))t(\d+)$", lambda x: f"t{int(x[1]) - 1}", name)
    return lambda *args, **more: [less(name) for name in old(*args, **more)]


def lets_not_screened(old):
    def screened(definitions, nodes):
        found = old(definitions, nodes)
        return None if found is None or nodes[nodes[found].parent].op == "let" else found
    return screened


def fewer_ways(old):
    def groups(definitions, nodes, called):
        plan, handing = old(definitions, nodes, called)
        inside = lambda g: tuple(way for way in g.ways if nodes[way[0]].definition in g.members)
        return {f: replace(g, ways=inside(g) or g.ways) for f, g in plan.items()}, handing
    return groups


def no_successors(old):
    def frames(definitions, nodes, last):
        waits, after = old(definitions, nodes, last)
        return waits, after and [(f,) for f in range(len(after))]
    return frames


def other_order(old):
    return lambda item: old(item)[::-1] if item[:2] == ["prim", "sub"] else old(item)


def first_parameter(node):
    return replace(node, binding=0, binder_site=0) if node.op == "local" and node.binder_site else node


def other_choice(node):
    return replace(node, tag=(3 - node.tag[0], *node.tag[1:])) if node.op == "case" and node.tag[0] in (1, 2) else node


def no_copies(old):
    return lambda *args: tuple(replace(node, same=0) for node in old(*args))


def wider(old):
    def resolve(written, trace):
        definitions, nodes, order = old(written, trace)
        return tuple(replace(d, surplus=d.surplus + 1) for d in definitions), nodes, order
    return resolve


def no_extra_cell(old):
    def plain(line):
        line = re.sub(r"pass\[(\d+)\](.*),\{NULL,0,0\}\};", lambda x: f"pass[{int(x[1]) - 1}]{x[2]}}};", line)
        return re.sub(r"=pass\[\d+\];$", "=(cell){0};", line)
    return lambda *args: [plain(line) for line in old(*args)]


def one_less(old):
    return lambda weights, edges, after, depth: old(weights, edges, after, depth - 1)


SWAPPED = {"shl": "shr", "shr": "shl"}
SLIPS = {
    # the thirteen of a reading of this emitter
    "the two operands of a sub change places": (calls, "written_children", other_order),
    "shl and shr are mixed up": each_node(lambda node: replace(node, op=SWAPPED.get(node.op, node.op))),
    "a read of a variable takes the first parameter": each_node(first_parameter),
    "literals listed by their rows, not as written (L4)": (calls, "literal_roots", lambda old: lambda *args: sorted(old(*args))),
    "rules tried from the last to the first": nodes_after(rules_backwards),
    "an arm gets its place as its number": each_node(
        lambda node: replace(node, alternatives=tuple(range(len(node.alternatives))))),
    "temporaries are named from t0 (L11)": (calls, "cell_names", names_from_0),
    "parameters released from the first to the last at the end (L13)": (calls, "lower_body", parameters_forwards),
    "nothing is handed over: edition 4 allows this, but not the page (L5)": (calls, "E4_PROFILES", lambda old: frozenset()),
    "a call goes to another definition with as many parameters": nodes_after(other_callee),
    "the second copy of a site counts for itself (L3)": (shared, "fold", no_copies),
    "an analysis at the end of a let is no screened operand": (arms, "screened", lets_not_screened),
    "sites under a rule that no call can reach count as live": (arms, "always", lambda old: lambda head: False),
    # and some for rules of the page that those don't touch
    "order and truth change their numbers (L4)": each_node(other_choice),
    "the entry's calls into a group are no ways of its driver (L7)": (arms, "groups", fewer_ways),
    "one cell more than needed (L8)": (calls, "_resolve", wider),
    "no extra cell in a body with a choice (L12)": (calls, "print_body", no_extra_cell),
    "the tables forget what a callee hands over to (L15)": (calls, "frames", no_successors),
    "the tables have one open call too few (L15)": (calls, "longest", one_less),
    "the bodies stand in the order of their numbers (L17)": (
        calls, "dependencies", lambda old: lambda definitions, nodes: tuple(range(len(definitions))))}
# The emitter's own checks. They notice some slips by themselves, so they are taken out here: what counts is what the writer sees.
OWN = {calls: ("verify_order", "form", "print_check", "verify_definition", "print_roots", "print_first", "check_choices",
               "print_image"),
       arms: ("check_source",), shared: ("check",)}


def faults(starts):
    missed, depth = 0, DEPTHS[0]
    healthy = [(raw, text) for _, _, raw in starts if type(text := emitted(raw, depth)) is bytes]
    mine = [second(raw, depth) for raw, _ in healthy]
    assert mine == [text for _, text in healthy], "the writer differs without a slip: run the test without --faults first"
    for module, names in OWN.items():
        for name in names:
            if hasattr(module, name):
                setattr(module, name, lambda *args, **more: None)
    a2_export.export = lambda *args: (None, "left out")
    assert [emitted(raw, depth) for raw, _ in healthy] == [text for _, text in healthy], "without its checks the emitter prints something else"
    for title, (module, name, slip) in SLIPS.items():
        old = getattr(module, name)
        setattr(module, name, slip(old))
        changed = noticed = 0
        for (raw, text), wanted in zip(healthy, mine):
            now = emitted(raw, depth)
            changed += now != text
            noticed += now != text and now != wanted
        setattr(module, name, old)
        good = changed == noticed > 0
        missed += not good
        print(f"{'noticed' if good else 'NOT NOTICED' if changed else 'CHANGES NOTHING'}: {title}: {noticed} of {changed} changed texts", flush=True)
    print(f"layout writer: {len(SLIPS) - missed} of {len(SLIPS)} slips noticed")
    return missed


if __name__ == "__main__":
    found = list(documents())
    sys.exit(1 if (faults(found) if "--faults" in sys.argv[1:] else compare(found)) else 0)
