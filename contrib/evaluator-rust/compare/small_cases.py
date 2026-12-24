"""Small documents for the bounds of the walks, for the rules that needed a reading, and for what the
random programs are too small for.

    LOOM_REFERENCE=PATH python3 -B small_cases.py

The wanted answer of each case comes from the written rules, before either evaluator runs. Both
evaluators have to give it. This one gets each document twice, on standard input and as a file.
"""

import re
import sys
import tempfile
from multiprocessing import Pool

from evaluators import canonical, reference, rust

E = ["tuple", []]


def start(definitions=None, pool=None, offered="v", profile="a3b-pair", grant=(1000, 1000), **changes):
    """A document. Without definitions, the entry d gives back its input."""
    document = {
        "admissions": {"h0": offered}, "batch": "small", "builtin_pool": [],
        "context": {
            "admission": "A0", "admission_map": "M", "build": "B0", "export": "b", "program": "P",
            "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
            "schedule": "no-external-interruption", "scope": "serial-root",
        },
        "declarations": [], "grant": {"W": grant[0], "C": grant[1]}, "offered": ["h0"],
        "pool": pool or {"v": 1},
        "program": {"entry": "d", "definitions": definitions or {"d": plain(["p"], "n", n=["local", "d.p"])}},
        "selection": ["d", "entry", 1], "start": "case",
    }
    schedule = changes.pop("schedule", None)
    if schedule:
        document["context"]["schedule"] = dict(zip(("selection", "after", "cause"), schedule))
    return document | changes


def plain(parameters, root, **sites):
    return {"parameters": parameters, "root": root, "sites": sites}


def ruled(parameters, rules, **sites):
    rules = [{"patterns": patterns, "body": body} for patterns, body in rules]
    return {"parameters": parameters, "rules": rules, "sites": sites}


def nested(constructors, inside, choice="a", number=0):
    """A pattern of so many constructors around each other."""
    for _ in range(constructors):
        inside = [["con", choice, number, inside]]
    return inside[0]


def returned(result, work, construction=0, **more):
    return {"end": "returned", "result": result, "paid": [work, construction], **more}


def grounds(count):
    return {"end": "refused", "why": "grounds", "count": count}


def refused(why):
    return {"end": "refused", "why": why}


def reported(cause):
    """Only the cause is written here. The whole report has to be the same on both evaluators."""
    return {"end": "pre-entry", "cause": cause}


CASES = []


def case(title, document, wanted, linked=False, spelled=canonical):
    CASES.append((title, spelled(document), linked, wanted))


# The walks. The offered input and the literals share 100,000 visits, and each repeat counts. The
# walks come before the first event, so a grant of zero is enough to pass or fail them quickly.
AT_ONCE = {"end": "cut", "stop": {"axis": "work"}, "paid": [0, 0]}
for size, wanted in ((99_999, "z"), (100_000, "walk")):
    text = "⟨" + ",".join(["7"] * size) + "⟩"
    case(f"offered: a tuple of {size} equal fields", start(pool={"v": ["tuple", ["z"] * size], "z": 7}),
         returned(text, 2) if wanted == "z" else refused(wanted))
for length in (100_000, 100_001):
    chain = {"v0": 5} | {f"v{i}": ["tuple", [f"v{i - 1}"]] for i in range(1, length)}
    text = "⟨" * (length - 1) + "5" + "⟩" * (length - 1)
    case(f"offered: {length} labels inside each other", start(pool=chain, offered=f"v{length - 1}"),
         returned(text, 2) if length == 100_000 else refused("walk"))
for size in (49_999, 50_000):
    pool = {"v": ["tuple", ["z"] * 49_999], "z": 7, "w": ["tuple", ["z"] * (size - 1) + ["y"]], "y": 8}
    case(f"offered and literal: 50000 and {size + 1} visits",
         start({"d": plain(["p"], "n", n=["length", "m"], m=["literal", "w"])}, pool),
         returned(size, 2 + 1 + 16, 16) if size == 49_999 else refused("walk"))
for naturals in (4, 5):
    # 50,000 visits from the input, 49,996 from the literal w, and one from each natural.
    pool = {"v": ["tuple", ["z"] * 49_999], "z": 7, "w": ["tuple", ["z"] * 49_995]}
    sites = {"w": ["literal", "w"]} | {f"s{i}": ["literal", "z"] for i in range(naturals)}
    many = plain(["p"], "n", n=["tuple", list(sites)], **sites)
    case(f"offered and literals: 99996 visits and {naturals} naturals", start({"d": many}, pool, grant=(0, 0)),
         AT_ONCE if naturals == 4 else refused("walk"))

# The reserved labels: 100,000 different labels, and separately 100,000 grounds.
for size in (99_999, 100_000):
    pool = {"v": 1, "t": ["tuple", [f"r{i}" for i in range(size)]]}
    pool |= {f"r{i}": i + 2 for i in range(size)}
    case(f"reserved: {size + 1} different labels", start(pool=pool, builtin_pool=["t"]),
         returned(1, 2) if size == 99_999 else refused("walk"))
case("reserved: one label 150000 times", start(pool={"v": 1, "e": E}, builtin_pool=["e"] * 150_000),
     returned(1, 2))
GHOST = {"v": 1, "g": ["case", "ghost", 1, 0, "v"]}
for count in (2, 100_000, 100_001):
    case(f"reserved: one faulty label {count} times", start(pool=GHOST, builtin_pool=["g"] * count),
         grounds(count) if count <= 100_000 else refused("walk"))
for depth in (16, 17, 300):
    pool = GHOST | {"t0": ["tuple", ["g", "g"]]}
    pool |= {f"t{i}": ["tuple", [f"t{i - 1}"] * 2] for i in range(1, depth)}
    case(f"reserved: 2^{depth} paths to a faulty label", start(pool=pool, builtin_pool=[f"t{depth - 1}"]),
         grounds(2**depth) if depth == 16 else refused("walk"))
case("reserved: 100000 grounds, and one from the input",
     start(pool=GHOST, builtin_pool=["g"] * 100_000, offered="g"), grounds(100_001))

# Declarations.
case("a built-in redeclared", start(declarations=[["option", 2]]), reported("built-in-choice-redeclared"))
case("a built-in redeclared twice: two redeclarations and one repeat",
     start(declarations=[["option", 2], ["option", 3]]), grounds(3))
case("a name declared three times: two repeats", start(declarations=[["a", 1], ["a", 1], ["a", 1]]), grounds(2))
case("a case of a name declared twice: only the repeat",
     start(pool={"v": ["case", "a", 9, 0, "e"], "e": E}, declarations=[["a", 1], ["a", 2]]),
     reported("duplicate-choice-declaration"))
case("a faulty entry that no root reaches", start(pool=GHOST), returned(1, 2))
case("a choice without cases: an analysis without branches covers it",
     start({"d": plain(["p"], "c", c=["case_of", "n", "a", [], None], n=["local", "d.p"])}, declarations=[["a", 0]]),
     returned("option.0(⟨⟩)", 2))
case("one natural with two spellings", start(pool={"v": 5, "w": ["natural", 3, "101"]}), refused("document"))

case("nothing is reserved, and the run still gives the built-in none",
     start({"d": plain(["p"], "n", n=["length", "a"], a=["local", "d.p"])}), returned("option.0(⟨⟩)", 1 + 1 + 2))

# The descriptors.
for profile in ("a3a-pair", "a3b-pair"):
    for canon, digest in (("K0", "H0"), ("K1", "H0"), ("K0", "H1"), ("H0", "K0"), ("k0", "H0"), ("K0", ""), ("K", "H")):
        labelled = start()
        labelled["context"]["descriptors"] = {"canonical": canon, "hash": digest, "profile": profile}
        case(f"{profile} with the labels {canon} and {digest or 'an empty one'}", labelled,
             returned(1, 2) if (canon, digest) == ("K0", "H0") else refused("document"))

# Definitions and names.
ZERO = plain([], "m", m=["literal", "v"])
case("a definition without parameters that nothing calls", start({"f": ZERO, "d": plain(["p"], "n", n=["local", "d.p"])}),
     returned(1, 2))
case("the same with a rule",
     start({"f": ruled([], [([], "m")], m=["literal", "v"]), "d": plain(["p"], "n", n=["local", "d.p"])}),
     returned(1, 2))
case("a call without arguments", start({"f": ZERO, "d": plain(["p"], "n", n=["call", "f", []])}), refused("document"))
case("the entry definition is named entry",
     start({"entry": plain(["p"], "n", n=["local", "entry.p"])}, selection=["entry", "entry", 1])
     | {"program": {"entry": "entry", "definitions": {"entry": plain(["p"], "n", n=["local", "entry.p"])}}},
     returned(1, 2, selected_debit=[1, 0], available=[999, 1000]), linked=True)
case("a rule variable is named entry",
     start({"d": plain(["p"], "n", n=["call", "f", ["m"]], m=["local", "d.p"]),
            "f": ruled(["q"], [([["var", "entry"]], "b")], b=["local", "f.r0.entry"])}), returned(1, 4))
case("two fields of a tuple share a child", start({"d": plain(["p"], "n", n=["tuple", ["a", "a"]], a=["local", "d.p"])},
     builtin_pool=["v"]), refused("document"))
case("two operands of a sum share a child", start({"d": plain(["p"], "n", n=["prim", "add", ["a", "a"]], a=["local", "d.p"])}),
     returned(2, 27, 2))
case("one written name for a branch binder and a rule variable",
     start({"d": plain(["p"], "n", n=["call", "f", ["m"]], m=["local", "d.p"]),
            "f": ruled(["q"], [([["var", "b0"]], "r0")], r0=["case_of", "s", "order", [[0, "b"]], "o"],
                       s=["local", "f.r0.b0"], b=["local", "f.r0.b0"], o=["literal", "v"])}), refused("document"))
case("empty names where they are allowed",
     start(pool={"": 1}, offered="") | {"admissions": {"": ""}, "offered": [""], "start": ""}, returned(1, 2))

# The order of an event.
ADD = {"d": plain(["p"], "n", n=["prim", "add", ["a", "a"]], a=["local", "d.p"])}
for after, grant, wanted in (
    ("before-quote", (26, 2), {"end": "interrupted", "stop": {"cause": "c"}}),
    ("hold", (27, 2), {"end": "interrupted", "stop": {"cause": "c"}}),
    ("hold", (26, 2), {"end": "cut", "stop": {"axis": "work"}}),
    ("hold", (27, 1), {"end": "cut", "stop": {"axis": "construction"}}),
    ("hold", (26, 1), {"end": "cut", "stop": {"axis": "work"}}),
    ("commit", (27, 1), {"end": "cut", "stop": {"axis": "construction"}}),
):
    # Entry and two reads cost 3, and adding 1 to 1 costs (24, 2).
    case(f"a stop at {after} with the grant {grant}",
         start(ADD, grant=grant, selection=["d", "n", 1], schedule=(["d", "n", 1], after, "c")),
         wanted | {"paid": [3, 0], "selected_debit": [0, 0], "available": [grant[0] - 3, grant[1]]}, linked=True)
case("a stop at commit: paid, and sampled",
     start(ADD, grant=(27, 2), selection=["d", "n", 1], schedule=(["d", "n", 1], "commit", "c")),
     {"end": "interrupted", "stop": {"cause": "c"}, "paid": [27, 2], "selected_debit": [24, 2], "available": [0, 0]},
     linked=True)
SUM = {
    "d": plain(["p"], "n", n=["call", "f", ["a"]], a=["local", "d.p"]),
    "f": plain(["n"], "c", c=["case_of", "t", "order", [[1, "zero"]], "s"], zero=["literal", "z"],
               t=["prim", "compare", ["t1", "t2"]], t1=["local", "f.n"], t2=["literal", "z"],
               s=["prim", "add", ["s1", "s2"]], s1=["local", "f.n"], s2=["call", "f", ["m"]],
               m=["prim", "sub", ["m1", "m2"]], m1=["local", "f.n"], m2=["literal", "one"]),
}
# 3 + (2 + (1 + 0)): the first sum to be formed is the innermost one.
for visit, debit in ((1, [24, 1]), (2, [28, 2]), (3, [29, 3]), (10**30, [0, 0])):
    case(f"visit {visit} of a sum that contains itself",
         start(SUM, {"v": 3, "z": 0, "one": 1}, selection=["f", "s", visit]),
         {"end": "returned", "result": 6, "selected_debit": debit}, linked=True)
# Before the innermost sum, entry and call cost 3, and f(3), f(2), f(1) and f(0) cost 56, 56, 53 and 27.
for visit, paid in ((1, [195, 12]), (2, [195 + 24, 12 + 1]), (3, [195 + 24 + 28, 12 + 1 + 2])):
    case(f"a stop before the quote of visit {visit} of that sum",
         start(SUM, {"v": 3, "z": 0, "one": 1}, schedule=(["f", "s", visit], "before-quote", "c")),
         {"end": "interrupted", "stop": {"cause": "c"}, "paid": paid})
case("a grant of 1000 digits", start(grant=(10**1000, 10**1000)),
     returned(1, 2, selected_debit=[1, 0], available=[10**1000 - 1, 10**1000]), linked=True)

# The reader: 64 arrays and objects may be open at once. Each constructor of a pattern opens two, and
# seven are open around the pattern.
for constructors, child, levels in ((28, [["var", "x"]], 64), (29, [], 65), (29, [["var", "x"]], 66)):
    pattern = nested(constructors, child)
    case(f"an unused pattern that opens {levels} arrays and objects at once",
         start({"d": plain(["p"], "n", n=["local", "d.p"]),
                "f": ruled(["q"], [([pattern], "m"), ([pattern], "o")], m=["literal", "v"], o=["literal", "v"])},
               declarations=[["a", 1]]), returned(1, 2) if levels == 64 else refused("reader"))

# Sentences that the pages got after the first version of this evaluator.
case("a member format", start() | {"format": "loom"}, refused("document"))
case("no member grant", {name: member for name, member in start().items() if name != "grant"}, refused("document"))
for grant in ({}, {"W": 5}, {"C": 5}):
    case(f"the grant {canonical(grant).decode()}", start() | {"grant": grant}, reported("missing-required-grant"))
case("a grant of zero is no missing grant", start(grant=(0, 0)), AT_ONCE)
SEVEN = {"v": ["case", "order", 3, 1, "seven"], "seven": 7}
PASS = plain(["p"], "n", n=["call", "f", ["m"]], m=["local", "d.p"])
for title, definitions in {
    "node": {"d": plain(["p"], "n", n=["product", ["a"]], a=["local", "d.p"])},
    "arithmetic operation": {"d": plain(["p"], "n", n=["prim", "divmod", ["a", "a"]], a=["local", "d.p"])},
    "pattern": {"d": PASS, "f": ruled(["q"], [([["lit", 1]], "b")], b=["literal", "v"])},
}.items():
    case(f"an unknown form of {title}", start(definitions), refused("document"))
case("a constructor pattern with two subpatterns",
     start({"d": PASS, "f": ruled(["q"], [([["con", "order", 0, [["var", "x"], ["var", "y"]]]], "b")], b=["literal", "v"])}),
     refused("document"))
for entry in (["set", ["v"]], "v", None, ["natural", 1], ["tuple", "v"]):
    case(f"the pool entry {canonical(entry).decode()}", start(pool={"v": 1, "w": entry}), refused("document"))
for member, other in (("export", "c"), ("scope", "parallel")):
    changed = start()
    changed["context"][member] = other
    case(f"another {member}", changed, refused("document"))
for parameters in ([], ["p", "q"]):
    case(f"an entry definition with {len(parameters)} parameters",
         start({"d": plain(parameters, "n", n=["literal", "v"])}), refused("document"))
case("a call without arguments that no run reaches",
     start({"f": ZERO, "d": plain(["p"], "c", c=["case_of", "s", "order", [[0, "never"]], "o"], s=["local", "d.p"],
                                  never=["call", "f", []], o=["literal", "v"])}, SEVEN), refused("document"))
case("a call without arguments in a definition that nothing calls",
     start({"f": ZERO, "g": plain(["q"], "n", n=["call", "f", []]), "d": plain(["p"], "n", n=["local", "d.p"])}),
     refused("document"))
case("a call with an argument to a definition without parameters",
     start({"f": ZERO, "d": plain(["p"], "n", n=["call", "f", ["a"]], a=["local", "d.p"])}), refused("document"))
# The name f.r0.b0 stands for the variable b0 of rule zero, and for the first arm of the analysis r0.
ARM = dict(r0=["case_of", "s", "order", [[1, "b"]], "o"], o=["literal", "v"])
case("the arm stands in rule zero, and the variable is read before and after it",
     start({"d": PASS, "f": ruled(["q"], [([["var", "b0"]], "l")], l=["let", "r0", "after"], after=["local", "f.r0.b0"],
                                  s=["local", "f.r0.b0"], b=["literal", "seven"], **ARM)}, SEVEN),
     returned("order.1(7)", 6))
for alternative, work in ((0, 4), (1, 5)):
    case(f"the arm stands in rule one, and rule {alternative} is taken",
         start({"d": PASS, "f": ruled(["q"], [([["con", "order", 0, [["var", "b0"]]]], "a"), ([["var", "x"]], "r0")],
                                      a=["local", "f.r0.b0"], s=["local", "f.r1.x"], b=["local", "f.r0.b0"], **ARM)},
               {"v": ["case", "order", 3, alternative, "seven"], "seven": 7}), returned(7, work))
case("a site on no path from the root", start({"d": plain(["p"], "n", n=["local", "d.p"], idle=["literal", "v"])}),
     refused("document"))
case("two sites that name only each other",
     start({"d": plain(["p"], "n", n=["local", "d.p"], a=["length", "b"], b=["length", "a"])}), refused("document"))
case("a site in an arm that is not taken",
     start({"d": plain(["p"], "c", c=["case_of", "s", "order", [[0, "never"]], "o"], s=["local", "d.p"],
                       never=["length", "x"], x=["local", "d.p"], o=["literal", "seven"])}, SEVEN), returned(7, 3))
case("the binder of a let is read in its initializer",
     start({"d": plain(["p"], "n", n=["let", "i", "b"], i=["local", "d.n"], b=["local", "d.n"])}), refused("document"))
case("option/2 declared twice", start(declarations=[["option", 2], ["option", 2]]), grounds(3))
case("a branch number that is out of range twice",
     start({"d": plain(["p"], "c", c=["case_of", "s", "a", [[5, "x"], [5, "y"]], "o"], s=["local", "d.p"],
                       x=["literal", "v"], y=["literal", "v"], o=["literal", "v"])}, declarations=[["a", 2]]), grounds(3))
UNMATCHED = {"end": "failed", "failure": {"held": [], "payload": {"arguments": [1], "definition": "f"}}}
NEVER = ruled(["q"], [([["con", "order", 0, []]], "b")], b=["literal", "v"])
FAILS = dict(c=["call", "f", ["a"]], a=["local", "d.p"])
for title, root, before in (("left of a sum", ["prim", "add", ["c", "l"]], 0), ("right of a sum", ["prim", "add", ["l", "c"]], 1),
                            ("a tuple whose length is taken", ["length", "c"], 0), ("an index", ["get", "l", "c"], 1)):
    literal = {"l": ["literal", "v"]} if "'l'" in str(root) else {}
    case(f"an unmatched call as an operand: {title}", start({"d": plain(["p"], "n", n=root, **FAILS, **literal), "f": NEVER}),
         UNMATCHED | {"paid": [3 + before, 0]})
case("a tuple with a bare none in it, printed",
     start({"d": plain(["p"], "t", t=["tuple", ["a", "c"]], a=["local", "d.p"], c=["case_of", "s", "order", [], "a2"],
                       s=["local", "d.p"], a2=["literal", "v"])}), returned("⟨1,option.0(⟨⟩)⟩", 3 + 5, 3))

# Fields far to the right. Entry and two reads cost 3. A field at i costs 2 + bits(i), and an index
# outside costs h(t) + h(i) + 1, which is as much.
for size, index in ((65, 63), (65, 64), (65, 65), (300, 64), (300, 299), (300, 300), (70_000, 65_536)):
    fields = ["z"] * size
    fields[index : index + 1] = ["hit"] * (index < size)
    case(f"the field {index} of a tuple of {size}",
         start({"d": plain(["p"], "n", n=["get", "t", "i"], t=["local", "d.p"], i=["literal", "i"])},
               {"v": ["tuple", fields], "z": 7, "hit": 8, "i": index}),
         returned(8 if index < size else "option.0(⟨⟩)", 3 + 2 + index.bit_length()))

# Heads of many constructors, tried on a value. Entry, two reads and the call cost 4.
for size in (7, 28):
    for title, inside, bottom, times, result in (
        ("a fitting value", [["var", "x"]], "five", size, 5),
        ("a value with a natural in place of the last case", [["var", "x"]], "five", size - 1, 0),
        ("a value whose last case has another number", [["var", "x"]], "none", size - 1, 0),
        ("a fitting value that ends in an empty payload", [], "empty", size, 1),
        ("a value whose last payload is not empty", [], "five", size, 0),
    ):
        pool = {"zero": 0, "one": 1, "five": 5, "empty": E, "none": ["case", "option", 2, 0, "empty"]}
        for i in range(times):
            pool[f"v{i}"] = ["case", "option", 2, 1, f"v{i - 1}" if i else bottom]
        rules = [([nested(size, inside, "option", 1)], "fits"), ([["var", "y"]], "other")]
        fits = ["local", "f.r0.x"] if inside else ["literal", "one"]
        case(f"a head of {size} constructors and {title}",
             start({"d": plain(["p"], "n", n=["call", "f", ["m"]], m=["local", "d.p"]),
                    "f": ruled(["q"], rules, fits=fits, other=["literal", "zero"])}, pool, f"v{times - 1}"),
             returned(result, 4))

# Naturals of about 4,000 binary digits that differ only at the end. Both have the width m. Entry and
# two reads cost 3, sub 3m + 4p + 2(m + 1), and a comparison of equal widths 2m + 3 + 4p + 1 + 2m.
ODD, ROUND = 3**2523, 2**3999 + 2**64
for x, y in ((ODD, ODD - 1), (ODD - 1, ODD), (ODD, ODD), (ROUND, ROUND - 1), (ROUND - 1, ROUND)):
    m = x.bit_length()
    p = (2 * (m + m + 2)).bit_length()
    names = {ODD: "an odd one", ODD - 1: "the one before", ROUND: "2^3999 + 2^64", ROUND - 1: "that less one"}
    order = f"order.{1 + (x > y) - (x < y)}(⟨⟩)"
    for name, wanted in (("sub", returned(max(x - y, 0), 3 + 3 * m + 4 * p + 2 * (m + 1), 1)),
                         ("compare", returned(order, 3 + 2 * m + 3 + 4 * p + 1 + 2 * m, 2))):
        case(f"{name} on naturals of {m} binary digits: {names[x]}, {names[y]}",
             start({"d": plain(["p"], "n", n=["prim", name, ["a", "b"]], a=["local", "d.p"],
                               b=["literal", "w"] if x != y else ["local", "d.p"])},
                   {"v": x, "w": y} if x != y else {"v": x}, grant=(10**5, 10**5)), wanted)

# A name in a message must not be read as the message. Each of these stands in one of another kind.
for name in ("walk", "the walk of the admitted roots", "the reserved roots have more than",
             "program: the reserved roots have more than 100000 faults, each counted as often as it is reached at /pool/v",
             "occurrence walk bound at ", "2 pre-entry faults", "analysis as a live primitive operand", "start document: "):
    case(f"a missing site called {name}", start({"d": plain(["p"], "n", n=["length", name])}), refused("document"))

# The bytes.
case("white space around every token", start(), returned(1, 2),
     spelled=lambda d: b" \t\r\n" + re.sub(rb"[\[\]{},:]", rb"\n \g<0>\r\t", canonical(d)) + b" \t\r\n")
case("a byte order mark", start(), refused("reader"), spelled=lambda d: b"\xef\xbb\xbf" + canonical(d))


def fits(answer, wanted):
    """Whether an answer has all the wanted fields. A wanted cause is looked up in the report."""
    if "cause" in wanted:
        return answer["end"] == "pre-entry" and answer["report"]["cause"] == wanted["cause"]
    return all(answer.get(name) == value for name, value in wanted.items())


def here(document, linked):
    """This evaluator's answer to a document on standard input, if a file with it gives the same."""
    answer = rust(document, linked)
    with tempfile.NamedTemporaryFile() as file:
        file.write(document)
        file.flush()
        named = rust(b"", linked, [file.name])
    return answer if named == answer else {"end": "two answers", "standard input": answer, "file": named}


def both(number):
    _, document, linked, _ = CASES[number]
    return here(document, linked), reference(document, linked)[0]


def main():
    faults = 0
    with Pool() as pool:
        for (title, _, _, wanted), (ours, theirs) in zip(CASES, pool.imap(both, range(len(CASES)))):
            good = fits(ours, wanted) and fits(theirs, wanted) and ours == theirs
            faults += not good
            print(f"{'pass' if good else 'FAIL'}  {title}")
            if not good:
                for name, answer in (("wanted", wanted), ("here", ours), ("reference", theirs)):
                    print(f"        {name:9} {str(answer)[:300]}")
    print(f"{len(CASES)} cases, {faults} failed")
    sys.exit(1 if faults or not CASES else 0)


if __name__ == "__main__":
    main()
