"""python3 rare.py OUT.jsonl [KIND ...]     right starts of rare shapes. The evaluator runs or reports each. What does the compiled way do?

A row that differs is a gap in the other direction, or a limit that OPEN-ITEM.md names. The rows are those of compare.py; `rule` has the kind of rareness."""
import copy, json, sys, time
import compare, rig, wrong_documents as docs
from wrong_documents import L, RIGHT, at, change, edition, replaced, start, tree

D = ("program", "definitions")
z = ["literal", "z"]
ODD = ["é", "a b", "0", "int", "main", "x-", "-x", "_", "A" * 3000, "%s%n", "??/", "*/", "//", "{", ";", "'", "日本", "\U0001f600", "\u2028", "\x7f", "\ufeff", "\uffff", "e\u0301", "\u00e9", "entry ", "Entry", "b0", "t1", "root", "/", "~1", "@", "a/b", "loom_a1_visits", "NULL"]


def spelled(name, what, new):
    """One kind of name, everywhere it is used."""
    s = copy.deepcopy(RIGHT[name])
    text = json.dumps(s, ensure_ascii=False)
    if what == "a site":
        sites = s["program"]["definitions"]["d"]["sites"]
        leaf = next(k for k, v in sites.items() if v == ["local", "d.p"])
        s["program"]["definitions"]["d"] = json.loads(json.dumps(s["program"]["definitions"]["d"]).replace(json.dumps(leaf), json.dumps(new)))
        s["selection"] = json.loads(json.dumps(s["selection"]).replace(json.dumps(leaf), json.dumps(new)))
    elif what == "the entry's parameter":
        s["program"]["definitions"]["d"] = json.loads(json.dumps(s["program"]["definitions"]["d"]).replace('"d.p"', json.dumps("d." + new)).replace('["p"]', json.dumps([new])))
    elif what == "a definition that nothing calls":
        s["program"]["definitions"][new] = tree(("q",), r=["let", "x", "y"], x=L(new + ".q"), y=L(new + ".r"))
    elif what == "a definition that is called":
        s["program"] = json.loads(json.dumps(s["program"]).replace('"g"', json.dumps(new)).replace('"g.', json.dumps(new)[:-1] + "."))
    elif what == "a label of the pool":
        s = json.loads(text.replace('"z"', json.dumps(new, ensure_ascii=False)))
    elif what == "a label that no literal reads":
        s["pool"][new] = 777
    elif what == "a choice":
        s = json.loads(text.replace('"foo"', json.dumps(new, ensure_ascii=False)))
    return s


def shapes():
    for name in ("b2", "b3", "a1add", "a2tuple", "a2", "a3a", "a3b"):
        s, n = RIGHT[name], edition(name)
        for new in ODD:
            for what in ("a label of the pool", "a label that no literal reads", "a site", "the entry's parameter", "a definition that nothing calls", *(["a definition that is called"] if name != "b2" else [])):
                if new not in ("p", "r", "d", "g", "i"):
                    yield name, "name: " + what, repr(new)[:40], spelled(name, what, new)
            if n == 3:
                yield name, "name: a choice", repr(new)[:40], spelled(name, "a choice", new)
        for new in (*ODD, ""):
            yield name, "text: a handle", repr(new)[:40], dict(copy.deepcopy(s), admissions={new: "v"}, offered=[new])
            for key in ("admission", "admission_map", "build", "program") if name in ("b3", "a2", "a3b") else ("program",):
                yield name, "text: context " + key, repr(new)[:40], change(name, ("context", key), new)
            yield name, "text: start", repr(new)[:40], dict(copy.deepcopy(s), start=new, **({"fixture_key": "B/" + new + "@E"} if "reading" in s else {}))
            if n < 3:
                for key in ("canonical", "hash"):
                    yield name, "label: " + key, repr(new)[:40], change(name, ("context", "descriptors", key), new)
        yield name, "name: the empty label", "''", spelled(name, "a label of the pool", "")
        if n == 3:
            yield name, "name: the empty choice", "''", spelled(name, "a choice", "")
        # Numbers.
        for big in (2 ** 31, 2 ** 32, 2 ** 63 - 1, 2 ** 63, 2 ** 64 - 1, 2 ** 64, 10 ** 40, 10 ** 5000):
            for what, path in (("W", ("grant", "W")), ("C", ("grant", "C")), ("the visit", ("selection", 2)), ("the input", ("pool", "v")), ("an unused number", ("pool", "unused"))):
                yield name, "number: " + what, f"{len(str(big))} digits, {str(big)[:22]}", change(name, path, big)
        for w in range(0, 8):
            for c in (0, 1, 2, 900):
                yield name, "number: small grants", f"W {w} C {c}", change(name, ("grant",), dict(W=w, C=c))
        yield name, "text: blanks around", "", docs.Doc(copy.deepcopy(s), b" \t\r\n ", b" \r\n\t\n")
        spaced = json.dumps(s, indent=1, ensure_ascii=False).encode()
        yield name, "text: indented", "", docs.Doc(docs.Raw(spaced))
        yield name, "order: members backwards", "", json.loads(json.dumps(s), object_pairs_hook=lambda p: dict(reversed(p)))
        # Definitions.
        for what, more in (("one without parameters, literal", dict(j=tree((), r=z))), ("one with twelve", dict(j=tree(["a%d" % i for i in range(12)], "x", x=z))), ("two hundred", {"j%d" % i: tree(("q",), r=z) for i in range(200)})):
            yield name, "uncalled: " + what, "", change(name, D, lambda d: dict(d, **more))
        if n > 1 or name == "b3":
            yield name, "uncalled: one without parameters, with a let", "", change(name, D, lambda d: dict(d, j=tree((), r=["let", "a", "b"], a=z, b=L("j.r"))))
        if name != "b2":
            yield name, "uncalled: one that calls itself", "", change(name, D, lambda d: dict(d, j=tree(("q",), r=["call", "j", ["a"]], a=L("j.q"))))
            for deep in (10, 200, 1000):
                body = tree(**{f"n{i}": ["let", f"m{i}", f"n{i+1}" if i < deep - 1 else "end"] for i in range(deep)}, **{f"m{i}": z for i in range(deep)}, end=L("d.n0"), root="n0")
                yield name, "deep: lets in lets", str(deep), dict(change(name, ("program", "definitions", "d"), body), selection=["d", "end", 1], context=dict(s["context"], schedule="no-external-interruption"))
                body = tree(**{f"n{i}": ["let", f"n{i+1}" if i < deep - 1 else "end", f"m{i}"] for i in range(deep)}, **{f"m{i}": z for i in range(deep)}, end=L("d.p"), root="n0")
                yield name, "deep: lets in initializers", str(deep), dict(change(name, ("program", "definitions", "d"), body), selection=["d", "end", 1], context=dict(s["context"], schedule="no-external-interruption"))
            for links in (1, 30, 62, 63, 64, 65):
                chain = {f"k{i}": tree(("q",), r=["let", "a", "b"], a=["call", f"k{i+1}", ["c"]], c=L(f"k{i}.q"), b=L(f"k{i}.r")) for i in range(links)}
                chain[f"k{links}"] = tree(("q",), r=z)
                body = change(name, D, lambda d: dict(d, **chain, d=tree(r=["let", "a", "b"], a=["call", "k0", ["c"]], c=L("d.p"), b=L("d.r"))))
                yield name, "deep: calls in calls", f"{links + 2} frames", dict(body, selection=["d", "c", 1])
            yield name, "deep: a call without end", "", dict(change(name, D, lambda d: dict(d, d=tree(r=["call", "j", ["a"]], a=L("d.p")), j=tree(("q",), r=["call", "j", ["a"]], a=L("j.q")))), selection=["j", "r", 3])
        # Handles and declarations.
        yield name, "handles: two for one entry", "", change(name, ("admissions",), dict(h="v", other="v"))
        yield name, "handles: only the offered one", "", change(name, ("admissions",), dict(h="v"))
        if n < 3:
            for v in ([], {}, {"foo": 2}, [["foo", 2]], {"": 0}):
                if n == 1 or v == {}:
                    yield name, "declarations: " + ("empty" if not v else "not empty"), json.dumps(v), change(name, ("declarations",), v)
        if n == 1 and "reading" not in s:
            for form in ("tuple", "case"):
                yield name, "form: one that has only a report, " + form, "", replaced(name, docs.FORMS[form])
        if n >= 2:
            big = {f"x{i}": ["tuple", [f"x{i-1}"]] for i in range(1, 3000)}
            yield name, "pool: 3,000 tuples in one another", "", change(name, ("pool",), lambda p: dict(p, x0=7, **big))
            yield name, "pool: a tuple of 3,000 fields", "", change(name, ("pool", "w"), ["tuple", ["v", "z"] * 1500])
            yield name, "pool: only a tuple is offered", "", change(name, ("admissions", "h"), "e")
        if n >= 2:
            body = tree(root="t", t=["tuple", ["f%d" % i for i in range(300)]], **{"f%d" % i: z for i in range(300)})
            yield name, "wide: a tuple of 300 sites", "", dict(change(name, ("program", "definitions", "d"), body), selection=["d", "t", 1], context=dict(s["context"], schedule="no-external-interruption"))
    yield from longest()
    yield from metered()
    yield from third()


def metered():
    for name in ("b13", "a1add"):
        s = RIGHT[name]
        for v in (None, dict(text="", accept=0, reject=1), dict(text="t", accept=2 ** 64, reject=10 ** 50), dict(reject=1, text="\u2028", accept=37)):
            yield name, "statement", json.dumps(v)[:60], change(name, ("statement",), v)
        for k in ("B/S@@", "B/S@é", "B/S@ ", "B/S@B/S@E", "B/S@" + "x" * 2000):
            yield name, "key", k[:30], change(name, ("fixture_key",), k)
        yield name, "key", "an at sign in batch and start", dict(copy.deepcopy(s), batch="B@/", start="/@S", fixture_key="B@///@S@E")
        for o in ("entry", "a", "b", "c", "x", "y"):
            for v in (1, 2, 2 ** 64, 10 ** 30):
                yield name, "stop", f"at {o}, visit {v}"[:40], docs.timed(copy.deepcopy(s), docs.STOP("d", o, v))
        yield name, "stop", "cause empty", docs.timed(copy.deepcopy(s), dict(selection=["i", "r", 1], after="before-quote", cause=""))
        for p in ("b2-pair", "b3-pair", "b5-pair", ""):
            yield name, "profile that only reports", p, change(name, ("context", "descriptors", "profile"), p)


def third():
    for what, body in docs.walks("a3b", 0):
        yield "a3b", "limit: the walk of the roots", what, body
    foo = {"foo": 2}
    for name in ("a3a", "a3b"):
        s = RIGHT[name]
        for d in ({}, [], {"foo": 2, "bar": 0}, [["zz", 5], ["foo", 2], ["aa", 0], ["é", 1], ["", 3]], {"foo": 2, "big": 2 ** 64}, {"foo": 2, "big": 10 ** 40}, {"foo": 2, "Option": 2, "option ": 9}):
            body = change(name, ("declarations",), d)
            if "foo" not in dict(d):  # nothing then names it
                body["pool"].pop("c")
                body.update(builtin_pool=["e", "e", "v"])
                body["program"]["definitions"] = dict(d=tree(r=["tuple", ["a", "b"]], a=L("d.p"), b=["literal", "w"]))
                body["selection"] = ["d", "a", 1]
                body["context"]["schedule"] = "no-external-interruption"
            yield name, "declarations", json.dumps(d)[:60], body
        for r in ([], ["c"], ["c", "c", "c"], ["v", "z", "w", "e", "b"]):
            yield name, "reserved", json.dumps(r), change(name, ("builtin_pool",), r)
        for count, number in ((2 ** 64 - 1, 2 ** 64 - 2), (2 ** 64, 2 ** 64 - 1), (2 ** 70, 2 ** 64), (10 ** 30, 0), (2 ** 63 + 1, 2 ** 63)):
            body = change(name, ("pool", "n"), ["case", "wide", count, number, "e"])
            body["declarations"] = {"foo": 2, "none left": 0, "wide": count}
            yield name, "wide: a case of the pool that nothing reaches", f"{number} of {count}", copy.deepcopy(body)
            body["builtin_pool"] = ["n"]
            yield name, "wide: a reserved case", f"{number} of {count}", copy.deepcopy(body)
            made = replaced(name, ["case", "wide", number, "m0"])
            made["declarations"] = body["declarations"]
            yield name, "wide: a case in the program", f"{number} of {count}", made
        for w in (1, 64, 65, 5000):
            yield name, "binary", f"{w} digits", change(name, ("pool", "b"), ["natural", w, "1" * w])
        yield name, "binary", "zero", change(name, ("pool", "z"), ["natural", 1, "0"])
        for level in (1, 3, 6):
            sites = {f"s{i}": ["prim", "compare" if i == 0 else "add", [f"s{i+1}"] * 2] for i in range(level)}
            yield name, "shared operands", str(level), dict(change(name, ("program", "definitions", "d"), tree(root="s0", **sites, **{f"s{level}": L("d.p")})), selection=["d", f"s{level}", 1], context=dict(s["context"], schedule="no-external-interruption"))
        for after in ("before-quote", "hold", "commit"):
            yield name, "stop", after, docs.timed(copy.deepcopy(s), docs.STOP("d", "entry", 1, after))
        yield name, "same field names", "a site named like a definition", change(name, D, lambda d: dict(d, j=tree(("g",), "j", j=L("j.g"))))
    name = "a3b"
    arm = lambda k, *more: ["case_of", "s", "foo", [[k, "a"]], "e"]
    leaf = dict(s=["literal", "c"], a=z, e=z)
    for what, definition in (
            ("an analysis with an arm, no parameters", tree((), r=arm(0), **leaf)), ("two analyses, no parameters", tree((), r=["let", "x", "y"], x=arm(1), y=L("j.r"), **leaf)),
            ("an analysis with a read arm, no parameters", tree((), r=arm(0), **dict(leaf, a=L("j.r.b0")))),
            ("an analysis without arms", tree(("q",), r=["case_of", "s", "foo", [], "e"], s=L("j.q"), e=z)), ("an analysis of no alternatives", tree(("q",), r=["case_of", "s", "none left", [], None], s=L("j.q"))),
            ("an analysis of no alternatives with an else", tree(("q",), r=["case_of", "s", "none left", [], "e"], s=L("j.q"), e=z)),
            ("a rule without parameters", dict(parameters=[], sites=dict(r=z), rules=[dict(patterns=[], body="r")])),
            ("two rules without parameters", dict(parameters=[], sites=dict(r=z, q=z), rules=[dict(patterns=[], body="r"), dict(patterns=[], body="q")])),
            ("rules after the one that always fits", dict(parameters=["q"], sites=dict(r=z, q2=z), rules=[dict(patterns=[["var", "x"]], body="r"), dict(patterns=[["con", "foo", 1, []]], body="q2")])),
            ("rules that may all fail", dict(parameters=["q"], sites=dict(r=z), rules=[dict(patterns=[["con", "foo", 1, []]], body="r")])),
            ("rules that cover a choice", dict(parameters=["q"], sites=dict(r=z, q2=z), rules=[dict(patterns=[["con", "foo", k, [["var", "x"]]]], body=b) for k, b in ((0, "r"), (1, "q2"))])),
            ("a rule with an analysis and no parameters", dict(parameters=[], sites=dict(r=arm(0), **leaf), rules=[dict(patterns=[], body="r")])),
            ("a rule with an analysis", dict(parameters=["q"], sites=dict(r=arm(0), **leaf), rules=[dict(patterns=[["var", "x"]], body="r")]))):
        yield name, "uncalled: " + what, "", change(name, D, lambda d: dict(d, j=definition))
    for depth in (1, 8, 26, 27, 28, 29):  # the top, program, definitions, j, rules, the rule and patterns are seven, and each constructor opens two
        p = ["var", "x"]
        for _ in range(depth):
            p = ["con", "foo", 1, [p]]
        yield name, "deep: a pattern", f"{depth} constructors, {docs_depth(p) + 7} containers", change(name, D, lambda d: dict(d, j=dict(parameters=["q"], sites=dict(r=z, e=z), rules=[dict(patterns=[p], body="r"), dict(patterns=[["var", "x"]], body="e")])))
    for k in (0, 1, 2 ** 63, 2 ** 64 - 1, 2 ** 64):
        body = change(name, D, lambda d: dict(d, j=dict(parameters=["q"], sites=dict(r=["case_of", "s", "wide", [[k, "a"]], "e"], s=L("j.r0.x"), a=z, e=z, o=z), rules=[dict(patterns=[["var", "x"]], body="r"), dict(patterns=[["con", "wide", k, []]], body="o")])))
        body["declarations"] = {"foo": 2, "none left": 0, "wide": 2 ** 65}
        yield name, "wide: a branch and a pattern", str(k), body


def longest():
    """Documents near the 8,000,000 bytes that the evaluator takes. An offer has 8,000,000, too, with other members in it."""
    for name in ("b2one", "b3", "a2", "a3b"):
        for size in (7_900_000, 7_999_990):
            body = change(name, ("context", "build"), "")
            yield name, "limit: a long document", f"{size:,} bytes", change(name, ("context", "build"), "x" * (size - len(docs.raw(body))))


def docs_depth(x):
    return 1 + max((docs_depth(y) for y in x if isinstance(y, list)), default=0)


if __name__ == "__main__":
    begun, seen, work = time.time(), set(), []
    for name, kind, what, doc in shapes():
        data = docs.raw(doc)
        if data not in seen and (len(sys.argv) < 3 or any(k in kind for k in sys.argv[2:])):
            seen.add(data)
            work.append((name, kind, what, doc))
    with rig.pool() as pool, open(sys.argv[1], "w") as out:
        for row in pool.map(compare.look, work, chunksize=4):
            row["verdict"] = compare.verdict(row)
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(len(work), "documents,", round(time.time() - begun), "s")
