"""Right starts of the eight compiled profiles, and the wrong documents that each rule of RULES-OWN.md gives.

A wrong document is a right start with one change. `Raw` puts bytes in place of a value that no JSON writer would write, so a fault of the
text is made the same way as any other. `wrong(name)` yields (rule, what, document): the document is an object, which `raw` writes."""
import copy, json, re

BLANK = object()


class Raw:
    def __init__(self, data):
        self.data = data if isinstance(data, bytes) else data.encode()


class Doc:
    """An object with Raw parts, and bytes around it."""

    def __init__(self, body, before=b"", after=b""):
        self.body, self.before, self.after = body, before, after


def raw(doc, lf=False):
    """The bytes. A Raw value or member name is written as it is."""
    doc = doc if isinstance(doc, Doc) else Doc(doc)
    held = []

    def out(x):
        if isinstance(x, Raw):
            held.append(x.data)
            return "\x01%d\x01" % (len(held) - 1)
        if isinstance(x, dict):
            return {out(k) if isinstance(k, Raw) else k: out(v) for k, v in x.items()}
        return [out(y) for y in x] if isinstance(x, (list, tuple)) else x
    text = json.dumps(out(doc.body), ensure_ascii=False, separators=(",", ":")).encode("utf-8", "surrogatepass")
    text = re.sub(rb'"\\u0001(\d+)\\u0001"', lambda m: held[int(m[1])], text)
    return doc.before + text + doc.after + (b"\n" if lf else b"")


def tree(parameters=("p",), root="r", **sites):
    return dict(parameters=list(parameters), root=root, sites=sites)


def start(profile, definitions, pool, **more):
    made = dict(batch="B", start="S", context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile=profile),
                export="b", program="P", schedule="no-external-interruption", scope="serial-root"),
                pool=pool, admissions=dict(h="v", other="z"), offered=["h"], grant=dict(W=900, C=900), declarations={},
                program=dict(entry="d", definitions=definitions), selection=["d", "r" if profile == "b2-pair" or "a" not in definitions["d"]["sites"] else "a", 1])
    return dict(made, **more)


METERED = dict(reading="metered", statement=dict(text="is it", accept=2, reject=0), fixture_key="B/S@E")
STOP = lambda d, o, v=1, after="before-quote": dict(selection=[d, o, v], after=after, cause="pause")


def timed(s, schedule):
    return dict(s, context=dict(s["context"], schedule=schedule))


L = lambda x: ["local", x]
one = lambda d="g": tree(("q",), r=L(d + ".q"))
idle = tree(("q",), r=["let", "x", "y"], x=["literal", "z"], y=L("g.r"))
body3 = tree(r=["let", "x", "y"], x=["call", "g", ["a"]], a=L("d.p"), y=L("d.r"))
two = tree(("s", "t"), r=["let", "x", "y"], x=["literal", "z"], y=L("i.s"))
subs = tree(r=["let", "x", "y"], x=["call", "g", ["a"]], a=["prim", "sub", ["b", "c"]], b=L("d.p"), c=["literal", "z"], y=L("d.r"))
adds = tree(r=["let", "x", "y"], x=["call", "g", ["a"]], a=["prim", "add", ["b", "c"]], b=L("d.p"), c=["literal", "z"], y=L("d.r"))
NATS = dict(v=2, z=0, w=35)
COMPOUND = dict(v=2, z=0, w=["tuple", ["v", "z"]], e=["tuple", []])
tuples = tree(r=["let", "x", "y"], x=["call", "g", ["a"]], a=["tuple", ["b", "c"]], b=L("d.p"), c=["literal", "w"], y=L("d.r"))
sums = tree(r=["let", "x", "y"], x=["call", "g", ["a"]], a=["add", "b", "c"], b=["length", "k"], k=["literal", "w"], c=["get", "m", "n"], m=["literal", "w"], n=["sub", "o", "u"],
            o=L("d.p"), u=["literal", "v"], y=L("d.r"))
CATALOGUE = dict(v=2, z=0, w=["tuple", ["v", "z"]], e=["tuple", []], b=["natural", 3, "101"], c=["case", "foo", 2, 1, "w"])
E3 = dict(declarations=[["foo", 2], ["none left", 0]], builtin_pool=["c", "e"])
cases = tree(r=["let", "x", "y"], x=["call", "g", ["a", "j"]], j=["literal", "c"], a=["prim", "add", ["b", "c"]], b=["length", "k"], k=["literal", "w"], c=["get", "m", "n"],
             m=["literal", "w"], n=["prim", "compare", ["o", "o"]], o=L("d.p"), y=["case", "foo", 1, "u"], u=["tuple", ["t"]], t=L("d.r"))
second = tree(("q", "s"), r=L("g.s"))
arms = tree(r=["case_of", "x", "foo", [[1, "a"], [0, "b"]], None], x=["case", "foo", 1, "y"], y=L("d.p"), a=["call", "f", ["a1", "a2"]], a1=L("d.r.b0"), a2=["literal", "c"],
            b=["case_of", "b1", "option", [[0, "b2"]], "b3"], b1=L("d.r.b1"), b2=["literal", "z"], b3=["literal", "v"])
ruled = dict(parameters=["q", "s"], sites=dict(r=["let", "x", "y"], x=L("f.r0.m"), y=L("f.r"), k=["call", "g", ["k1", "k2"]], k1=L("f.r1.m"), k2=L("f.r1.n")),
             rules=[dict(patterns=[["var", "m"], ["con", "foo", 0, []]], body="r"), dict(patterns=[["var", "m"], ["var", "n"]], body="k")])

RIGHT = {
    "b2": start("b2-pair", dict(d=tree(r=L("d.p")), g=tree(("q",), r=["literal", "z"])), NATS),
    "b3": start("b3-pair", dict(d=body3, g=one(), i=two), NATS),
    "b13": start("b13-pair", dict(d=subs, g=one(), i=tree(("s",), r=["literal", "z"])), NATS, **METERED),
    "a1add": start("a1-add-pair", dict(d=adds, g=one(), i=tree(("s",), r=["literal", "z"])), NATS, **METERED),
    "a1add-stop": timed(start("a1-add-pair", dict(d=adds, g=one(), i=tree(("s",), r=["literal", "z"])), NATS, **dict(METERED, statement=None)), STOP("d", "a")),
    "a2tuple": start("a2-tuple-pair", dict(d=tuples, g=one(), i=two), COMPOUND),
    "a2": start("a2-pair", dict(d=sums, g=one(), i=two), COMPOUND),
    "a3a": start("a3a-pair", dict(d=cases, g=second, i=two), CATALOGUE, **E3),
    "a3a-stop": timed(start("a3a-pair", dict(d=cases, g=second, i=two), CATALOGUE, **E3), STOP("d", "a", 1, "hold")),
    "a3b": start("a3b-pair", dict(d=arms, g=second, f=ruled), CATALOGUE, **dict(E3, declarations={"foo": 2, "none left": 0})),
}
# The writer has other ways for these. One definition without a call or a let is read by a1_emit.read, and a program with a ground of its own is only
# reported. The last four have a right report and never run: a reading in a profile that has none, a profile that nobody knows, a missing row.
ALONE = {"b2one": start("b2-pair", dict(d=tree(r=L("d.p"))), NATS),
         "a1one": start("a1-add-pair", dict(d=tree(r=["prim", "add", ["a", "b"]], a=L("d.p"), b=["literal", "z"])), NATS, **METERED)}
REPORTS = {"b3met": start("b3-pair", dict(d=body3, g=one(), i=tree(("s",), r=["literal", "z"])), NATS, **METERED),
           "b5": start("b5-pair", dict(d=tree(r=L("d.p"))), NATS),
           "a2case": start("a2-pair", dict(d=tree(r=["case", "option", 0, "a"], a=L("d.p")), g=one(), i=two), COMPOUND),
           "a3ground": start("a3a-pair", dict(d=tree(r=["case_of", "a", "foo", [[1, "b"]], "c"], a=L("d.p"), b=L("d.r.b0"), c=["literal", "w"]), g=second, i=two), CATALOGUE, **E3)}
RIGHT.update(ALONE, **REPORTS)
EDITION = {"b": 1, "a1": 1, "a2": 2, "a3": 3}
edition = lambda name: EDITION[name[0] if name[0] == "b" else name[:2]]


def at(body, path):
    for step in path:
        body = body[step]
    return body


def change(name, path, value):
    """The start with another value at this place. A function gets the old value."""
    body = copy.deepcopy(RIGHT[name])
    if not path:
        return value(body) if callable(value) else value
    holder = at(body, path[:-1])
    old = holder.get(path[-1]) if isinstance(holder, dict) else holder[path[-1]]
    holder[path[-1]] = value(old) if callable(value) else value
    return body


def without(name, path):
    body = copy.deepcopy(RIGHT[name])
    del at(body, path[:-1])[path[-1]]
    return body


def renamed(name, path, old, new):
    """One member's name changed, its place and value kept."""
    return change(name, path, lambda d: {new if k == old else k: v for k, v in d.items()}) if path else {new if k == old else k: v for k, v in RIGHT[name].items()}


def objects(name):
    """Each object of the start: its path, and whether its members are fixed."""
    data = {("pool",), ("admissions",), ("declarations",), ("program", "definitions")}

    def walk(x, path):
        if isinstance(x, dict):
            yield path, path not in data and path[-1:] != ("sites",)
        for k, v in x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else ():
            yield from walk(v, path + (k,))
    return list(walk(RIGHT[name], ()))


SITES = lambda d, *more: ("program", "definitions", d, "sites", *more)
DEFINITION = lambda d, *more: ("program", "definitions", d, *more)


def texts(name):
    """T: the text. Each fault in the part that the offer keeps, and in the program, which it doesn't."""
    n = edition(name)
    s = RIGHT[name]
    end = next(reversed(s["program"]["definitions"]))
    body = lambda b: [("in a context text", ("context", "build"), b), ("in a pool label's use", ("admissions", "h"), b), ("in a local", SITES("d", next(k for k, v in s["program"]["definitions"]["d"]["sites"].items() if v[0] == "local"), 1), b)]
    for rule, what, bad in (
            ("T01", "escaped letter", b'"B\\u0030"'), ("T01", "escaped slash", b'"B0\\/"'), ("T01", "escaped line feed", b'"B0\\n"'), ("T01", "escaped surrogate pair", b'"\\ud83d\\ude00"'),
            ("T02", "a tab", b'"B\t0"'), ("T02", "a NUL", b'"B\x000"'), ("T02", "byte 1F", b'"B\x1f"'), ("T02", "a line feed", b'"B\n0"'),
            ("T03", "a lone continuation", b'"B\x80"'), ("T03", "a cut sequence", b'"B\xe2\x82"'), ("T03", "overlong", b'"B\xc0\xaf"'), ("T03", "overlong of three", b'"\xe0\x80\xaf"'),
            ("T03", "a surrogate", b'"\xed\xa0\x80"'), ("T03", "above 10FFFF", b'"\xf4\x90\x80\x80"'), ("T03", "byte FF", b'"\xff"')):
        for where, path, value in body(bad):
            yield rule, what + " " + where, change(name, path, Raw(value))
    # The same text as before, spelled with an escape: nothing but the spelling is wrong.
    yield "T01", "v as an escape in admissions", change(name, ("admissions", "h"), Raw(b'"\\u0076"'))
    yield "T01", "an escaped member name", renamed(name, (), "grant", Raw(b'"\\u0067rant"'))
    yield "T01", "an escaped pool label", renamed(name, ("pool",), "v", Raw(b'"\\u0076"'))
    yield "T01", "an escape in the program, d as the entry", change(name, ("program", "entry"), Raw(b'"\\u0064"'))
    yield "T01", "an escaped site name", renamed(name, SITES("d"), "r", Raw(b'"\\u0072"'))
    yield "T04", "a string that never ends", change(name, ("selection", 1), Raw(b'"r'))
    numbers = [("the pool", ("pool", "v")), ("W", ("grant", "W")), ("the visit", ("selection", 2))]
    if n == 3:
        numbers += [("a count", ("pool", "c", 2)), ("a case number", ("pool", "c", 3)), ("a width", ("pool", "b", 1))]
        numbers += [("a declared count", ("declarations", 0, 1) if name != "a3b" else ("declarations", "foo"))]
        if name != "a3ground":
            numbers += [("a case number in the program", SITES("d", "y", 2) if name != "a3b" else SITES("d", "x", 2))]
        if name == "a3b":
            numbers += [("a branch number", SITES("d", "r", 3, 0, 0)), ("a pattern's number", DEFINITION("f", "rules", 0, "patterns", 1, 2))]
        if name == "a3a-stop":
            numbers += [("the stop's visit", ("context", "schedule", "selection", 2))]
    if "reading" in s and s["statement"]:
        numbers += [("accept", ("statement", "accept")), ("reject", ("statement", "reject"))]
    if name == "a1add-stop":
        numbers += [("the stop's visit", ("context", "schedule", "selection", 2))]
    for where, path in numbers:
        old = str(at(s, path)).encode()
        for rule, what, bad in (("T05", "a leading zero", b"0" + old), ("T06", "a minus", b"-" + old), ("T06", "minus zero", b"-0"), ("T06", "a plus", b"+" + old), ("T06", "a fraction", old + b".0"),
                                ("T06", "an exponent", old + b"e0"), ("T06", "true", b"true"), ("T06", "false", b"false"), ("T06", "NaN", b"NaN"), ("T06", "Infinity", b"Infinity"), ("T06", "hexadecimal", b"0x1")):
            yield rule, f"{what} at {where}", change(name, path, Raw(bad))
    yield "T06", "nul for null", change(name, ("selection", 2), Raw(b"nul"))
    for path, _ in objects(name):
        inner = at(s, path)
        if not inner:
            continue
        key = next(reversed(inner))
        twice = lambda other: change(name, path + (key,), lambda v: Raw(raw(v) + b"," + json.dumps(key).encode() + b":" + (raw(v) if other is None else other)))
        yield "T07", f"{key} twice in /{'/'.join(map(str, path))}, equal", twice(None)
        if path in ((), ("pool",), ("grant",), ("admissions",), ("context",)):
            yield "T07", f"{key} twice in /{'/'.join(map(str, path))}, other value", twice(b"7" if isinstance(inner[key], int) else b'"z"')
    deep = lambda k: Raw(b"[" * k + b"]" * k)
    yield "T08", "65 containers in the pool", change(name, ("pool", "w"), Raw(b'["tuple",' + b"[" * 63 + b"]" * 63 + b"]"))
    yield "T08", "2000 containers in the selection", change(name, ("selection", 0), deep(2000))
    yield "T08", "2000 containers in the program", change(name, DEFINITION(end, "root"), deep(2000))
    yield "T09", "no comma in the pool", change(name, ("pool", "v"), Raw(b'2 "x":3'))
    yield "T09", "a comma before the end of the pool", change(name, ("pool", "zz"), Raw(b"9,"))
    yield "T09", "a comma before the end of a list", change(name, ("selection", 2), Raw(b"1,"))
    yield "T09", "a semicolon for a comma", change(name, ("pool", "v"), Raw(b'2;"x":3'))
    yield "T09", "no comma in the program", change(name, SITES(end, "r", 0), Raw(json.dumps(at(s, SITES(end, "r", 0))).encode() + b' "x"'))
    for what, b in (("another document", b"{}"), ("a number", b"0"), ("a comma", b","), ("a NUL", b"\0"), ("a bracket", b"}")):
        yield "T10", "after it " + what, Doc(copy.deepcopy(s), after=b)
    for what, b in (("nothing at all", b""), ("blanks only", b" ")):
        yield "T10", what, Doc(Raw(b), after=b"")
    for what, b in (("a byte order mark", b"\xef\xbb\xbf"), ("a vertical tab", b"\x0b"), ("a form feed", b"\x0c"), ("a no-break space", b"\xc2\xa0"), ("a comment", b"/**/")):
        yield "T11", what + " before it", Doc(copy.deepcopy(s), before=b)


# Values of the wrong sort for a member: every sort but its own.
SORTS = [None, 7, "?", [], {}]
sort = lambda v: type(None) if v is None else type(v)


def alike(v):
    """Values of another sort that a careless reader takes for this one: a list of short names as one text, a number as text, an object as its pairs."""
    if type(v) is str:
        return [[v], {v: v}] + ([list(v)] if len(v) > 1 else [])
    if type(v) is int:
        return [str(v), [v], Raw(b"%d.0" % v)] + ([Raw(b"true" if v else b"false")] if v < 2 else [])
    if type(v) is list:
        return [{str(k): x for k, x in enumerate(v)}] + (["".join(v), dict.fromkeys(v)] if all(type(x) is str for x in v) and len(set(v)) == len(v) else []) + ([v[0]] if len(v) == 1 else [])
    if type(v) is dict:
        return [[[k, x] for k, x in v.items()], list(v), list(v.values())]
    return []


def lookalikes(name):
    """At every place of the start."""
    def walk(x, path):
        if path:
            yield path, x
        for k, v in x.items() if isinstance(x, dict) else enumerate(x) if isinstance(x, list) else ():
            yield from walk(v, path + (k,))
    top = {"batch": "S03", "start": "S03", "pool": "S28", "admissions": "S19", "offered": "S18", "grant": "S16", "declarations": "S20", "selection": "S17", "reading": "S10", "statement": "S11", "fixture_key": "S12",
           "builtin_pool": "S09"}
    for path, old in walk(RIGHT[name], ()):
        rule = top.get(path[0]) or (("S13" if "schedule" in path else "S05" if "descriptors" in path else "S04") if path[0] == "context" else
                                    "S21" if len(path) < 3 else "S24" if "rules" in path else "S27" if "sites" in path and len(path) > 4 else "S23")
        for k, v in enumerate(alike(old)):
            if path == ("declarations",) and k == 0 and edition(name) == 3:  # the other right form
                continue
            yield rule, f"a look-alike {k} at /{'/'.join(map(str, path))}: {raw(v).decode()[:60]}", change(name, path, v)


def kinds(name):
    """S: members left out, added, and of another sort, at every fixed place of the start."""
    s = RIGHT[name]
    rule = {(): "S01", ("context",): "S04", ("context", "descriptors"): "S05", ("context", "schedule"): "S13", ("grant",): "S16", ("statement",): "S11", ("program",): "S21"}
    for path, fixed in objects(name):
        if not fixed:
            continue
        r = rule.get(path) or ("S24" if "rules" in path else "S22")
        where = "/" + "/".join(map(str, path))
        for key in at(s, path):
            place = path + (key,)
            what = {("reading",): "S10", ("fixture_key",): "S12", ("statement",): "S11", ("builtin_pool",): "S09"}.get(place, r)
            if place[:1] == ("grant",) and len(place) == 2:
                yield "F01", f"no {key}", without(name, place)
            else:
                yield what, f"no {key} in {where}", without(name, place)
            for other in SORTS:
                if sort(other) != sort(at(s, place)) and not (place == ("declarations",) and isinstance(other, (list, dict))) and not (place == ("statement",) and other is None):
                    yield {("batch",): "S03", ("start",): "S03", ("offered",): "S18", ("admissions",): "S19", ("selection",): "S17", ("grant",): "S16"}.get(place, "S23" if len(place) == 4 and place[0] == "program" else what), \
                        f"{json.dumps(other)} as {key} in {where}", change(name, place, other)
        extra = {(): "S02"}.get(path, r)
        for key, value in (("unexpected", 0), ("", None), ("Entry" if path == ("program",) else "Batch", "B")):
            yield extra, f"a member {key!r} too many in {where}", change(name, path, lambda d: dict(d, **{key: value}))
    for word in ("format", "subject", "observer"):
        yield "S02", f"a member {word} of the offer", dict(copy.deepcopy(s), **{word: "M2-offer-1" if word == "format" else "ordinary"})
    if edition(name) == 3:
        for key in ("canonical", "hash"):
            for v in ("", "K1", "k0", "H0 "):
                yield "S06", f"{key} {v!r}", change(name, ("context", "descriptors", key), v)
    for mode, value in (("admission_mode", "program-choice-roots"), ("rule_mode", "guard-free-first-match"), ("guard_mode", "supplied-membership")):
        for v in (value, "another", None):
            yield "S07", f"{mode} {v}", dict(copy.deepcopy(s), **{mode: v})
    yield "S07", "all three modes", dict(copy.deepcopy(s), admission_mode="program-choice-roots", rule_mode="guard-free-first-match", guard_mode="supplied-membership")
    if edition(name) == 1:
        yield "S07", "guard_mode without rule_mode", dict(copy.deepcopy(s), admission_mode="program-choice-roots", guard_mode="supplied-membership")
    yield "S08", "result_maps", dict(copy.deepcopy(s), result_maps={})
    if "reading" not in s and name != "b3":  # b3 has a definition with two parameters
        yield "S12", "metered without a key", dict(copy.deepcopy(s), reading="metered", statement=None)
        yield "S11", "metered without a statement", dict(copy.deepcopy(s), reading="metered", fixture_key="B/S@E")
    if "reading" not in s:
        yield "S08", "a fixture_key that fits, without a reading", dict(copy.deepcopy(s), fixture_key="B/S@E")
        yield "S08", "a fixture_key that doesn't fit, without a reading", dict(copy.deepcopy(s), fixture_key="C/T@E")
        yield "S08", "a fixture_key null", dict(copy.deepcopy(s), fixture_key=None)
        yield "S11", "a statement null without a reading", dict(copy.deepcopy(s), statement=None)
        yield "S11", "a statement without a reading", dict(copy.deepcopy(s), statement=METERED["statement"])
        yield "S10", "a reading null", dict(copy.deepcopy(s), reading=None)
    else:
        for v in ("A", "B", "Metered", "metered ", ""):
            yield ("G10" if v in ("A", "B") else "S10"), f"reading {v!r}", change(name, ("reading",), v)
        if s["statement"]:
            yield "S11", "equal answer codes", change(name, ("statement", "accept"), 0)
        if name == "b13":
            yield "G10", "reading A with a sum", dict(replaced(name, ["prim", "add", ["m0", "m1"]]), reading="A")
        for k in ("B/S", "B/S@", "B/T@E", "C/S@E", "B/SS@E", "BS@E", "", "B/S E", "/@E"):
            yield "G02", f"key {k!r}", change(name, ("fixture_key",), k)
    if edition(name) != 3:
        for v in ([], ["z"], {}, None):
            yield "S09", f"builtin_pool {v}", dict(copy.deepcopy(s), builtin_pool=v)
    else:
        for v in (["c", 1], [None], [["c"]]):
            yield "S09", f"builtin_pool {v}", change(name, ("builtin_pool",), v)
        yield "G19", "a reserved label without an entry", change(name, ("builtin_pool",), ["c", "nowhere"])
    for what, v in (("two parts", ["d", "r"]), ("four parts", ["d", "r", 1, 1]), ("none", []), ("a visit as text", ["d", "r", "1"]), ("a site as number", ["d", 1, 1]), ("a definition null", [None, "r", 1])):
        yield "S17", "selection of " + what, change(name, ("selection",), v)
    for what, v in (("a number", [1]), ("null", [None]), ("a list", [["h"]])):
        yield "S18", "offered " + what, change(name, ("offered",), v)
    for v in (2, None, ["v"], {}):
        yield "S19", f"a handle for {json.dumps(v)}", change(name, ("admissions", "h"), v)
        yield "S19", f"a handle that isn't offered for {json.dumps(v)}", change(name, ("admissions", "other"), v)
    for v in ("1", None, [1], {}):
        yield "S16", f"W {json.dumps(v)}", change(name, ("grant", "W"), v)
    for v in ([["x"]], [["x", 1, 1]], [["x", "1"]], [[1, 1]], ["x"], [{"x": 1}], {"x": "1"}, {"x": None}):
        yield "S20", f"declarations {json.dumps(v)}", change(name, ("declarations",), v)
    for v in ("7", None, {}, ["natural", 2], ["natural", 2, 2], ["natural", "2", "01"], [], [7], ["tuple"], ["tuple", "v"], ["tuple", ["v"], 1], ["tuple", [2]], ["tuple", [None]],
              ["case", "foo", 2, 1], ["case", "foo", 2, 1, "v", 1], ["case", 1, 2, 1, "v"], ["case", "foo", "2", 1, "v"], ["case", "foo", 2, "1", "v"], ["case", "foo", 2, 1, ["v"]], ["unknown", "v"], ["Tuple", ["v"]]):
        yield "S28", f"pool entry {json.dumps(v)}", change(name, ("pool", "w2"), v)
    if edition(name) == 3:
        for v in (["natural", 0, ""], ["natural", 2, "10"], ["natural", 2, "00"], ["natural", 3, "11"], ["natural", 1, "11"], ["natural", 2, "21"], ["natural", 2, "1 "], ["natural", 1, "1"]):
            if v != ["natural", 1, "1"]:
                yield "S29", f"pool entry {json.dumps(v)}", change(name, ("pool", "w2"), v)
    else:
        yield "S28", "a binary natural", change(name, ("pool", "w2"), ["natural", 2, "11"])
    if isinstance(s["context"]["schedule"], dict):
        for what, v in (("two parts", ["d", "a"]), ("a visit as text", ["d", "a", "1"]), ("a site as number", ["d", 1, 1]), ("four parts", ["d", "a", 1, 1])):
            yield "S14", "stop at " + what, change(name, ("context", "schedule", "selection"), v)
        for v in ("after", "", "Before-quote", "commit ") + (("hold", "commit") if edition(name) == 1 else ()):
            yield "S15", f"stop {v!r}", change(name, ("context", "schedule", "after"), v)
        yield "G11", "stop at visit 0", change(name, ("context", "schedule", "selection", 2), 0)
        for what, d, o in (("a let", "d", "r"), ("no site", "d", "nowhere"), ("no definition", "nowhere", "r"), ("the entry of another definition", "g", "entry"), ("a parameter", "d", "p"), ("a site of another definition", "g", "a")):
            yield "G12", "stop at " + what, change(name, ("context", "schedule", "selection"), [d, o, 1])
    elif "reading" not in s and edition(name) != 3:
        for after in ("before-quote", "hold", "commit"):
            yield "S13", f"a stop {after} where the profile has none", timed(copy.deepcopy(s), STOP("d", "r", 1, after))


FORMS = {  # a right example of each form with its sites, for the parts
    "local": ["local", "d.p"], "literal": ["literal", "z"], "let": ["let", "m0", "m1"], "call": ["call", "g", ["m0"]], "tuple": ["tuple", ["m0", "m1"]],
    "case": ["case", "option", 0, "m0"], "case_of": ["case_of", "m0", "option", [[0, "m1"]], "m2"], "prim": ["prim", "add", ["m0", "m1"]], "for": ["for", "m0", "m1", "m2"],
    "add": ["add", "m0", "m1"], "sub": ["sub", "m0", "m1"], "get": ["get", "m0", "m1"], "length": ["length", "m0"]}


def replaced(name, item, leaves=3):
    """The first local of d becomes this form, with its own leaves m0, m1, m2 where it names them."""
    body = copy.deepcopy(RIGHT[name])
    sites = body["program"]["definitions"]["d"]["sites"]
    at_ = next(k for k, v in sites.items() if v == ["local", "d.p"])
    text = json.dumps(item, default=str)
    sites[at_] = item
    for k in range(3):
        if f'"m{k}"' in text:
            sites[f"m{k}"] = ["local", "d.p"]
    return body


def forms(name):
    """S26 and S27: each form with a part too few, a part too many, and each part of another sort. And unknown forms."""
    for form, item in FORMS.items():
        yield "S27", f"{form} alone", replaced(name, item[:1])
        yield "S27", f"{form} without its last part", replaced(name, item[:-1])
        yield "S27", f"{form} with a part too many", replaced(name, item + ["m0"])
        for k in range(1, len(item)):
            for other in SORTS:
                if sort(other) != sort(item[k]) and not (form == "case_of" and k == 4 and other is None):
                    yield "S27", f"{form}, part {k} is {json.dumps(other)}", replaced(name, item[:k] + [other] + item[k + 1:])
        yield "S26", f"{form} as such", replaced(name, item)
    for what, v in (("nothing", []), ("a text", "local"), ("a number", 1), ("null", None), ("an object", {}), ("no name of a form", [1, "d.p"]), ("Local", ["Local", "d.p"]), ("an empty name", ["", "d.p"]),
                    ("divmod", ["prim", "divmod", ["m0", "m1"]]), ("compare", ["prim", "compare", ["m0", "m1"]]), ("prim Add", ["prim", "Add", ["m0", "m1"]]), ("prim of one", ["prim", "add", ["m0"]]),
                    ("prim of three", ["prim", "add", ["m0", "m1", "m2"]]), ("a prim's operand a number", ["prim", "add", ["m0", 1]]), ("an argument a number", ["call", "g", [1]]), ("an argument null", ["call", "g", [None]]),
                    ("a field a number", ["tuple", [1]]), ("an arm of one", ["case_of", "m0", "option", [[0]], "m2"]), ("an arm's number a text", ["case_of", "m0", "option", [["0", "m1"]], "m2"]),
                    ("a guarded call", ["call", "g", ["m0"], {}])):
        yield "S26", "a site that is " + what, replaced(name, v)
    if name == "a3b":
        P = DEFINITION("f", "rules", 0, "patterns", 0)
        for v in ([], ["var"], ["var", 1], ["var", "m", "n"], ["Var", "m"], "m", None, ["con", "foo", 0], ["con", "foo", "0", []], ["con", 1, 0, []], ["con", "foo", 0, None], ["con", "foo", 0, ["m"]], ["con", "foo", 0, [["var", "m"]], 1], ["any"]):
            yield "S25", f"pattern {json.dumps(v)}", change(name, P, v)
        yield "S24", "patterns as an object", change(name, P[:-1], {})
        yield "S24", "a rule that is a list", change(name, P[:-2], [[["var", "m"], ["var", "n"]], "r"])
        for v in ("", "a.b"):
            yield "G36", f"variable {v!r}", change(name, P, ["var", v])
        yield "G37", "two patterns below one", change(name, P, ["con", "foo", 0, [["var", "m"], ["var", "o"]]])


def walks(name, over):
    """Starts of edition 3 whose roots take exactly 100,000 steps, or `over` more: visits below the offered and literal roots, labels below the reserved ones."""
    if name != "a3b":
        return
    literal = 6  # c and all below it are 4, z and v are one each
    body = change(name, ("pool", "t"), ["tuple", ["z"] * (100_000 - literal - 1 + over)])
    body["admissions"]["h"] = "t"
    yield f"{100_000 + over:,} visits below the offered handle and the literals", body
    body = change(name, ("pool",), lambda p: dict(p, **{f"n{i}": i + 100 for i in range(100_000 + over)}))
    body["builtin_pool"] = [f"n{i}" for i in range(100_000 + over)]
    yield f"{100_000 + over:,} reserved labels", body
    if over:
        twos = {f"t{i}": ["tuple", [f"t{i-1}"] * 2] for i in range(1, 18)}
        body = change(name, ("pool",), lambda p: dict(p, t0=["case", "foo", 2, 2, "v"], **twos))
        body["builtin_pool"] = ["t17"]
        yield "131,072 grounds below one reserved label", body


def structure(name):
    """G: what must fit together."""
    s, n = RIGHT[name], edition(name)
    for v in ("", "B", "b ", "c"):
        yield "G04", f"export {v!r}", change(name, ("context", "export"), v)
    for v in ("", "serial-root ", "Serial-root", "parallel"):
        yield "G05", f"scope {v!r}", change(name, ("context", "scope"), v)
    for v in ("", "no-external-interruptions", "none"):
        yield "G06", f"schedule {v!r}", change(name, ("context", "schedule"), v)
    if "reading" in s:
        bare = {k: v for k, v in copy.deepcopy(s).items() if k not in ("reading", "statement", "fixture_key")}
        yield "G07", "no reading, no statement, no key", bare
        for d in ("g", "i"):
            for params in ([], ["q", "s", "u"], ["s", "q"]):
                yield "G08", f"{d} with {len(params)} parameters", change(name, DEFINITION(d, "parameters"), params)
        both = copy.deepcopy(s)
        both["program"]["definitions"]["g"]["parameters"] = ["q", "s"]
        both["program"]["definitions"]["d"]["sites"].update(x=["call", "g", ["a", "a0"]], a0=L("d.p"))
        yield "G08", "a call with two arguments that fits", both
    elif n == 1:
        yield "G07", "a sum without a reading", replaced(name, ["prim", "add", ["m0", "m1"]])
        yield "G07", "a difference in a definition that nothing calls", change(name, SITES("g"), dict(r=["prim", "sub", ["m", "n"]], m=L("g.q"), n=L("g.q")))
        for p in ("b13-pair", "a1-add-pair", "b11-pair"):
            yield "G07", p + " without a reading", change(name, ("context", "descriptors", "profile"), p)
    # The pool.
    for what, more in (("a text that is no label", dict(t=["tuple", ["nowhere"]])), ("a later field", dict(t=["tuple", ["v", "nowhere"]]))):
        yield "G13", what, change(name, ("pool",), lambda p: dict(p, **more))
    for what, more in (("itself", dict(t=["tuple", ["t"]])), ("two entries in a ring", dict(t=["tuple", ["u"]], u=["tuple", ["t"]])), ("in a later field", dict(t=["tuple", ["v", "t"]]))):
        yield "G14", what, change(name, ("pool",), lambda p: dict(p, **more))
    if n == 3:
        yield "G13", "a case's payload", change(name, ("pool",), lambda p: dict(p, t=["case", "foo", 2, 0, "nowhere"]))
        yield "G14", "a case in itself", change(name, ("pool",), lambda p: dict(p, t=["case", "foo", 2, 0, "t"]))
    for what, more in (("two", dict(t=2)), ("zero", dict(t=0)), ("the last", dict(t=s["pool"]["w"])), ("two unused", dict(t=77, u=77))):
        yield "G15", what, change(name, ("pool",), lambda p: dict(p, **more))
    if n >= 2:
        yield "G15", "two empty tuples", change(name, ("pool",), lambda p: dict(p, t=["tuple", []]))
        yield "G15", "two tuples through equal parts", change(name, ("pool",), lambda p: dict(p, t=["tuple", ["w", "v"]], u=["tuple", ["w", "v"]]))
    if n == 3:
        yield "G15", "a numeral and its binary", change(name, ("pool",), lambda p: dict(p, t=5))
        yield "G15", "zero and its binary", change(name, ("pool",), lambda p: dict(p, t=["natural", 1, "0"]))
        yield "G15", "two cases", change(name, ("pool",), lambda p: dict(p, t=["case", "foo", 2, 1, "w"]))
        big = 2 ** 200 + 1
        yield "G15", "a wide numeral and its binary", change(name, ("pool",), lambda p: dict(p, t=big, u=["natural", 201, bin(big)[:1:-1]]))
    if n == 1:
        yield "G16", "a tuple", change(name, ("pool", "t"), ["tuple", ["v"]])
        yield "G16", "an empty tuple", change(name, ("pool", "t"), ["tuple", []])
    if n < 3:
        yield "G16", "a case", change(name, ("pool", "t"), ["case", "option", 2, 0, "v"])
    for v in ("nowhere", "", "V"):
        yield "G17", f"the offered handle names {v!r}", change(name, ("admissions", "h"), v)
        yield "G17", f"another handle names {v!r}", change(name, ("admissions", "other"), v)
    for v in ([], ["h", "h"], ["h", "other"], ["h", "x"]):
        yield "G18", f"offered {v}", change(name, ("offered",), v)
    if n < 3:
        for v in ({"option": 2}, [["foo", 1], ["foo", 1]], {"truth": 7}):
            yield "G20", f"declarations {json.dumps(v)}", change(name, ("declarations",), v)
        if n == 2:
            for v in ([], {"foo": 2}, [["foo", 2]]):
                yield "G20", f"declarations {json.dumps(v)}", change(name, ("declarations",), v)
    for mark in ".(),⟨⟩":
        for v in ({"a" + mark: 1}, [[mark, 1]]):
            yield "G21", f"declarations {json.dumps(v, ensure_ascii=False)}", change(name, ("declarations",), v)
    # The program.
    D = ("program", "definitions")
    yield "G22", "no definition", change(name, D, {})
    for v in ("nowhere", "", "D"):
        yield "G22", f"entry {v!r}", change(name, ("program", "entry"), v)
    for v in ([], ["p", "q"], ["p", "q", "s"]):
        yield "G23", f"an entry with parameters {v}", change(name, DEFINITION("d", "parameters"), v)
    if name == "a3b":
        yield "G23", "an entry by rules", change(name, ("program", "entry"), "f")
        yield "G23", "an entry by rules with one parameter", change(name, D, lambda d: dict(d, d=dict(parameters=["p"], sites=dict(r=L("d.r0.x")), rules=[dict(patterns=[["var", "x"]], body="r")])))
        yield "S22", "root and rules", change(name, DEFINITION("f", "root"), "r")
    leaf = tree(("q",), r=["literal", "z"])
    for v in ("", "a.b", ".", "j."):
        yield "G24", f"a definition {v!r}", change(name, D, lambda d: dict(d, **{v: tree(("q",), r=["literal", "z"])}))
        yield "G25", f"a parameter {v!r}", change(name, D, lambda d: dict(d, j=tree((v,), r=["literal", "z"])))
        yield "G26", f"a site {v!r}", change(name, D, lambda d: dict(d, j=dict(parameters=["q"], root=v, sites={v: ["literal", "z"]})))
    yield "G25", "a parameter entry", change(name, D, lambda d: dict(d, j=tree(("entry",), r=["literal", "z"])))
    yield "G25", "a parameter named like a site", change(name, D, lambda d: dict(d, j=tree(("r",), r=["literal", "z"])))
    yield "G25", "the entry's parameter named like a site", change(name, DEFINITION("d"), lambda d: json.loads(json.dumps(dict(d, parameters=["r"])).replace('"d.p"', '"d.r"')))
    if "reading" not in s:
        yield "G25", "a parameter twice", change(name, D, lambda d: dict(d, j=tree(("q", "q"), r=["literal", "z"])))
        yield "G25", "a parameter twice, and called", change(name, D, lambda d: dict(d, i=tree(("s", "s"), r=["literal", "z"])))
    yield "G26", "a site entry", change(name, D, lambda d: dict(d, j=tree(("q",), "entry", entry=["literal", "z"])))
    # Trees. In d, and in j, which nothing calls.
    J = lambda **sites: change(name, D, lambda d: dict(d, j=tree(("q",), **sites)))
    q, z = L("j.q"), ["literal", "z"]
    let = lambda a, b: ["let", a, b]
    if name != "b2":
        for what, made in (("no root site", change(name, DEFINITION("g", "root"), "nowhere")), ("no child", J(r=let("a", "nowhere"), a=q)), ("no child in d", replaced(name, let("m0", "nowhere"))),
                           ("an argument that is no site", replaced(name, ["call", "g", ["nowhere"]]))):
            yield "G27", what, made
        for what, made in (("a site twice below a let", J(r=let("a", "a"), a=z)), ("the root below itself", J(r=let("a", "r"), a=z)), ("a ring apart", J(r=z, a=let("a", "b"), b=z)),
                           ("one site below two", J(r=let("a", "b"), a=let("c", "e"), b=let("c", "f"), c=z, e=z, f=z)), ("in d", replaced(name, let("m0", "m0")))):
            yield "G28", what, made
        for what, made in (("the let in its own initializer", J(r=let("a", "b"), a=L("j.r"), b=z)), ("a let after its body", J(r=let("a", "b"), a=let("c", "e"), c=z, e=z, b=L("j.a"))),
                           ("in d", replaced(name, let("m0", "m1")) | {})):
            if what != "in d":
                yield "G30", what, made
        for what, item in (("another number of arguments", ["call", "g", ["m0", "m1", "m2"]]), ("no definition", ["call", "nowhere", ["m0"]]), ("no definition, an empty name", ["call", "", ["m0"]])):
            yield "G33", what, replaced(name, item)
        yield "G33", "in a definition that nothing calls", J(r=["call", "nowhere", ["a"]], a=q)
        yield "G34", "no arguments", replaced(name, ["call", "g", []])
        yield "G34", "no arguments and no parameters", change(name, D, lambda d: dict(d, j=tree(("q",), r=["call", "k", []]), k=tree((), r=z)))
    else:
        yield "G27", "no root site", change(name, DEFINITION("g", "root"), "nowhere")
    for what, made in (("in d", change(name, SITES("d", "more"), z)), ("in a definition that nothing calls", J(r=z, more=q))):
        yield "G29", what, made
    for what, v in (("no binder", "d.nowhere"), ("only the last part", "p"), ("an empty name", ""), ("a parameter of another definition", "g.q"), ("a site", "d." + next(iter(s["program"]["definitions"]["d"]["sites"])) + ".b0"), ("a dot too many", "d.p."),
                    ("a blank", "d.p ")):
        yield "G30", what, replaced(name, L(v))
    yield "G30", "in a definition that nothing calls", J(r=L("d.p"))
    for v in ("nowhere", "", "d.p"):
        yield "G32", f"{v!r} in d", replaced(name, ["literal", v])
        yield "G32", f"{v!r} in a definition that nothing calls", J(r=["literal", v])
    if n < 3:
        yield "G35", "an analysis", replaced(name, FORMS["case_of"])
        yield "G35", "a definition by rules", change(name, D, lambda d: dict(d, j=dict(parameters=["q"], sites=dict(r=z), rules=[dict(patterns=[["var", "x"]], body="r")])))
        return
    # Edition 3 alone.
    for what, body in walks(name, 1):
        yield "G38", what, body
    yield "G28", "one site in two fields", replaced(name, ["tuple", ["m0", "m0"]])
    yield "G28", "one site as two arguments", replaced(name, ["call", "g", ["m0", "m0"]])
    yield "G28", "one site as both parts of get", replaced(name, ["get", "m0", "m0"])
    yield "G28", "one prim's operand below another site too", J(r=["prim", "add", ["a", "b"]], a=["prim", "add", ["c", "c"]], b=["length", "c"], c=q)
    if name == "a3b":
        yield "G30", "the variable of another arm", change(name, SITES("d", "a1", 1), "d.r.b1")
        yield "G30", "an arm's variable in the subject", change(name, SITES("d", "y", 1), "d.r.b0")
        yield "G30", "an arm's variable in the else", change(name, SITES("d", "b3"), L("d.b.b0"))
        yield "G30", "a rule's variable in another rule", change(name, SITES("f", "x", 1), "f.r1.n")
        yield "G30", "two binders with one name", change(name, D, lambda d: dict(d, j=dict(parameters=["q"], sites=dict(r0=["case_of", "a", "option", [[0, "b"]], "c"], a=q and L("j.r0.b0"), b=L("j.r0.b0"), c=z), rules=[dict(patterns=[["var", "b0"]], body="r0")])))
        yield "G31", "a parameter in a rule's body", change(name, SITES("f", "x", 1), "f.q")
        yield "G27", "a rule's body that is no site", change(name, DEFINITION("f", "rules", 0, "body"), "nowhere")
        yield "G28", "two rules with one body", change(name, DEFINITION("f", "rules", 1, "body"), "r")
        yield "G39", "an analysis as an operand", replaced(name, ["length", "m0"]) and change(name, D, lambda d: dict(d, d=tree(r=["length", "a"], a=["case_of", "b", "option", [], "c"], b=L("d.p"), c=z)))
        yield "G39", "through a let", change(name, D, lambda d: dict(d, d=tree(r=["prim", "add", ["e", "k"]], e=let("f", "a"), f=z, k=z, a=["case_of", "b", "option", [], "c"], b=L("d.p"), c=z)))


def trees(name):
    """What structure() says of a program, for one definition alone, and the outside of it that the first checks see."""
    D, z, N = ("program", "definitions"), ["literal", "z"], lambda **sites: tree(**sites)
    for rule, what, d in (
            ("G23", "no parameter", tree((), r=z)), ("G23", "two parameters", tree(("p", "q"), r=z)), ("G25", "a parameter entry", tree(("entry",), r=z)), ("G25", "a parameter named like a site", tree(("r",), r=z)),
            ("G25", "an empty parameter", tree(("",), r=z)), ("G25", "a parameter with a dot", tree(("a.b",), r=z)), ("G26", "a site entry", tree(("p",), "entry", entry=z)), ("G26", "a site with a dot", tree(("p",), "a.b", **{"a.b": z})),
            ("G26", "an empty site", tree(("p",), "", **{"": z})), ("G27", "no root site", tree(("p",), "nowhere", r=z)), ("G29", "a site too many", N(r=z, a=z)), ("G29", "no site", dict(parameters=["p"], root="r", sites={})),
            ("G30", "no binder", N(r=L("d.q"))), ("G30", "no name", N(r=L(""))), ("G30", "only the last part", N(r=L("p"))), ("G30", "another definition's", N(r=L("e.p"))), ("G32", "no entry", N(r=["literal", "nowhere"])),
            ("G27", "an operand that is no site", N(r=["prim", "sub", ["a", "nowhere"]], a=z)), ("G28", "an operand twice", N(r=["prim", "sub", ["a", "a"]], a=z)), ("G28", "itself", N(r=["prim", "sub", ["a", "r"]], a=z))):
        yield rule, what, change(name, D, dict(d=d))
    for v in ("e", "", "D"):
        yield "G22", f"entry {v!r}", change(name, ("program", "entry"), v)
    for v in ("", "a.b"):
        yield "G24", f"a definition {v!r}", change(name, ("program",), dict(entry=v, definitions={v: tree(r=z)}))
    for what, path in (("G04", ("context", "export")), ("G05", ("context", "scope")), ("G06", ("context", "schedule"))):
        yield what, "another text", change(name, path, "c")


def grounds(name):
    """F: one ground alone, and pairs."""
    s, n = RIGHT[name], edition(name)
    D = ("program", "definitions")
    yield "F01", "neither W nor C", change(name, ("grant",), {})
    yield "F02", "no handle at all", change(name, ("admissions",), {})
    yield "F02", "another handle", change(name, ("offered",), ["x"])
    yield "F02", "an empty handle", change(name, ("offered",), [""])
    if n == 1:
        for p in ("b5-pair", "", "B3-pair", "a1-add-pair "):
            yield "F03", f"profile {p!r}", change(name, ("context", "descriptors", "profile"), p)
    yield "F04", "visit 0", change(name, ("selection", 2), 0)
    for what, d, o in (("no site", "d", "nowhere"), ("no definition", "nowhere", "r"), ("a parameter", "d", "p"), ("an empty site", "d", ""), ("nothing named", "", "")):
        yield "F05", what, change(name, ("selection",), [d, o, 1])
    for what, d, o in (("the entry of another definition", "g", "entry"), ("a structural root", "d", "r")):
        yield "F06", what, change(name, ("selection",), [d, o, 1])
    if name == "b2":
        yield "F07", "a let", replaced(name, ["let", "m0", "m1"])
        yield "F07", "a call", replaced(name, ["call", "g", ["m0"]])
        yield "F07", "a let in a definition that nothing calls", change(name, SITES("g"), dict(r=["let", "a", "b"], a=["literal", "z"], b=["literal", "z"]))
    if name == "b13":
        yield "F07", "a sum", replaced(name, ["prim", "add", ["m0", "m1"]])
    if name == "a1add":
        yield "F07", "a metered b2-pair", change(name, ("context", "descriptors", "profile"), "b2-pair")
    if name == "a2tuple":
        for form in ("add", "sub", "get", "length"):
            yield "F07", form, replaced(name, FORMS[form])
    if n == 2:
        yield "F13", "a case, with its missing row and its number", replaced(name, ["case", "option", 9, "m0"])
        yield "F07", "a case", replaced(name, FORMS["case"])
    if name == "a3a":
        yield "F07", "an analysis", replaced(name, FORMS["case_of"])
        yield "F07", "rules", change(name, D, lambda d: dict(d, j=dict(parameters=["q"], sites=dict(r=["literal", "z"]), rules=[dict(patterns=[["var", "x"]], body="r")])))
    if n == 3:
        for what, item in (("undeclared", ["case", "bar", 0, "m0"]), ("number 2 of 2", ["case", "foo", 2, "m0"]), ("a choice of none", ["case", "none left", 0, "m0"]), ("number 2^64", ["case", "foo", 2 ** 64, "m0"])):
            yield "F08", what, replaced(name, item)
        for what, v in (("a built-in name", [["foo", 2], ["option", 2]]), ("a name twice", [["foo", 2], ["foo", 2]])):
            yield "F11", what, change(name, ("declarations",), v)
        for what, v in (("another count", ["case", "foo", 3, 1, "v"]), ("an undeclared choice", ["case", "bar", 2, 1, "v"]), ("a number beyond", ["case", "foo", 2, 2, "v"]), ("deep below", ["tuple", ["bad"]])):
            body = change(name, ("pool",), lambda p: dict(p, t=v, **({"bad": ["case", "foo", 2, 5, "v"]} if what == "deep below" else {})))
            body["builtin_pool"] = ["t"]
            yield "F12", what + ", reserved", body
            body = copy.deepcopy(body)
            body.update(builtin_pool=[], admissions=dict(h="t"))
            yield "F12", what + ", offered", body
    if name == "a3b":
        A = SITES("d", "r")
        for what, v in (("undeclared", ["case_of", "x", "bar", [[1, "a"], [0, "b"]], None]), ("a number beyond", ["case_of", "x", "foo", [[1, "a"], [0, "b"], [2, "e"]], None]), ("a number twice", ["case_of", "x", "foo", [[1, "a"], [0, "b"], [1, "e"]], None])):
            body = change(name, A, v)
            if "e" in json.dumps(v[3]):
                body["program"]["definitions"]["d"]["sites"]["e"] = ["literal", "z"]
            yield "F09", what, body
        body = change(name, A, ["case_of", "x", "foo", [[1, "a"]], None])
        for k in ("b", "b1", "b2", "b3"):
            del body["program"]["definitions"]["d"]["sites"][k]
        yield "F09", "not every number", body
        yield "F10", "no rule", change(name, D, lambda d: dict(d, j=dict(parameters=["q"], sites={}, rules=[])))
        F = DEFINITION("f", "rules", 0, "patterns")
        yield "F10", "a head too short", change(name, F, [["var", "m"]])
        yield "F10", "a head too long", change(name, F, [["var", "m"], ["var", "n"], ["var", "o"]])
        yield "F10", "a variable twice", change(name, F, [["var", "m"], ["var", "m"]])
        yield "F10", "an undeclared constructor", change(name, F + (1,), ["con", "bar", 0, []])
        yield "F10", "a constructor's number beyond", change(name, F + (1,), ["con", "foo", 2, []])
    body = change(name, ("grant",), {"W": 5})
    body["admissions"] = {}
    yield "F13", "no C and no handle", body
    yield "F13", "visit 0 at no site", change(name, ("selection",), ["d", "nowhere", 0])


def sound(name):
    """Right documents of rare shapes: a station that refuses one of them is wrong, or the shape is a limit that OPEN-ITEM.md names."""
    n, z, D = edition(name), ["literal", "z"], ("program", "definitions")
    add = lambda d: change(name, D, lambda x: dict(x, j=d))
    if name not in ALONE and "reading" not in RIGHT[name]:
        yield "a definition without parameters", add(tree((), r=z))
    if name not in REPORTS:
        yield "a very large number", change(name, ("pool", "v"), 10 ** 3000 + 7)
        yield "a grant beyond every machine word", change(name, ("grant",), dict(W=2 ** 70, C=2 ** 70))
        yield "another text in every label of the context", change(name, ("context",), lambda c: dict(c, admission="", admission_map="é \u2028", build="*/ %s", program="\U0001f600"))
    if n < 3:
        yield "canonical by another name", change(name, ("context", "descriptors", "canonical"), "K1")
        yield "hash by another name", change(name, ("context", "descriptors", "hash"), "")
        if name not in ALONE:
            yield "a site's name with a mark", add(tree(("q",), "it's", **{"it's": z}))
    if n == 3 and name not in REPORTS:
        yield "a site's name with a mark", change(name, D, lambda x: dict(x, j=tree(("q ",), "*/", **{"*/": z})))
        yield "a definition with a name of another alphabet", change(name, D, lambda x: dict(x, **{"é%s": tree(("ß",), r=L("é%s.ß"))}))
        for number in (2 ** 63, 2 ** 64 - 1):
            body = change(name, ("pool", "n"), ["case", "wide", 2 ** 65, number, "e"])
            body.update(declarations={"foo": 2, "none left": 0, "wide": 2 ** 65}, builtin_pool=["n", "n"])
            yield f"a reserved case with the number {number}", body
    if name == "a3b":
        arm = dict(r=["case_of", "s", "foo", [[0, "a"]], "e"], s=["literal", "c"], a=L("j.r.b0"), e=z)
        yield "an analysis with an arm in a definition without parameters", add(tree((), **arm))
        yield "the same below a rule without parameters", add(dict(parameters=[], sites=dict(arm), rules=[dict(patterns=[], body="r")]))
        yield "a choice of nothing taken apart", add(tree(("q",), r=["case_of", "s", "none left", [], None], s=L("j.q")))
        yield "rules after the one that always fits", add(dict(parameters=["q"], sites=dict(r=z, o=z), rules=[dict(patterns=[["var", "x"]], body="r"), dict(patterns=[["con", "foo", 1, []]], body="o")]))
        for what, body in walks(name, 0):
            yield what, body
        for depth in (27, 28):  # each constructor opens two containers, and 28 make 64
            p = ["var", "x"]
            for _ in range(depth):
                p = ["con", "foo", 1, [p]]
            yield f"a pattern of {depth} constructors", add(dict(parameters=["q"], sites=dict(r=z, o=z), rules=[dict(patterns=[p], body="r"), dict(patterns=[["var", "x"]], body="o")]))


def wrong(name):
    seen = set()
    few = (texts, kinds, lookalikes, forms)
    for part in few + (trees,) if name in ALONE or name == "b5" else (*few, structure, grounds):
        for rule, what, doc in part(name):
            data = raw(doc)
            if data in seen:
                continue
            seen.add(data)
            yield rule, what, doc
    if name == "a3b":
        p = ["var", "x"]
        for _ in range(29):
            p = ["con", "foo", 1, [p]]
        yield "T08", "a pattern of 29 constructors", change(name, DEFINITION("f", "rules", 0, "patterns", 0), p)
    for what, doc in sound(name):
        yield "right", what, doc


if __name__ == "__main__":
    from collections import Counter
    for name in RIGHT:
        rows = list(wrong(name))
        print(name, len(rows), len({(r, w) for r, w, _ in rows}), dict(sorted(Counter(r for r, _, _ in rows).items())))
