"""certify.py on texts of the real writer: each right text and each harmless change accepted, each planted fault refused for its own reason.

Run under run_capped.py with python -B. No compilation or launch: it takes some seconds. That each fault is a fault was seen once, with the text compiled and
run beside the reference; the last column says what showed it. Those with "nothing" are harmless there and refused all the same."""
from pathlib import Path
import json
import re
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "machine")]
import a1_emit
import certify


# The programs.

def start(name, definitions, value, W=100000, C=100000, declarations=(), stop="no-external-interruption", select=None):
    entry = next(iter(definitions))
    pool = {"zero": 0, "one": 1, "five": 5}  # no two entries hold one value
    label = {0: "zero", 1: "one", 5: "five"}.get(value, "in")
    return dict(batch="C", start=name, pool={**pool, label: value}, builtin_pool=[], admissions={"h": label}, offered=["h"], grant=dict(W=W, C=C),
                declarations=[list(d) for d in declarations], program=dict(entry=entry, definitions=definitions), selection=select or [entry, "entry", 1],
                context=dict(admission="A0", admission_map="M", build="B0", descriptors=dict(canonical="K0", hash="H0", profile="a3b-pair"), export="b", program="P", schedule=stop, scope="serial-root"))


def tree(parameters, root, **sites):
    return dict(parameters=parameters, root=root, sites=sites)


TEST = dict(t=["prim", "compare", ["a", "z"]], a=["local", "f.n"], z=["literal", "zero"])


def loop(value=3, **k):
    """f(n, s) = if n > 0 then f(n - 1, s + n) else s: a self tail call."""
    return start("loop", dict(d=tree(["p"], "c", c=["call", "f", ["x", "y"]], x=["local", "d.p"], y=["literal", "zero"]), f=tree(
        ["n", "s"], "r", r=["case_of", "t", "order", [[2, "again"]], "s0"], **TEST, s0=["local", "f.s"], again=["call", "f", ["m", "u"]], m=["prim", "sub", ["m1", "m2"]],
        m1=["local", "f.n"], m2=["literal", "one"], u=["prim", "add", ["u1", "u2"]], u1=["local", "f.s"], u2=["local", "f.n"])), value, **k)


def deep(value=3, **k):
    """f(n) = if n > 0 then n + f(n - 1) else 0: a frame for each call."""
    return start("deep", dict(d=tree(["p"], "c", c=["call", "f", ["x"]], x=["local", "d.p"]), f=tree(
        ["n"], "r", r=["case_of", "t", "order", [[2, "keep"]], "s0"], **TEST, s0=["literal", "zero"], keep=["let", "again", "sum"], sum=["prim", "add", ["m0", "k"]], m0=["local", "f.n"],
        k=["local", "f.keep"], again=["call", "f", ["m"]], m=["prim", "sub", ["m1", "m2"]], m1=["local", "f.n"], m2=["literal", "one"])), value, **k)


def rules(value=3, **k):
    """A list of `value` ones by rules, taken apart again by a head with two tags, and an arm that keeps its variable while it calls."""
    con = lambda *x: ["con", *x]
    return start("rules", dict(
        d=tree(["p"], "c", c=["call", "g", ["l", "q"]], l=["call", "f", ["x"]], x=["local", "d.p"], q=["local", "d.p"]),
        f=tree(["n"], "r", r=["case_of", "t", "order", [[2, "cons"]], "nil"], **TEST, nil=["case", "list", 0, "e"], e=["tuple", []], cons=["case", "list", 1, "rest"], rest=["call", "f", ["m"]],
               m=["prim", "sub", ["m1", "m2"]], m1=["local", "f.n"], m2=["literal", "one"]),
        g=dict(parameters=["l", "q"], rules=[dict(patterns=[con("list", 1, [con("list", 1, [["var", "t"]])]), ["var", "k"]], body="b0"),
                                             dict(patterns=[con("list", 0, []), ["var", "k"]], body="b1"), dict(patterns=[["var", "a"], ["var", "k"]], body="b2")],
               sites=dict(b0=["call", "g", ["b0a", "b0b"]], b0a=["local", "g.r0.t"], b0b=["prim", "add", ["b0c", "b0d"]], b0c=["local", "g.r0.k"], b0d=["literal", "one"],
                          b1=["local", "g.r1.k"], b2=["tuple", ["b2a", "b2b"]], b2a=["local", "g.r2.k"], b2b=["local", "g.r2.a"]))), value, declarations=[("list", 2)], **k)


def itself(value=3, **k):
    """d(p) = if p > 0 then d(p - 1) else [p, p + p] with one shared operand: the entry loops in its own frame."""
    return start("itself", dict(d=tree(["p"], "r", r=["case_of", "t", "order", [[2, "again"]], "s"], t=["prim", "compare", ["a", "z"]], a=["local", "d.p"], z=["literal", "zero"], again=["call", "d", ["m"]],
                                       m=["prim", "sub", ["m1", "m2"]], m1=["local", "d.p"], m2=["literal", "one"], s=["tuple", ["s1", "s2"]], s1=["local", "d.p"], s2=["prim", "add", ["s3", "s3"]],
                                       s3=["let", "s4", "s5"], s4=["literal", "five"], s5=["local", "d.s3"])), value, **k)


def operand(value=3, **k):
    """An analysis as an operand of a primitive: the edition runs no such program."""
    d = deep(value, **k)
    d["program"]["definitions"]["d"] = tree(["p"], "g", g=["prim", "add", ["h", "i"]], i=["local", "d.p"], h=["case_of", "j", "order", [], "l"], j=["local", "d.p"], l=["local", "d.p"])
    del d["program"]["definitions"]["f"]
    return dict(d, start="operand")


def unused(value=3, **k):
    d = loop(value, **k)
    d["program"]["definitions"]["g"] = tree(["q"], "v", v=["prim", "add", ["v1", "v2"]], v1=["local", "g.q"], v2=["local", "g.q"])
    return dict(d, start="unused")


PROGRAMS = (loop, deep, rules, itself, operand, unused)


# The changes. Each finds its place by the names of sites, not by their numbers.

def text(program, **k):
    return a1_emit.emit(a1_emit.written(program(**k)), "production")[0].decode()


def swap(t, old, new, count=1):
    assert t.count(old) >= 1, old
    return t.replace(old, new, count)


def row(t, site):
    """(number, columns) of the first row of a site."""
    lines = t[t.index("nodes[]={") :].split("\n")[1:]
    i = next(i for i, l in enumerate(lines) if l.split(",")[1] == f'"{site}"')
    return i, lines[i][1:-2].split(",")


def column(t, site, k, new):
    i, c = row(t, site)
    return swap(t, "{" + ",".join(c) + "},", "{" + ",".join([*c[:k], str(new), *c[k + 1:]]) + "},")


def step(t, site, helper="step"):
    return f"if(!a1_{helper}(r,&f,{row(t, site)[0]})) goto stop;\n"


def table(t, name, change):
    """A table's size, where it is declared and in the image row."""
    n = int(re.search(rf"loom_a1_{name}\[(\d+)\]", t)[1])
    t = t.replace(f"loom_a1_{name}[{n}]", f"loom_a1_{name}[{change(n)}]")
    head, image, tail = t.partition("static const image program={")
    c = tail.split(",")
    c[{"tickets": 6, "sets": 12, "positions": 13}[name]] = str(change(n))
    return head + image + ",".join(c)


def cells(t, site):
    return int(row(t, site)[1][12])


def frames(t):
    """The jump of `loop` made a call with a frame of its own. The tables are large enough for it."""
    a, b = t.index(step(t, "f.again", "tail")), t.index("goto body;\n") + len("goto body;\n")
    m, u, i = cells(t, "f.m"), cells(t, "f.u"), row(t, "f.again")[0]
    t = t[:a] + step(t, "f.again") + (f"{{ cell pass[2]={{frame[{m}],frame[{u}]}};\nframe[{m}]=(cell){{0}};\nframe[{u}]=(cell){{0}};\nif(!definition_1(r,&f,{i},pass)) goto stop; }}\n"
                                      f"if(!a1_release(r,&f,2,false)) return false;\n") + t[b:]
    return table(swap(t, "body:\n", ""), "tickets", lambda n: 400)


def visits(t):
    """The two copies of a shared operand as two sites."""
    one = [i for i, l in enumerate(t[t.index("nodes[]={"):].split("\n")[1:]) if ",LITERAL," in l]
    t = re.sub(r"static const size_t first.*\n", "", t)
    t = re.sub(r"written\[\]=\{.*\};", "written[]={" + "".join(f"{i}," for i in one) + "0};", t)
    return swap(swap(t, "},first,", "},NULL,"), "written,3,", "written,4,") if "},first," in t else swap(swap(t, ",first,", ",NULL,"), "written,3,", "written,4,")


def release(cell, bad="false"):
    return f"if(!a1_release(r,&f,{cell},false)) return {bad};\n"


def let_cell(t):
    return column(t, "f.again", 12, row(t, "f.keep")[1][11])


def exchange(t, a, b):
    """Two neighbouring lines."""
    return swap(t, a + b, b + a)


def renumber(t, last="d"):
    """The rows of definition `last` after all the others."""
    head, middle = t.split("nodes[]={\n")
    lines = middle.split("\n")
    end = lines.index("};")
    old = [l[1:-2].split(",") for l in lines[:end]]
    order = [0] + [i for i in range(1, end) if old[i][8] != f'"{last}"'] + [i for i in range(1, end) if old[i][8] == f'"{last}"']
    new = {str(i): str(k) for k, i in enumerate(order)}
    array = lambda o: o[1] + new[o[2]] + "[]={" + ",".join(new[x] for x in o[3].split(",")) + "};"
    head = re.sub(r"(size_t args_)(\d+)\[\]=\{([^}]*)\};", array, head)
    head = re.sub(r"(arm arms_)(\d+)\[", lambda o: o[1] + new[o[2]] + "[", head)
    head = re.sub(r"written\[\]=\{(.*)\};", lambda o: "written[]={" + ",".join(new[x] for x in o[1].split(",")) + "};", head)
    rows = []
    for i in order:
        c = list(old[i])
        c[6], c[15] = new[c[6]], new[c[15]]
        c[13], c[18] = (re.sub(r"(args_|arms_)(\d+)", lambda o: o[1] + new[o[2]], x) for x in (c[13], c[18]))
        rows.append("{" + ",".join(c) + "},")
    tail = "\n".join(lines[end:])
    tail = re.sub(r"(a1_(?:open|step|bind|tail|jump|enter|select)\(r,&f,)(\d+)", lambda o: o[1] + new[o[2]], tail)
    tail = re.sub(r"(definition_\d+\(r,&f,)(\d+)", lambda o: o[1] + new[o[2]], tail)
    return head + "nodes[]={\n" + "\n".join(rows) + "\n" + re.sub(r"case (\d+):", lambda o: f"case {new[o[1]]}:", tail)


def move_cell(t):
    """The temporaries of `f.m` and `f.u1` of `loop` in the cells 6 and 5 in place of 5 and 6."""
    a, b = cells(t, "f.m"), cells(t, "f.u1")
    t = column(column(t, "f.m", 12, b), "f.u1", 12, a)
    return swap(t, step(t, "f.u") + release(cells(t, "f.u2")) + release(b), step(t, "f.u") + release(cells(t, "f.u2")) + release(a))


# (what, program, change, words of the refusal, what showed that it is wrong)
WRONG = [
    ("a tail call takes a frame", loop, frames, "in place of ('tail'", "a loop of 70 turns"),
    ("a table of 20 tickets", deep, lambda t: table(t, "tickets", lambda n: 20), "tickets", "a depth of 12"),
    ("a table of one ticket too few", loop, lambda t: table(t, "tickets", lambda n: 7), "tickets: 8 needed", "any value but 0"),
    ("an arm for another alternative", loop, lambda t: swap(t, "{{2,", "{{0,"), "arm", "any value but 0"),
    ("copies counted as two sites", itself, visits, "written literals", "the second visit"),
    ("a jump keeps a variable", loop, lambda t: swap(t, step(t, "f.again", "tail") + release(2), step(t, "f.again", "tail")), "jump", "the second turn"),
    ("a sweep of one cell", loop, lambda t: swap(t, "for(size_t i=10;", "for(size_t i=1;"), "stop part", "a stop: values held"),
    ("a stop that leaves at once", loop, lambda t: swap(t, step(t, "f.m2"), step(t, "f.m2").replace("goto stop", "return false")), "step", "a stop: values held"),
    ("no projection of a stop", loop, lambda t: swap(t, "return a1_project(r)?M1_DONE:M1_INCOMPLETE;", "return M1_DONE;"), "stop part", "a stop"),
    ("a stop that goes on", loop, lambda t: swap(t, step(t, "f.m1"), step(t, "f.m1").replace("if(!", "(void)").replace(")) goto stop", ")")), "step", "a stop"),
    ("a sample forgotten", loop, lambda t: swap(t, "if(!a1_project(r)) {", "r->sampled=false;\nif(!a1_project(r)) {"), "step", "linked-exact alone"),
    ("a formal never released", loop, lambda t: swap(t, release(1) + release(0) + "return true;", release(1) + "return true;"), "values left", "values held"),
    ("a read that hides its let", deep, lambda t: column(t, "f.k", 15, 0), "binder of row", "the record"),
    ("the callee's names exchanged", loop, lambda t: swap(t, '{"f.n","f.s"}', '{"f.s","f.n"}'), "formals", "the record"),
    ("a read of the other formal", loop, lambda t: column(t, "f.u2", 11, 1), "binder of row", "any value but 0"),
    ("a variable's name", loop, lambda t: swap(t, '"f.r.b0"}}', '"f.r.b1"}}'), "arm", "the record"),
    ("a tag of a head", rules, lambda t: swap(t, "={{3,1},{3,1},", "={{3,1},{3,0},"), "tags of a head", "a list of two"),
    ("two variables of a head exchanged", rules, lambda t: swap(swap(swap(t, '"g.r2.a"', "@"), '"g.r2.k"', '"g.r2.a"'), "@", '"g.r2.k"'), "variable of a head", "a list of odd length"),
    ("a program that may not run", operand, lambda t: re.sub(r'"analysis as a live primitive operand[^"]*"', "NULL", t), "operand", "every start"),
    ("a let into the cell of its value", deep, let_cell, "full cell", "any value but 0"),
    ("another operation", loop, lambda t: column(t, "f.u", 3, "SUB"), "row", "any value but 0"),
    ("another literal", loop, lambda t: column(t, "f.m2", 2, '"zero"'), "names of row", "any value but 0"),
    ("the wrong path number", loop, lambda t: swap(t, "} else if(b==1) {", "} else if(b==2) {"), "step", "the end of the loop"),
    ("a set opened late", loop, lambda t: exchange(t, step(t, "d.c", "open"), step(t, "d.x")), "in place of ('open'", "every start"),
    ("two arguments in the other order", loop, lambda t: exchange(t, step(t, "d.x"), step(t, "d.y")), "in place of ('step'", "the record"),
    ("two arguments passed crosswise", loop, lambda t: swap(t, "={frame[1],frame[2]};", "={frame[2],frame[1]};"), "arguments of a call", "any value but 0"),
    ("an operand released before its use", loop, lambda t: swap(t, step(t, "f.u"), release(cells(t, "f.u1")) + step(t, "f.u")), "is not in cell", "any value but 0"),
    ("a definition of a macro", loop, lambda t: swap(t, '#include "a1.h"\n', '#include "a1.h"\n#define A1_LIMIT 5\n'), "line", "nothing"),
    ("a step missing where nothing calls", unused, lambda t: swap(t, step(t, "g.v2"), ""), "in place of ('step'", "nothing"),
    ("literals in another order", loop, lambda t: re.sub(r"written\[\]=\{(\d+),(\d+)", r"written[]={\2,\1", t), "written literals", "nothing"),
]
# (what, program, change): texts that another writer could print, with the same records
HARMLESS = [
    ("larger tables", deep, lambda t: table(table(table(t, "tickets", lambda n: n + 9), "sets", lambda n: n + 1), "positions", lambda n: n + 1)),
    ("the least table of tickets", loop, lambda t: table(t, "tickets", lambda n: 8)),
    ("a release as late as can be", loop, lambda t: swap(swap(t, release(cells(t, "f.m2")) + release(cells(t, "f.m1")) + step(t, "f.u1") + step(t, "f.u2") + step(t, "f.u"),
                                                               step(t, "f.u1") + step(t, "f.u2") + step(t, "f.u")), step(t, "f.again", "tail"),
                                                          release(cells(t, "f.m2")) + release(cells(t, "f.m1")) + step(t, "f.again", "tail"))),
    ("declarations in another order", loop, lambda t: exchange(t, *(x + "\n" for x in t.split("\n")[1:3]))),
    ("other words for a cell", loop, lambda t: t.replace("destination root", "destination first")),
    ("two temporaries in each other's cells", loop, move_cell),
    ("the rows of the entry last", loop, renumber),
]


class Certify(unittest.TestCase):
    maxDiff = None

    def verdict(self, program, t):
        return certify.check(program(), t.encode())

    def test_right_texts(self):
        for program in PROGRAMS:
            for value in (0, 3):
                with self.subTest(program.__name__, value=value):
                    self.assertEqual(certify.check(program(value), text(program, value=value).encode())[0], True)

    def test_harmless_changes(self):
        for name, program, change in HARMLESS:
            with self.subTest(name):
                t = text(program)
                new = change(t)
                self.assertNotEqual(new, t)
                accepted, why = self.verdict(program, new)
                self.assertTrue(accepted, why)

    def test_wrong_texts(self):
        for name, program, change, words, _ in WRONG:
            with self.subTest(name):
                t = text(program)
                new = change(t)
                self.assertNotEqual(new, t)
                accepted, why = self.verdict(program, new)
                self.assertFalse(accepted)
                self.assertIn(words, why)

    # One small change at a time, everywhere. What may be accepted is listed.

    def refused(self, program, lines, note):
        if certify.check(program(), "\n".join(lines).encode())[0]:
            self.found.append((program.__name__, note))

    def test_every_line(self):
        """Each line left out, and each line twice."""
        free = re.compile(r'if\(i==\d+\) return|case \d+:|break;|switch|if\(i==SIZE_MAX|static bool definition_\d+|A1_GUARD\(stack_call|int b;')
        self.found = []
        for program in (loop, rules, itself, unused):
            lines = text(program).split("\n")
            for k, line in enumerate(lines):
                if not free.match(line):
                    self.refused(program, lines[:k] + lines[k + 1:], "without " + line)
                    self.refused(program, lines[:k] + [line] + lines[k:], "twice " + line)
        self.assertEqual(self.found, [])

    def test_every_entry(self):
        """Each number, name and text in the tables, the rows and the bodies, changed."""
        self.found = []
        other = lambda x: x[:-1] + 'X"' if x[0] == '"' else str(int(x) + 1) if x.isdigit() else "nodes" if x != "nodes" else "written"
        for program in (loop, deep, rules, itself):
            lines = text(program).split("\n")
            end = next(k for k, line in enumerate(lines) if line.startswith("const char *a1_empty"))
            for k, line in enumerate(lines[:end]):
                if line.startswith("A1_GUARD") or line.startswith("volatile"):
                    continue
                for m in re.finditer(r'"[^"]*"|\b[A-Za-z_]\w*\b|\b\d+\b', line):
                    changed = lines[:k] + [line[:m.start()] + other(m[0]) + line[m.end():]] + lines[k + 1:]
                    self.refused(program, changed, line[:m.start()] + ">>" + line[m.start():])
        # The body never names these cells: the runtime itself takes the value out (a subject, a let's value, an argument of a jump), or none comes (a tail call).
        free = {"f.t", "f.m", "f.u", "f.again", "d.t", "d.m", "d.s4", "d.again", "g.b0", "g.b0b"}
        self.assertEqual([x for x in self.found if x[1].split(",")[1].strip('"') not in free or not x[1].split(",")[12].startswith(">>")], [])

    def test_documents(self):
        """A right text beside a document that says something else, or that has a ground."""
        def edit(program, change):
            d = json.loads(json.dumps(program()))
            f = d["program"]["definitions"]
            change(d, f)
            return certify.check(d, text(program).encode())[0]
        cases = {
            "profile of edition 2": (loop, lambda d, f: d["context"]["descriptors"].update(profile="a2-pair")),
            "rules without their row": (rules, lambda d, f: d["context"]["descriptors"].update(profile="a3a-pair")),
            "a choice declared twice": (rules, lambda d, f: d["declarations"].append(["list", 2])),
            "a built-in choice declared": (rules, lambda d, f: d["declarations"].append(["truth", 2])),
            "a choice with another count": (rules, lambda d, f: d["declarations"].__setitem__(0, ["list", 3])),
            "one site more": (loop, lambda d, f: f["f"]["sites"].update(more=["literal", "one"])),
            "one definition more": (loop, lambda d, f: f.update(g=f["d"])),
            "an arm twice": (loop, lambda d, f: f["f"]["sites"]["r"][3].append([2, "s0"])),
            "no else": (loop, lambda d, f: f["f"]["sites"]["r"].__setitem__(4, None)),
            "a call with an argument more": (loop, lambda d, f: f["d"]["sites"]["c"][2].append("x")),
            "a formal more": (loop, lambda d, f: f["f"]["parameters"].append("m9")),
            "a rule less": (rules, lambda d, f: f["g"]["rules"].pop()),
            "a pattern less": (rules, lambda d, f: f["g"]["rules"][0]["patterns"].pop()),
            "a local of nothing": (loop, lambda d, f: f["f"]["sites"].update(s0=["local", "f.x"])),
            "a case number beyond the count": (rules, lambda d, f: f["f"]["sites"]["nil"].__setitem__(2, 2)),
        }
        for name, (program, change) in cases.items():
            with self.subTest(name):
                self.assertFalse(edit(program, change))

    def test_never_run(self):
        """Texts that are only read here: some would leave their frame, and some have the ground of their document in them too."""
        def twice(d):
            d["declarations"].append(["list", 2])

        def far(d):
            d["program"]["definitions"]["f"]["sites"]["r"][3][0][0] = 3

        def beyond(d):
            d["program"]["definitions"]["f"]["sites"]["nil"][2] = 2
        cases = {
            "a cell outside the frame": (loop, None, lambda t: column(t, "f.t", 12, 10), "outside the frame"),
            "a root that leaves with 0": (loop, None, lambda t: swap(t, release(0, "M1_INVALID"), release(0)), "release"),
            "a row with a column more": (loop, None, lambda t: swap(t, ",0,0,0,NULL,NULL},", ",0,0,0,NULL,NULL,0},"), "node columns"),
            "an image with a column more": (loop, None, lambda t: re.sub(r"(image program=.*)\};", r"\1,0};", t), "image columns"),
            "a word after the text": (loop, None, lambda t: t + "x", "text not plain"),
            "another first line": (loop, None, lambda t: swap(t, "a1.h", "a2.h"), "first line"),
            "a choice declared twice in both": (rules, twice, lambda t: swap(t.replace('{"list","2"},', '{"list","2"},{"list","2"},'), "declared,1,choices,4,", "declared,2,choices,5,"), "ground"),
            "an arm out of range in both": (loop, far, lambda t: swap(t, "{{2,", "{{3,"), "ground"),
            "a case number out of range in both": (rules, beyond, lambda t: column(t, "f.nil", 17, 2), "alternative"),
        }
        for name, (program, document, change, words) in cases.items():
            with self.subTest(name):
                d, c = program(), change(text(program))
                self.assertNotEqual(c, text(program))
                if document:
                    document(d)
                accepted, why = certify.check(d, c.encode())
                self.assertFalse(accepted)
                self.assertIn(words, why)

    def test_subject(self):
        import a2_subject
        digest = a1_emit.digest(a2_subject.record(json.loads(a1_emit.written(loop()))))
        self.assertTrue(certify.check(loop(), text(loop).encode(), digest)[0])
        self.assertEqual(certify.check(loop(), text(loop).encode(), "0" * 64), (False, "subject"))

    def test_another_program(self):
        """A right text of another program is no right text of this one."""
        for a in PROGRAMS:
            for b in PROGRAMS:
                if a is not b:
                    with self.subTest(a.__name__, text=b.__name__):
                        self.assertFalse(self.verdict(a, text(b))[0])


if __name__ == "__main__":
    unittest.main()
