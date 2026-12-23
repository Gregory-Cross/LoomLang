"""A-3b, definitions by rules: shape cases for arms.py and for the checks in calls.py. No build, no image.
Run: python -B compiler/m2/development/rule_shapes.py

The lowering, the cells and the heads of one program are written here by hand from S3 B03, B05, B06 and B09. Then each check gets wrong
lowerings, graphs and texts: a fault of the search itself, one in a later rule only, and one that only the comparison with the source can see."""
from dataclasses import replace
import json

from call_shapes import c, reject
import arms
import a1_emit

X, Y = ["var", "x"], ["var", "y"]
con = lambda j, *inner: ["con", "c", j, list(inner)]
# d(p) = f(c.1(p), p)
ENTRY = dict(parameters=["p"], root="r", sites=dict(r=["call", "f", ["a", "b"]], a=["case", "c", 1, "q"], q=["local", "d.p"], b=["local", "d.p"]))
# f: (c.1(x), y) => add(x, y)      (x, c.0()) => f(x, x)      (x, y) => let k = y in k
RULED = dict(parameters=["u", "v"], rules=[dict(patterns=[con(1, X), Y], body="t"), dict(patterns=[X, con(0)], body="g"), dict(patterns=[X, Y], body="k")], sites=dict(
    t=["prim", "add", ["l", "m"]], l=["local", "f.r0.x"], m=["local", "f.r0.y"], g=["call", "f", ["i", "j"]], i=["local", "f.r1.x"], j=["local", "f.r1.x"],
    k=["let", "h", "w"], h=["local", "f.r2.y"], w=["local", "f.k"]))


def start(count=3, **definitions):
    """The whole document, since the emitter reads all of it."""
    return dict(batch="X", start="X", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b",
                program="X", schedule="no-external-interruption", scope="serial-root"), pool=dict(v=1), admissions=dict(h="v"), offered=["h"], grant=dict(C=9, W=9),
                declarations=[["c", count]], selection=["d", "r", 1], builtin_pool=[], program=dict(entry="d", definitions=dict(d=ENTRY, **definitions)))


def raw(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()


def changed(**members):
    return start(f={**RULED, **members})


def graph(data):
    written = c.read(data)
    return written, *c.resolve(written)[:2]


def named(definitions, nodes, f=1):
    return {nodes[i].occ: i for i in definitions[f].sites}


def put(nodes, i, **members):
    return (*nodes[:i], replace(nodes[i], **members), *nodes[i + 1:])


def head(node, r, j, **members):
    """The heads of the node with another place j in rule r."""
    return tuple(tuple(replace(place, **members) if (a, b) == (r, j) else place for b, place in enumerate(row)) for a, row in enumerate(node.heads))


def printed(definitions, nodes, code):
    """What the emitter prints of heads, rows and bodies, for its own reader."""
    metadata = ["static const char *const formals_%d[]={%s};" % (f, ",".join(map(c.c_string, definitions[f].parameters))) for f in sorted({n.callee for n in nodes if n.op == "call"})]
    for i, node in enumerate(nodes):
        if c.listed(node, True):
            metadata.append("static const size_t args_%d[]={%s};" % (i, ",".join(map(str, node.args))))
        owner = definitions[node.definition].name
        if node.binders:
            metadata.append(arms.table(i, node, [c.c_string(arms.binder_name(f"{owner}.{node.occ}", k)) for k in range(len(node.binders))]))
        if node.heads:
            metadata += arms.head_tables(i, node, [["NULL" if x.variable is None else c.c_string(arms.variable_name(owner, r, x.variable)) for x in row] for r, row in enumerate(node.heads)])
    rows = [c.row(definitions, i, node, True, True) for i, node in enumerate(nodes)]
    return metadata, rows, [c.print_body(f, d, nodes, code[f], top=f == 0) for f, d in enumerate(definitions)]


def check(definitions, nodes, code):
    c.verify_order(definitions, nodes, code, True)
    c.form(definitions, nodes, code, tuple(d.cells for d in definitions), True)
    c.print_check(definitions, nodes, code, *printed(definitions, nodes, code), None, True, True)


def lowering_cases(results):
    written, definitions, nodes = graph(start(f=RULED))
    at, f = named(definitions, nodes), definitions[1]
    root = nodes[f.root]
    # The parameters 0 and 1. Then 2 and 3 for the variables of each head, 4 for the let's. Two operands at one time, and one cell for every body's end.
    c.require({occ: nodes[i].destination for occ, i in at.items()} == {"l": 5, "m": 6, "t": 7, "i": 5, "j": 6, "g": 7, "h": 5, "w": 7, "k": 7, "rules.": 7} and f.cells == 8, "cells of the rules")
    place = lambda tags, x, cell: arms.Position(tags, ("c",) * len(tags), x, cell)
    c.require(root.heads == ((place(((3, 1),), "x", 2), place((), "y", 3)), (place((), "x", 2), place(((3, 0),), None, 0)), (place((), "x", 2), place((), "y", 3)))
              and (root.op, root.occ, root.args, root.tag, root.parent) == ("rules", "rules.", (at["t"], at["g"], at["k"]), (2, 3), 0)
              and [(nodes[at[o]].binding, nodes[at[o]].binder_site) for o in "lmijhw"] == [(2, f.root), (3, f.root), (2, f.root), (2, f.root), (3, f.root), (4, at["k"])], "heads and reads")
    code = c.lower(definitions, nodes, True)
    s = lambda *occs: tuple(("step", at[o]) for o in occs)
    gone = lambda *cells: tuple(("release", x) for x in cells)
    want = (("receive", 0), ("receive", 1), ("close", 0), ("body", 0), ("match", f.root), ("arm", 0), *s("l", "m", "t"), *gone(6, 5, 3, 2),
            ("arm", 1), ("open", at["g"]), *s("i", "j"), ("tail", at["g"]), *gone(2, 1, 0), ("jump", at["g"]),
            ("arm", 2), *s("h"), ("bind", at["k"]), *s("w"), *gone(4, 3, 2), ("join", f.root), ("return", 7), *gone(1, 0))
    c.require(code[1][:len(want)] == want, f"lowering of the rules {code[1]}")
    check(definitions, nodes, code)
    results["three rules"] = f"{len(code[1])} steps"

    # Every body jumps: no value comes back, and the function has no return.
    _, definitions, nodes = graph(start(f=dict(parameters=["u", "v"], rules=[dict(patterns=[con(1, X), Y], body="g"), dict(patterns=[X, Y], body="k")], sites=dict(
        g=["call", "f", ["i", "j"]], i=["local", "f.r0.x"], j=["local", "f.r0.y"], k=["let", "h", "w"], h=["local", "f.r1.y"], w=["call", "f", ["m", "n"]], m=["local", "f.r1.x"], n=["local", "f.k"]))))
    code = c.lower(definitions, nodes, True)
    check(definitions, nodes, code)
    text = "\n".join(c.print_body(1, definitions[1], nodes, code[1], top=False))
    c.require(sum(action == "jump" for action, _ in code[1]) == 2 and not any(action == "return" for action, _ in code[1]) and "return true" not in text and text.count("body:") == 1, "only jumps")
    reject(results, "Lower: a return where every body jumps", "Lower", c.verify_order, definitions, nodes, (code[0], instead(code[1], ("join", definitions[1].root), ("join", definitions[1].root), ("return", nodes[definitions[1].root].destination))), True)
    results["every body jumps"] = "two jumps, one head, no return"

    # 1,000 rules take no more cells than one.
    for n in (1, 2, 1000):
        many = dict(parameters=["u", "v"], rules=[dict(patterns=[con(j, X), Y], body=f"b{j}") for j in range(n - 1)] + [dict(patterns=[X, Y], body="z")],
                    sites={**{f"b{j}": ["local", f"f.r{j}.x"] for j in range(n - 1)}, "z": ["local", f"f.r{n - 1}.y"]})
        _, definitions, nodes = graph(start(1000, f=many))
        code = c.lower(definitions, nodes, True)
        check(definitions, nodes, code)
        c.require(definitions[1].cells == 5 and c.cell_names(definitions[1], nodes, False)[2] == ("f.cell.2" if n > 1 else "f.r0.x"), f"{n} rules")
    results["1, 2 and 1,000 rules"] = "5 cells"


def instead(code, step, *new, after=None):
    at = code.index(step, code.index(after) if after else 0)
    return code[:at] + new + code[at + 1:]


def turned(code, a, b, after):
    begin = code.index(after)
    i, j = code.index(a, begin), code.index(b, begin)
    out = list(code)
    out[i], out[j] = b, a
    return tuple(out)


LOWER_ALONE = ["a step before the search"]  # Form asks how paths begin and end, and not what stands before the search


def order_cases(results):
    _, definitions, nodes = graph(start(f=RULED))
    at, f = named(definitions, nodes), definitions[1]
    code = c.lower(definitions, nodes, True)
    right, match, join = code[1], ("match", f.root), ("join", f.root)
    tail = ("tail", at["g"])
    order = lambda x: c.verify_order(definitions, nodes, (code[0], x), True)
    form = lambda x: c.form(definitions, nodes, (code[0], x), tuple(d.cells for d in definitions), True)
    alone = []
    for name, wrong in {
            "no search": instead(right, match),
            "a second search": instead(right, match, match, match),
            "the search before the last argument": turned(right, ("receive", 1), match, right[0]),
            "the search before the arguments are closed": turned(right, ("close", 0), match, right[0]),
            "the head of the jumps after the search": turned(right, ("body", 0), match, right[0]),
            "a step before the search": instead(instead(right, ("step", at["l"])), match, ("step", at["l"]), match),
            "a search of another site": instead(right, match, ("match", at["k"])),
            "the first two rules exchanged": tuple({("arm", 0): ("arm", 1), ("arm", 1): ("arm", 0)}.get(x, x) for x in right),
            "a rule without its mark": instead(right, ("arm", 2)),
            "no end of the rules": instead(right, join),
            "a variable of the first rule stays": instead(right, ("release", 3), after=("arm", 0)),
            "a variable of the last rule stays": instead(right, ("release", 3), after=("arm", 2)),
            "the variables of the first head go in their written order": turned(right, ("release", 3), ("release", 2), ("arm", 0)),
            "the variables of the last head go in their written order": turned(right, ("release", 3), ("release", 2), ("arm", 2)),
            "a variable goes before the let around the end": turned(right, ("release", 4), ("release", 3), ("arm", 2)),
            "a variable that the second rule doesn't have goes": instead(right, tail, tail, ("release", 3)),
            "a jump keeps the variable": instead(right, ("release", 2), after=tail),
            "a jump keeps a parameter": instead(right, ("release", 0), after=tail),
            "a parameter goes before the variable at a jump": turned(right, ("release", 2), ("release", 1), tail),
            "a rule gives back a parameter": instead(right, ("release", 2), ("release", 1), after=("arm", 0)),
            "the last rule's end after the join": turned(right, ("release", 2), join, ("arm", 2))}.items():
        c.require(wrong != right, name + ": no change")
        reject(results, "Lower: " + name, "Lower", order, wrong)
        try:
            form(wrong)
            alone.append(name)
        except ValueError as fault:
            c.require(str(fault).startswith("Form"), f"Form: {name}: {fault}")
            results["Form: " + name] = str(fault)
    c.require(alone == LOWER_ALONE, f"seen by the walk alone: {alone}")


def cell_cases(results):
    """Other cells than the plan's. Each graph is lowered as it is, so only the cells are wrong."""
    _, definitions, nodes = graph(start(f=RULED))
    at, f = named(definitions, nodes), definitions[1]
    root, counts = nodes[f.root], tuple(d.cells for d in definitions)

    def plan(heads, reads=(), **values):
        found = put(nodes, f.root, heads=heads)
        for occ, cell in reads:
            found = put(found, at[occ], binding=cell)
        for occ, cell in values.items():
            found = put(found, at[occ], destination=cell)
        return found
    for name, wrong, lower in (
            ("a variable in a parameter's cell", plan(head(root, 0, 0, cell=1), [("l", 1)]), "Lower occupied binder"),
            ("two variables of a head in one cell", plan(head(root, 2, 1, cell=2), [("h", 2)]), "Lower occupied binder"),
            ("a variable in an operand's cell", plan(head(root, 0, 1, cell=5), [("m", 5)]), "Lower occupied destination"),
            ("a let in a body takes a variable's cell", put(put(nodes, at["k"], binding=3), at["w"], binding=3), "Lower"),
            ("a rule reads another rule's cell", plan(root.heads, [("i", 3)]), "Lower"),
            ("the end of one body in a cell of its own", plan(root.heads, t=6, m=7), "Lower")):
        c.require(wrong != nodes, name + ": no change")
        code = c.lower(definitions, wrong, True)
        reject(results, "Lower, cells: " + name, lower, c.verify_order, definitions, wrong, code, True)
        reject(results, "Form, cells: " + name, "Form", c.form, definitions, wrong, code, counts, True)
    # No two owners meet here. In the first plan the variables would go in the wrong order at a stop, and the walk sees that too. The second is
    # sound in itself, so only the comparison with the plan refuses it.
    for name, wrong, sound in (("the variables of a head from the last cell down", plan(head(replace(root, heads=head(root, 2, 0, cell=3)), 2, 1, cell=2), [("h", 2)]), False),
                               ("a rule leaves a cell out", plan(head(root, 1, 0, cell=3), [("i", 3), ("j", 3)]), True)):
        code = c.lower(definitions, wrong, True)
        if sound:
            c.verify_order(definitions, wrong, code, True)
        else:
            reject(results, "Lower, order of filling: " + name, "Lower order of filling", c.verify_order, definitions, wrong, code, True)
        reject(results, "Form, cells: " + name, "Form", c.form, definitions, wrong, code, counts, True)


def source_cases(results):
    """Graphs of another program than the written one."""
    written, definitions, nodes = graph(start(f=RULED))
    at, f = named(definitions, nodes), definitions[1]
    root = nodes[f.root]
    arms.check_source(written, definitions, nodes)
    swapped = (root.args[1], root.args[0], root.args[2])
    for name, wrong, expected in (
            ("the bodies of two rules exchanged", put(put(put(nodes, f.root, args=swapped), swapped[0], position=1), swapped[1], position=2), "Source"),
            ("the heads of two rules exchanged", put(nodes, f.root, heads=(root.heads[2], root.heads[1], root.heads[0])), "Source heads"),
            ("the first rule is missing in the heads", put(nodes, f.root, heads=root.heads[1:]), "Source heads"),
            ("another number", put(nodes, f.root, heads=head(root, 0, 0, tags=((3, 2),))), "Source heads"),
            ("one tag too few", put(nodes, f.root, heads=head(root, 0, 0, tags=(), choices=())), "Source heads"),
            ("a name too few for the tags", put(nodes, f.root, heads=head(root, 0, 0, choices=())), "Source heads"),
            ("another variable's name", put(nodes, f.root, heads=head(root, 0, 0, variable="y")), "Source heads"),
            ("a variable for an empty payload", put(nodes, f.root, heads=head(root, 1, 1, variable="y", cell=3)), "Source heads"),
            ("the two parameters' places exchanged", put(nodes, f.root, heads=((root.heads[0][1], root.heads[0][0]), *root.heads[1:])), "Source heads"),
            ("the wrong number of rules for the image", put(nodes, f.root, tag=(2, 2)), "Source heads"),
            ("the wrong number of parameters for the image", put(nodes, f.root, tag=(3, 3)), "Source heads"),
            ("heads at a let", put(nodes, at["k"], heads=root.heads), "Source analysis"),
            ("an analysis for the rules", put(nodes, f.root, op="analysis"), "Source rules"),
            ("a read of the head's other variable", put(nodes, at["l"], binding=3), "Source name that is read"),
            ("a read of a parameter's cell", put(nodes, at["l"], binding=0, binder_site=0), "Source name that is read"),
            ("a read of the let's variable as the head's", put(nodes, at["w"], binding=3, binder_site=f.root), "Source name that is read"),
            ("two variables of a head in one cell", put(put(nodes, f.root, heads=head(root, 2, 1, cell=2)), at["h"], binding=2), "Source cells of the names")):
        c.require(wrong != nodes, name + ": no change")
        reject(results, "Source: " + name, expected, arms.check_source, written, definitions, wrong)
    plain = (written[0], replace(written[1], rules=None))
    reject(results, "Source: rules that nobody wrote", "Source rules", arms.check_source, plain, definitions, nodes)


def name_cases(results):
    """What a body may read (S3 B03): the variables of its own head. The parameters are hidden. The document is refused first, and Name, which
    makes the graph, refuses the same by itself."""
    sites, written = RULED["sites"], c.read(start(f=RULED))
    for name, item in {"a parameter": "f.u", "a variable of another rule": "f.r0.y", "a variable that no head has": "f.r1.z", "the rule itself": "f.r1", "the search": "f.rules."}.items():
        reject(results, "Read: a body reads " + name, f"E3 f: {item} is not the name of one binder in scope", c.read, changed(sites={**sites, "i": ["local", item]}))
        reject(results, "Name: a body reads " + name, "Name foreign binder", c.resolve, (written[0], replace(written[1], sites={**written[1].sites, "i": ["local", item]})))
    # The variable b0 of rule 0 and that of the first arm at a site r0 are spelled alike. Side by side they are fine. A read that could mean both is not.
    arm = lambda read: dict(parameters=["u"], rules=[dict(patterns=[["con", "c", 1, [["var", "b0"]]]], body="r0"), dict(patterns=[X], body="z")], sites=dict(
        r0=["case_of", "s", "c", [[0, "a"]], "e"], s=["case", "c", 0, "o"], o=["literal", "v"], a=read, e=["local", "f.r0.b0"], z=["local", "f.r1.x"]))
    entry = dict(ENTRY, sites=dict(r=["call", "f", ["a"]], a=["local", "d.p"]))
    data = start(f=arm(["literal", "v"]))
    data["program"]["definitions"]["d"] = entry
    written, definitions, nodes = graph(data)
    at = named(definitions, nodes)
    c.require((nodes[at["e"]].binder_site, nodes[at["e"]].binding, nodes[at["r0"]].binders) == (definitions[1].root, 1, (2,)), "one spelling, two binders")
    check(definitions, nodes, c.lower(definitions, nodes, True))
    data["program"]["definitions"]["f"] = arm(["local", "f.r0.b0"])
    reject(results, "Read: a read of two binders with one spelling", "E3 f: f.r0.b0 is not the name of one binder in scope", c.read, data)
    reject(results, "Name: a read of two binders with one spelling", "Name of two binders", c.resolve, (written[0], replace(written[1], sites={**written[1].sites, "a": ["local", "f.r0.b0"]})))
    # An analysis that is an operand counts only where a call can come: up to the first head of variables only.
    operand = dict(q=["prim", "add", ["n", "o"]], n=["case_of", "s", "c", [], "e"], s=["literal", "v"], e=["literal", "v"], o=["literal", "v"], z=["local", "f.r0.x"], y=["local", "f.r2.x"])
    for order, live in (("zqy", False), ("qzy", True)):
        rules = [dict(patterns=[X if k else con(1, X)] if order[0] == "q" else [X], body=b) for k, b in enumerate(order)]
        sites_ = {**operand, "z": ["local", "f.r%d.x" % order.index("z")]}
        data = start(f=dict(parameters=["u"], rules=rules, sites=sites_))
        data["program"]["definitions"]["d"] = entry
        _, definitions, nodes = graph(data)
        c.require((arms.screened(definitions, nodes) is not None) == live, f"screen of the rules {order}")
    results["the screen"] = "a rule after a head of variables only is not live"


def text_cases(results):
    _, definitions, nodes = graph(start(f=RULED))
    f = definitions[1]
    code = c.lower(definitions, nodes, True)
    metadata, rows, bodies = printed(definitions, nodes, code)
    verify = lambda metadata=metadata, rows=rows, bodies=bodies: c.print_check(definitions, nodes, code, metadata, rows, bodies, None, True, True)
    verify()
    n = f.root
    tags, heads = (next(k for k, line in enumerate(metadata) if f"{word}_{n}[]" in line) for word in ("tags", "heads"))
    c.require(metadata[tags] == "static const struct case_tag tags_%d[]={{3,1},{3,0},{0,0}};" % n
              and metadata[heads] == ('static const pattern heads_%d[]={{tags_%d+0,1,2,"f.r0.x"},{tags_%d+1,0,3,"f.r0.y"},{tags_%d+1,0,2,"f.r1.x"},{tags_%d+1,1,0,NULL},{tags_%d+2,0,2,"f.r2.x"},{tags_%d+2,0,3,"f.r2.y"},{tags_%d+2,0,0,NULL}};' % ((n,) * 8)), "text of the heads")
    for name, at, old, new in (
            ("another number", tags, "{3,1}", "{3,2}"), ("another choice", tags, "{3,1}", "{2,1}"), ("a tag too many", tags, "{0,0}", "{3,0},{0,0}"), ("no last tag", tags, ",{0,0}", ""),
            ("another cell", heads, '2,"f.r0.x"', '3,"f.r0.x"'), ("another name", heads, '"f.r0.x"', '"f.r1.x"'), ("a depth too few", heads, f"tags_{n}+0,1", f"tags_{n}+0,0"),
            ("tags of the place before", heads, f"tags_{n}+1,0,3", f"tags_{n}+0,0,3"), ("tags of another node", heads, f"tags_{n}+0", "tags_1+0"),
            ("no last place", heads, ",{tags_%d+2,0,0,NULL}" % n, ""), ("the last place at another tag", heads, "tags_%d+2,0,0" % n, "tags_%d+1,0,0" % n), ("a name for an empty payload", heads, "1,0,NULL", '1,0,"f.r1.y"')):
        c.require(metadata[at].count(old) == 1, name + ": no change")
        reject(results, "Print heads: " + name, "Print", verify, [*metadata[:at], metadata[at].replace(old, new), *metadata[at + 1:]])
    reject(results, "Print heads: the heads twice", "Print heads twice", verify, [*metadata, metadata[heads]])
    reject(results, "Print heads: the tags twice", "Print tags twice", verify, [*metadata, metadata[tags]])
    reject(results, "Print heads: no heads", "Print heads", verify, metadata[:heads] + metadata[heads + 1:])
    reject(results, "Print heads: heads of a case", "Print heads", verify, [*metadata, "static const struct case_tag tags_2[]={{0,0}};", 'static const pattern heads_2[]={{tags_2+0,0,2,"x"},{tags_2+0,0,0,NULL}};'])
    for name, old, new in (("the heads' column is empty", f",heads_{n}}},", ",NULL},"), ("one rule fewer", f",2,3,NULL,heads_{n}", f",2,2,NULL,heads_{n}"), ("a parameter more", f",2,3,NULL,heads_{n}", f",3,3,NULL,heads_{n}"),
                           ("another form", ",RULES,", ",ANALYSIS,")):
        c.require(rows[n].count(old) == 1, name + ": no change")
        reject(results, "Print row: " + name, "Print", verify, metadata, [*rows[:n], rows[n].replace(old, new), *rows[n + 1:]])
    body, search = bodies[1], f"b=a1_match(r,&f,{n}); if(b<0) goto stop;"
    at = body.index(search)
    c.require(body[at - 1:at + 2] == ["body:", search, "if(b==0) {"] and body.count(search) == 1, "text of the search")
    for name, lines in {
            "no search": [], "a search whose stop is ignored": [f"b=a1_match(r,&f,{n});"], "a search of another site": [f"b=a1_match(r,&f,{n - 1}); if(b<0) goto stop;"], "a selection for a search": [f"b=a1_select(r,&f,{n}); if(b<0) goto stop;"],
            "a search twice": [search, search], "a search into another variable": [search.replace("b", "c", 1)]}.items():
        reject(results, "Print body: " + name, "Print", verify, metadata, rows, [bodies[0], [*body[:at], *lines, *body[at + 1:]]])
    reject(results, "Print body: the search before the jumps' head", "Print", verify, metadata, rows, [bodies[0], [*body[:at - 1], search, "body:", *body[at + 1:]]])


def refusal_cases(results):
    """What no image takes yet, and what keeps its report."""
    may = "a definition by rules that may not match"
    for name, rules, wanted in (("no head of variables only", [dict(patterns=[con(1, X), Y], body="t")], may), ("a last head with a tag", [RULED["rules"][0], dict(patterns=[X, con(0)], body="g")], may)):
        sites = {k: v for k, v in RULED["sites"].items() if k in ("t", "l", "m") or len(rules) > 1 and k in ("g", "i", "j")}
        reject(results, "Refused: " + name, wanted, a1_emit.emit, raw(start(f=dict(parameters=["u", "v"], rules=rules, sites=sites))), "production")
    unused = start(f=RULED, g=dict(parameters=["u"], rules=[dict(patterns=[con(0)], body="o")], sites=dict(o=["literal", "v"])))
    reject(results, "Refused: an unused definition that may not match", may, a1_emit.emit, raw(unused), "production")
    entry = start(f=RULED)
    entry["program"]["definitions"][entry["program"]["entry"]] = dict(parameters=["p"], rules=[dict(patterns=[X], body="o")], sites=dict(o=["literal", "v"]))
    reject(results, "Refused: an entry by rules", "E3 entry with one body", a1_emit.emit, raw(entry), "production")
    reject(results, "Refused: a number beyond a machine word", "a case number beyond a machine word", a1_emit.emit, raw(changed(rules=[dict(patterns=[con(1 << 64, X), Y], body="t"), *RULED["rules"][1:]]) | dict(declarations=[["c", (1 << 64) + 1]])), "production")
    text, _ = a1_emit.emit(raw(changed(rules=[dict(patterns=[con((1 << 64) - 1, X), Y], body="t"), *RULED["rules"][1:]]) | dict(declarations=[["c", 1 << 64]])), "production")
    c.require(b"{3,18446744073709551615u}" in text and b"static const size_t ruled[]={" in text and b"a1_match(r,&f," in text, "the largest number")
    results["the largest number"] = "2^64-1"
    data = start(f=RULED)
    _, _, nodes = graph(data)
    c.check_choices(data, nodes)
    f = next(i for i, node in enumerate(nodes) if node.heads)
    for name, wrong in (("in a head", put(nodes, f, heads=head(nodes[f], 0, 0, tags=((2, 1),)))), ("in a written case", put(nodes, 2, tag=(2, 1))), ("beyond the table", put(nodes, 2, tag=(4, 1)))):
        reject(results, "Print: the number of another choice " + name, "Print choice by another name", c.check_choices, data, wrong)
    plain, _ = a1_emit.emit(raw(start(f=dict(parameters=["u", "v"], root="o", sites=dict(o=["literal", "v"])))), "production")
    c.require(b"a1_match" not in plain and b"ruled[]" not in plain and b"heads_" not in plain and b",NULL,0};\nconst image" in plain, "a program without rules")
    results["no rules"] = "no search, no heads"


def exercise():
    results = {}
    for cases in (lowering_cases, order_cases, cell_cases, source_cases, name_cases, text_cases, refusal_cases):
        cases(results)
    return results


if __name__ == "__main__":
    for name, result in exercise().items():
        print(name, result)
