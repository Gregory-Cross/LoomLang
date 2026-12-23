"""Is this C text a right translation of this program?  python -B certify.py START.json PROGRAM.C

For one program of edition 3 and the text that calls.py printed for it (without the prefix of #defines). Accepts only if every image row says what
its site says, and every path through every body does what the program does there, in the same order, and stops as it must. Then, given the facts about
the runtime in CERTIFY.md, the record equals the reference's for every offer of this program, or the image refuses the offer.

It stands alone: it imports nothing of the writer. It does not compare with a text of its own. These are free, since no record shows them: the
numbers of the sites, the cells, when a value is released, the order of the declarations and bodies, tables that are larger than needed, and the
words of diagnostics. Everything else that it can't read, it refuses. That says nothing about the text.

Not checked: in which order a stop empties the cells (no record and no count shows it; the writer's own check asks for it); that the start is
admissible (the reader does that); E1, E2 and images that only report. The digest of the subject is compared if the caller gives one that another tool
made. With a wrong digest the image refuses every offer of this program.

Words. A cell holds a value: ("node", i) is that of site i, ("param", j) an argument, ("var", i, k, j) the variable of path k (and place j) at site i."""
import json
import re
import sys

DEPTH = 64  # A1_DEPTH: the runtime stops before one more frame
LIMIT = 200_000  # steps of one check
BUILT_IN = [("option", 2), ("order", 3), ("truth", 2)]
SITED = {"open", "step", "enter", "match", "tail"}
PRIMITIVES = {"add", "sub", "compare"}


class Refused(Exception):
    pass


def need(test, why):
    if not test:
        raise Refused(why)


# 1. The text. Each line has one form here, and nothing is left over.

NUMBER = r"(0|[1-9][0-9]*)"
STRING = r'"(?:[A-Za-z0-9_. -]|\\[0-3][0-7][0-7])*"'  # no other escape, no trigraph
ATOM = rf"(?:{STRING}|&?[A-Za-z_][A-Za-z0-9_]*(?:\+{NUMBER[1:-1]})?|{NUMBER[1:-1]}u?)".replace("0|[1", "(?:0|[1").replace("]*)?", "]*))?").replace("]*u?)", "]*)u?)")
TABLES = {"loom_a1_tickets": "ticket", "loom_a1_visits": "uint64_t", "loom_a1_sets": "argument_set", "loom_a1_positions": "producer", "loom_a1_subjects": "open_subject"}
KINDS = {"args": "size_t ", "formals": "char *const ", "arms": "arm ", "tags": "struct case_tag ", "heads": "pattern "}
SINGLE = {"written": "size_t ", "ruled": "size_t ", "first": "size_t ", "declared": "m1_choice ", "choices": "m1_choice ", "spoiled": "char *const "}
FILL = ["A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {", "volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })"]
GIVEN = {"const image *a1_image(void) { return &program; }", "m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }",
         "cell loom_a1_projection={0};"}
HEAD = "static __attribute__((noinline,unused)) bool definition_%d(run *r,activation *caller,size_t call,cell *pass) {"
FRAME = ("activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,"
         ".level=caller->level+1};")
ROOT = "static __attribute__((noinline)) m1_status root(run *r) {"
ROOT_END = ["return a1_project(r)?M1_DONE:M1_INCOMPLETE;", "}"]
NAMING = {"const char *a1_empty(size_t i,bool read) {": ('return read?"empty read source projection":"empty projection"; }',),
          "const char *a1_full(size_t i) {": ('return "full destination projection"; }',),
          "const char *a1_cell_name(size_t call,size_t i,bool read) {": ("} return a1_empty(i,read); }",),
          "const char *a1_cell_full(size_t call,size_t i) {": ("} return a1_full(i); }",)}
WORDS = [rf'if\(i=={NUMBER}\) return read\?"empty read source [^"]*":"empty [^"]*";', rf'if\(i=={NUMBER}\) return "full destination [^"]*";', rf"case {NUMBER}:"]
PLAIN = {"break;", "switch(call) {", "if(i==SIZE_MAX) return a1_empty(i,read);", "if(i==SIZE_MAX) return a1_full(i);"}
STEPS = [(name, re.compile(form)) for name, form in {
    "helper": rf"if\(!a1_(open|step|return|move|bind|tail|jump|enter)\(r,&f,{NUMBER}\)\) goto stop;",
    "choose": rf"b=a1_(select|match)\(r,&f,{NUMBER}\); if\(b<0\) goto stop;",
    "receive": rf"if\(!a1_receive\(r,&f,{NUMBER},pass\+{NUMBER}\)\) return false;",
    "release": rf"if\(!a1_release\(r,&f,{NUMBER},false\)\) return (false|M1_INVALID);",
    "pass": rf"\{{ cell pass\[{NUMBER}\]=\{{([^{{}}]+)(,\{{NULL,0,0\}})?\}};",
    "clear": rf"frame\[{NUMBER}\]=(?:\(cell\)\{{0\}}|pass\[{NUMBER}\]);",
    "call": rf"if\(!definition_{NUMBER}\(r,&f,{NUMBER},pass\)\) goto stop; \}}",
    "arm": rf"\}} else if\(b=={NUMBER}\) \{{"}.items()]


def atoms(text):
    """The parts of an initializer between its commas."""
    found = text.split(",") if text else []  # a string has no comma: STRING
    need(all(re.fullmatch(ATOM, x) for x in found), "initializer " + text[:60])
    return found


def number(x):
    need(re.fullmatch(NUMBER + "u?", x), "number " + x[:30])
    return int(x.rstrip("u"))


def string(x):
    """The bytes of a C string, or None for NULL."""
    if x == "NULL":
        return None
    need(re.fullmatch(STRING, x), "string " + x[:60])
    return re.sub(rb"\\([0-7]{3})", lambda o: bytes([int(o[1], 8)]), x[1:-1].encode())


def rows(text):
    """The atoms of {..},{..}, one list for each brace."""
    need(re.fullmatch(r"\{[^{}]*\}(,\{[^{}]*\})*", text), "rows " + text[:60])
    return [atoms(row) for row in text[1:-1].split("},{")]


class Text:
    """The tables, node rows, image row and bodies of a text."""

    def __init__(self, raw):
        need(raw.isascii() and raw.endswith(b"\n"), "text not plain")
        self.lines, self.at = raw.decode().split("\n")[:-1], 0
        self.size, self.array, self.nodes, self.bodies, self.image = {}, {}, [], {}, None
        need(self.next() == '#include "a1.h"', "first line")
        given, prototypes = set(), set()
        while self.at < len(self.lines):
            line = self.next()
            if m := re.fullmatch(rf"(\w+) (loom_a1_\w+)\[{NUMBER}\]=\{{0\}};", line):
                need(TABLES.get(m[2]) == m[1] and m[2] not in self.size and self.image is None, "table " + line)
                need(int(m[3]) > 0, "zero-size declared table")
                self.size[m[2]] = int(m[3])
            elif m := re.fullmatch(r"static const ((?:struct )?\w+ (?:\*const )?)(\w+?)(?:_(\d+))?\[\]=\{(.+)\};", line):
                need(not self.nodes, "metadata declaration after node rows")
                name = (m[2], int(m[3])) if m[3] else m[2]
                need((KINDS if m[3] else SINGLE).get(m[2]) == m[1] and name not in self.array and str(name[1]) == m[3] if m[3] else SINGLE.get(m[2]) == m[1]
                     and name not in self.array, "array " + line[:60])
                if isinstance(name, tuple) and name[0] == "heads":
                    need(("tags",name[1]) in self.array,"heads before tags")
                self.array[name] = rows(m[4]) if m[4][0] == "{" else atoms(m[4])
            elif line == "static const node nodes[]={" and not self.nodes:
                while (line := self.next()) != "};":
                    need(line[:1] == "{" and line[-2:] == "},", "node row")
                    self.nodes.append(atoms(line[1:-2]))
                    need(len(self.nodes[-1]) == 20, "node columns")
            elif line.startswith("static const image program={") and self.image is None:
                need(self.nodes and "cell loom_a1_projection={0};" in given and line.endswith("};") and line.count("{NULL,NULL}") == 1, "image row")
                self.image = atoms(line[28:-2].replace("{NULL,NULL}", "NULL"))
            elif line == FILL[0] and "fill" not in given:
                need(self.next() == FILL[1], "fill")
                given.add("fill")
            elif line in GIVEN and line not in given:
                if line.startswith("const image"): need(self.image is not None, "image accessor before image")
                if line.startswith("m1_status"): need("root" in self.bodies, "root wrapper before body")
                given.add(line)
            elif m := re.fullmatch(rf"static bool definition_{NUMBER}\(run \*,activation \*,size_t,cell \*\);", line):
                n = int(m[1])
                need(n not in prototypes and not self.bodies, "duplicate or late prototype")
                prototypes.add(n)
            elif line in NAMING and line not in given:
                given.add(line)
                self.naming(line)
            elif line == ROOT and "root" not in self.bodies:
                need(self.image is not None and "fill" in given, "body before image or fill")
                self.bodies["root"] = self.body(True)
            elif (m := re.match(r"static .* bool definition_(\d+)\(", line)) and line == HEAD % int(m[1]) and int(m[1]) not in self.bodies:
                need(self.image is not None and "fill" in given and int(m[1]) in prototypes, "body before its declaration")
                self.bodies[int(m[1])] = self.body(False)
            else:
                raise Refused("line " + line[:80])
        need(len(given) == 4 + len(NAMING) and self.image and self.nodes and "root" in self.bodies, "a part is missing")
        need(prototypes == set(self.bodies)-{"root"}, "prototype/body correspondence")
        # Every array must be referenced by the image or a row; tags belong to heads.
        names = {"written", "declared", "choices", "spoiled"}
        for optional in ("first", "ruled"):
            if optional in self.image: names.add(optional)
        for r in self.nodes:
            for column in (13,14,18,19):
                if r[column] == "NULL": continue
                m = re.fullmatch(r"(args|formals|arms|heads)_([0-9]+)", r[column])
                need(m and str(int(m[2]))==m[2], "array reference or aliased suffix")
                kind, n = m[1], int(m[2]); names.add((kind,n))
                if kind == "heads": names.add(("tags",n))
        need(set(self.array) == names, "unused or missing array")
        tables = {"loom_a1_tickets","loom_a1_visits"}
        tables.update(x for x in TABLES if x in self.image)
        need(set(self.size) == tables, "unused or missing backing table")

    def naming(self, head):
        switched = "a1_cell" in head
        isread = "bool read" in head
        word = WORDS[0 if isread else 1]
        if switched:
            need(self.next() == ("if(i==SIZE_MAX) return a1_empty(i,read);" if isread else "if(i==SIZE_MAX) return a1_full(i);"), "diagnostic projection")
            need(self.next() == "switch(call) {", "diagnostic switch")
        cases, indices = set(), set()
        in_group = False
        while (inside := self.next()) not in NAMING[head]:
            if switched and (m := re.fullmatch(rf"case {NUMBER}:", inside)):
                n = int(m[1])
                need(n not in cases and (not in_group or not indices), "diagnostic case order")
                cases.add(n); in_group = True
            elif switched and inside == "break;":
                need(in_group, "diagnostic break")
                in_group = False; indices = set()
            else:
                need((not switched or in_group) and re.fullmatch(word, inside), "diagnostic grammar")
                need(all(re.fullmatch(STRING, s) for s in re.findall(r'"[^"]*"', inside)), "diagnostic string")
                m = re.match(r"if\(i==(\d+)\)", inside); n = int(m[1])
                need(n not in indices, "duplicate diagnostic index")
                indices.add(n)
        need(not in_group, "unterminated diagnostic case")

    def next(self):
        need(self.at < len(self.lines), "end of the text")
        self.at += 1
        return self.lines[self.at - 1]

    def body(self, top):
        """(size of the frame, steps). What follows `stop:` must be the one text that sweeps the whole frame."""
        bad = "M1_INVALID" if top else "false"
        line = self.next()
        m = re.fullmatch(rf"cell frame\[{NUMBER}\]=\{{0\}};" + (r" activation f=\{\.cells=frame\};" if top else ""), line)
        need(m and int(m[1]), "frame " + line)
        need(top or self.next() == FRAME, "activation")
        steps = self.block(top, bad, {"stop:"})
        # A declaration in a nested block cannot establish the outer b.
        declared = [s for s in steps if s[0] == "declare_b"]
        def chooses(xs):
            return any(s[0] in ("select","match") for s in xs)
        need(len(declared) == int(chooses(steps)), "int b declaration/usage")
        need(not declared or steps[0] == ("declare_b",) or (not top and steps[:2]==[("void_pass",),("declare_b",)]), "int b outside prologue")
        for line in (f"if(r->fault) return {bad};", f"for(size_t i={m[1]};i-->0;) if(!a1_release(r,&f,i,true)) return {bad};", "a1_abandon(r,&f);",
                     *(("if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }", *ROOT_END)
                       if top else ("return false;", "}"))):
            need(self.next() == line, "stop part")
        return int(m[1]), steps

    def block(self, top, bad, ends):
        steps = []
        while (line := self.next()) not in ends:
            if line == "body:":
                steps.append(("body",))
            elif line == "int b;":
                need((not steps or (not top and steps == [("void_pass",)])) and ends == {"stop:"}, "int b outside function prologue")
                steps.append(("declare_b",))
            elif line == "(void)pass;":
                need(not top and not steps and ends == {"stop:"}, "pass declaration")
                steps.append(("void_pass",))
            elif line == "a1_close(r,&f);" and not top:
                steps.append(("close",))
            elif line == "A1_GUARD(stack_call,fill();)":
                steps.append(("nothing",))
            elif line == "return true;" and not top:
                steps.append(("done",))
            elif top and line == "if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }":
                need([self.next(), self.next()] == ["if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;", "return M1_DONE;"], "projection")
                steps.append(("done",))
            else:
                steps.append(self.step(line, top, bad))
        self.last = line
        return steps

    def step(self, line, top, bad):
        name, m = next(((name, m) for name, form in STEPS if (m := form.fullmatch(line))), (None, None))
        need(m, "step " + line[:80])
        if name == "helper":
            need(m[1] != "jump" or self.next() == "goto body;", "jump")
            return m[1], int(m[2])
        if name == "receive":
            need(not top and m[1] == m[2], "receive")
            return "receive", int(m[1])
        if name == "release":
            need(m[2] == bad, "release")
            return "release", int(m[1])
        if name == "choose":  # `b` is read at once, so nothing can come between
            paths = []
            if self.at < len(self.lines) and self.lines[self.at] == "if(b==0) {":
                self.next()
                while True:
                    paths.append(self.block(top, bad, {"}", f"}} else if(b=={len(paths) + 1}) {{"}))
                    if self.last == "}":
                        break
            return m[1], int(m[2]), paths
        need(name == "pass", "step out of place " + line[:60])
        cells = [int(c[6:-1]) for c in m[2].split(",") if re.fullmatch(rf"frame\[{NUMBER}\]", c)]
        need(len(cells) == len(m[2].split(",")) == len(set(cells)) == int(m[1]) - bool(m[3]), "pass")
        left = set(cells)
        while left:
            c = STEPS[5][1].fullmatch(self.next())
            need(c and int(c[1]) in left and (c[2] is None or m[3] and int(c[2]) == len(cells)), "clear")
            left.remove(int(c[1]))
        while (line := self.next()) == "A1_GUARD(stack_call,fill();)":
            pass
        c = STEPS[6][1].fullmatch(line)
        need(c, "call " + line[:60])
        return "call", int(c[1]), int(c[2]), cells


# 2. The rows against the program.

def children(item):
    op = item[0]
    if op == "case_of":
        return [item[1], *(body for _, body in item[3]), *([] if item[4] is None else [item[4]])]
    return {"local": [], "literal": [], "tuple": item[1], "call": item[-1], "prim": item[-1], "case": item[3:]}.get(op, item[1:])


def line_of(pattern):
    tags = []
    while pattern[0] == "con":
        tags.append((pattern[1], pattern[2]))
        if not pattern[3]:
            return tags, None
        pattern, = pattern[3]
    return tags, pattern[1]


class Tree:
    """The nodes as the program has them. Each comes from one place of the program, and its row must say so."""

    def __init__(self, start, text):
        self.text, self.nodes, program = text, text.nodes, start["program"]
        self.definitions, self.entry = program["definitions"], program["entry"]
        self.reserved_first = {self.entry.encode()} | {string(row[9]) for row in self.nodes if row[3] == "CALL"}
        self.profile = profile = start["context"]["descriptors"]["profile"]
        need(profile in ("a3a-pair", "a3b-pair"), "profile outside edition 3")
        pairs = start["declarations"]
        pairs = [tuple(p) for p in (pairs.items() if isinstance(pairs, dict) else pairs)]
        names = [n for n, _ in pairs]
        need(len(set(names)) == len(names) and not set(names) & {n for n, _ in BUILT_IN}, "declarations with a ground")
        table = BUILT_IN + sorted(pairs, key=lambda p: p[0].encode())
        self.counts, self.numbers = dict(table), {n: i for i, (n, _) in enumerate(table)}
        for name, want in (("declared", pairs), ("choices", table)):
            need(text.array.get(name) is not None and [(string(a), string(b)) for a, b in text.array[name]] == [(n.encode(), b"%d" % c) for n, c in want] + [(None, None)], name)
        need(text.array.get("spoiled") == ["NULL"], "spoiled")
        self.site, self.children, self.variable, self.copies, self.root, self.ruled, self.steps = {}, {}, {}, {}, {}, [], 0
        need(2 <= len(self.nodes) <= 8000001, "image row count")
        tops = {}
        for i, row in enumerate(self.nodes[1:], 1):
            if row[6] == "0":
                need(i+1==len(self.nodes) or string(row[8])!=string(self.nodes[i+1][8]), "root not last row of definition")
                need(tops.setdefault(string(row[8]), i) == i, "two roots")
        need(set(tops) == {n.encode() for n in self.definitions}, "roots")
        for name, d in self.definitions.items():
            self.root[name] = tops[name.encode()]
            scope = {f"{name}.{p}": [("param", j)] for j, p in enumerate(d["parameters"])}
            if "rules" in d:
                need(profile == "a3b-pair", "rules in this profile")
                self.rules(name, d, tops[name.encode()])
            else:
                self.visit(name, d["root"], tops[name.encode()], 0, 0, scope)
            need({occ for n, occ in self.copies if n == name} - {"rules."} == set(d["sites"]), "sites of " + name)
        need(len(self.site) == len(self.nodes) - 1, "a row of no site")
        self.check_image(start, profile, pairs, table)

    def row(self, i, name, occ, op, parent, position, below, literal=None, callee=None, tag=(0, 0), arms=False, heads=False):
        """The columns that follow from the program. `binding`, `binder_site` and `dest` stand in self.cell."""
        need(0 < i < len(self.nodes) and i not in self.site, "node used twice or missing")
        r, b = self.nodes[i], lambda x: None if x is None else x.encode()
        need([string(x) for x in (r[0], r[1], r[2], r[8], r[9])] == [b(x) for x in (occ, f"{name}.{occ}", literal, name, callee)], f"names of row {i}")
        need(r[3] == op.upper() and [number(x) for x in r[4:8] + r[10:11] + r[16:18]] == [0, 0, parent, position, len(below), *tag], f"row {i}")
        args = self.text.array.get(("args", i), []) if below else []
        need(len(args) == len(below) and r[13] == (f"args_{i}" if below else "NULL"), f"children of row {i}")
        need((r[18], r[19]) == (f"arms_{i}" if arms else "NULL", f"heads_{i}" if heads else "NULL"), f"arms or heads of row {i}")
        if callee is None:
            need(r[14] == "NULL", "formals")
        else:
            m = re.fullmatch(r"formals_(\d+)", r[14])
            need(m and [string(x) for x in self.text.array.get(("formals", int(m[1])), [])] == [f"{callee}.{p}".encode() for p in self.definitions[callee]["parameters"]], "formals")
        self.site[i] = name, occ, op
        self.children[i] = [number(x) for x in args]
        need(all(0 < c < i for c in self.children[i]), "a child after its parent")
        need(not self.children[i] or self.children[i][-1] == i-1, "last child is not the preceding row")
        self.copies.setdefault((name, occ), []).append(i)
        self.steps += 1
        need(self.steps < LIMIT, "too large for this check")
        return zip(self.children[i], below)

    def cell(self, i, column):
        return number(self.nodes[i][column])

    def visit(self, name, occ, i, parent, position, scope):
        item = self.definitions[name]["sites"][occ]
        op = {"prim": item[1], "case_of": "analysis"}.get(item[0], item[0])
        below, extra = children(item), {}
        need(op in PRIMITIVES or item[0] != "prim", "primitive")
        if op == "literal":
            extra = dict(literal=item[1])
        elif op == "call":
            need(len(below) == len(self.definitions[item[1]]["parameters"]) > 0, "arity")
            extra = dict(callee=item[1])
        elif op == "case":
            need(0 <= item[2] < self.counts[item[1]], "alternative")
            extra = dict(tag=(self.numbers[item[1]], item[2]))
        elif op == "analysis":
            need(self.profile == "a3b-pair", "analysis in this profile")
            listed = [j for j, _ in item[3]]
            need(len(set(listed)) == len(listed) and all(0 <= j < self.counts[item[2]] for j in listed) and (item[4] is not None or len(listed) == self.counts[item[2]]), "arms with a ground")
            extra = dict(tag=(self.numbers[item[2]], len(listed)), arms=bool(listed))
        pairs = list(self.row(i, name, occ, op, parent, position, below, **extra))
        binder = [None] * len(pairs)
        if op == "let":
            binder[1] = f"{name}.{occ}", ("var", i, 0, 0)
            self.variable["var", i, 0, 0] = self.cell(i, 11)
        elif op == "analysis":
            arms = self.text.array[("arms", i)] if listed else []
            need(len(arms) == len(listed), "arms")
            for k, (j, (n, c, word)) in enumerate(zip(listed, arms)):
                need(number(n) == j and string(word) == f"{name}.{occ}.b{k}".encode(), "arm")
                binder[k + 1] = f"{name}.{occ}.b{k}", ("var", i, k, 0)
                need(number(c) != 0 or name.encode() not in self.reserved_first, "analysis cell zero reserved")
                self.variable["var", i, k, 0] = number(c)
        elif op == "local":
            found = scope.get(item[1], [])
            need(len(found) == 1, "name of no one binder")
            where = found[0]
            need(self.cell(i, 11) == (where[1] if where[0] == "param" else self.variable[where]) and self.cell(i, 15) == (0 if where[0] == "param" else where[1]), f"binder of row {i}")
            self.variable["read", i] = where
        need(op in ("let", "local") or self.cell(i, 11) == 0, "binding")
        need(op == "local" or self.cell(i, 15) == 0, "binder site")
        for position, ((child, site), bound) in enumerate(zip(pairs, binder), 1):
            inner = scope if bound is None else {**scope, bound[0]: scope.get(bound[0], []) + [bound[1]]}
            self.visit(name, site, child, i, position, inner)

    def rules(self, name, d, i):
        rules, n = d["rules"], len(d["parameters"])
        pairs = list(self.row(i, name, "rules.", "rules", 0, 0, [r["body"] for r in rules], tag=(n, len(rules)), heads=True))
        need(self.cell(i, 11) == self.cell(i, 15) == 0 and rules, "rules")
        places, tags, used = self.text.array[("heads", i)], [(number(a), number(b)) for a, b in self.text.array[("tags", i)]], 0
        need(len(places) == n * len(rules) + 1, "heads")
        always = False
        for k, (rule, (child, site)) in enumerate(zip(rules, pairs)):
            need(len(rule["patterns"]) == n, "arity of a head")
            scope = {}
            free, unrestricted = n, True
            for j, pattern in enumerate(rule["patterns"]):
                (asked, variable), (where, depth, c, word) = line_of(pattern), places[k * n + j]
                need(where == f"tags_{i}+{used}" and number(depth) == len(asked) and all(0 <= a < self.counts[choice] for choice, a in asked)
                     and tags[used:used + len(asked)] == [(self.numbers[choice], a) for choice, a in asked], "tags of a head")
                used += len(asked)
                full = f"{name}.r{k}.{variable}"
                need(string(word) == (None if variable is None else full.encode()) and full not in scope and (variable is not None or c == "0"), "variable of a head")
                unrestricted &= not asked
                if variable is not None:
                    need(number(c) >= free, "rule variable cells not increasing from arity")
                    free = number(c) + 1
                    scope[full] = [("var", i, k, j)]
                    self.variable["var", i, k, j] = number(c)
                else:
                    need(len(asked)>0 and number(c)==0, "unnamed pattern has no tag or nonzero cell")
            always |= unrestricted
            self.visit(name, site, child, i, k + 1, scope)
        need(always, "no unrestricted rule head")
        need(used == len(tags) - 1 and tags[-1] == (0, 0) and places[-1] == [f"tags_{i}+{used}", "0", "0", "NULL"], "end of the heads")
        self.ruled.append(i)

    def check_image(self, start, profile, pairs, table):
        text, count, entry = self.text, len(self.nodes), self.nodes[0]
        need([string(x) for x in (entry[0], entry[1], entry[2], entry[8], entry[9])] == [b"entry", f"{self.entry}.entry".encode(), None, self.entry.encode(), None]
             and entry[3] == "ENTRY" and entry[13:15] == ["NULL"] * 2 and entry[18:] == ["NULL"] * 2 and {*entry[4:8], *entry[10:13], *entry[15:18]} == {"0"}, "entry row")
        wanted = [self.copies[name, occ][0] for name, d in self.definitions.items() for occ, item in d["sites"].items() if item[0] == "literal"]
        first = [0] * count
        for same in self.copies.values():
            for i in same:
                first[i] = min(same)
        wanted = [first[i] for i in wanted]
        shared = any(i != k for i, k in enumerate(first))
        need(text.array.get("written") == [*map(str, wanted), "0"], "written literals")
        need((text.array.get("first") == [*map(str, first)]) if shared or "first" in text.array else True, "first copies")
        self.ruled.sort()
        need(text.array.get("ruled", []) == [*map(str, self.ruled)], "ruled")
        size, screened = text.size.get, self.screened()
        need(size("loom_a1_visits") == count and size("loom_a1_tickets"), "sizes")
        have = lambda table: (table, str(size(table))) if size(table) else ("NULL", "0")
        (sets, n), (positions, m), (subjects, q) = map(have, ("loom_a1_sets", "loom_a1_positions", "loom_a1_subjects"))
        parameter = self.definitions[self.entry]["parameters"]
        need(len(parameter) == 1 and len(text.image) == 31, "image columns")
        need([string(x) for x in text.image[1:4]] == [profile.encode(), self.entry.encode(), f"{self.entry}.{parameter[0]}".encode()]
             and text.image[4:29] == ["nodes", str(count), str(size("loom_a1_tickets")), "loom_a1_tickets", "loom_a1_visits", "&loom_a1_projection", sets, positions, n, m,
                                      "written", str(len(wanted)), "0", "3", "declared", str(len(pairs)), "choices", str(len(table)), "spoiled", "0", "NULL",
                                      "first" if "first" in text.array else "NULL", subjects, q, text.image[28]]
             and text.image[29:] == ["ruled" if self.ruled else "NULL", str(len(self.ruled))], "image row")
        need((string(text.image[28]) is not None) == screened, "analysis as an operand")

    def screened(self):
        """Is there an analysis as an operand of a primitive where calls could reach it? The edition runs no such program."""
        seen, waiting = set(), [self.root[self.entry]]
        while waiting:
            i = waiting.pop()
            if i in seen:
                continue
            seen.add(i)
            name, _, op = self.site[i]
            if op == "call":
                waiting.append(self.root[string(self.nodes[i][9]).decode()])
            if op in PRIMITIVES | {"get", "length"}:
                for k in self.children[i]:
                    while self.site[k][2] == "let":
                        k = self.children[k][1]
                    if self.site[k][2] == "analysis":
                        return True
            below = self.children[i]
            if op == "rules":  # nothing after the first head of variables only can run
                always = [all(line_of(p)[0] == [] and line_of(p)[1] is not None for p in rule["patterns"]) for rule in self.definitions[name]["rules"]]
                below = below[:always.index(True) + 1] if True in always else below
            waiting.extend(below)
        return False


# 3. The bodies against the program. A state is what each full cell holds; the walk goes through the tree and takes the steps from the text.

class Body:
    def __init__(self, tree, name, frame, steps, top):
        self.tree, self.name, self.frame, self.top = tree, name, frame, top
        self.cells, self.sets, self.subjects, self.peaks, self.calls = {}, [], 0, [(0, 0, 0, 0)], []
        root, n = tree.root[name], len(tree.definitions[name]["parameters"])
        self.formals = {j: ("param", j) for j in range(n)}
        steps = [s for s in steps if s[0] not in ("nothing","declare_b","void_pass")]
        if top:
            self.take(steps, "step", 0)
            self.put(0, ("param", 0))
        else:
            for j in range(n):
                self.take(steps, "receive", j)
                self.put(j, ("param", j))
            self.take(steps, "close")
        self.jumped = False
        self.loops = steps[:1] == [("body",)]
        if self.loops:
            steps.pop(0)
        if self.value(steps, root, True):
            self.take(steps, "move" if top else "return", self.dest(root))
            self.remove(self.dest(root), ("node", root))
            while steps and steps[0][0] == "release":
                self.release(steps.pop(0)[1])
            self.take(steps, "done")
            need(not self.cells, "values left at the end")
        need(not steps, "steps after the end")
        need(not self.loops or self.jumped, "unused body label")

    def dest(self, i):
        return self.tree.cell(i, 12)

    def take(self, steps, *wanted):
        """The next step must be this one. The releases before it are free, if nothing needs the value later."""
        while steps and steps[0][0] == "release" and wanted[0] != "release":
            self.release(steps.pop(0)[1])
        need(steps and steps[0][:len(wanted)] == wanted, f"{self.name}: {steps[0][:2] if steps else 'end'} in place of {wanted}")
        return steps.pop(0)

    def release(self, cell):
        need(cell in self.cells, f"{self.name}: release of the empty cell {cell}")
        del self.cells[cell]

    def put(self, cell, value, more=0):
        need(cell < self.frame and cell not in self.cells, f"{self.name}: cell {cell} is full or outside the frame")
        self.cells[cell] = value
        self.note(more)

    def note(self, more=0):
        self.peaks.append((len(self.cells) + more, len(self.sets), sum(n for _, n in self.sets), self.subjects))

    def remove(self, cell, value):
        need(self.cells.get(cell) == value, f"{self.name}: {value} is not in cell {cell}")
        del self.cells[cell]

    def holds(self, cell, value):
        need(self.cells.get(cell) == value, f"{self.name}: {value} is not in cell {cell}")

    def value(self, steps, i, last):
        """Take the steps of site i. After them its value is in its cell. False: this path jumped. `last`: is it in tail position?"""
        tree, (_, _, op), to = self.tree, self.tree.site[i], self.dest(i)
        below = tree.children[i]
        if op == "let":
            need(self.value(steps, below[0], False), "jump")
            self.take(steps, "bind", i)
            need(tree.variable["var", i, 0, 0] not in self.cells, "a let into a full cell")  # tested before the value leaves its own cell
            self.remove(self.dest(below[0]), ("node", below[0]))
            self.put(tree.variable["var", i, 0, 0], ("var", i, 0, 0))
            return self.hand_on(steps, i, below[1], last)
        if op == "analysis":
            self.take(steps, "enter", i)
            self.subjects += 1
            self.note()
            need(self.value(steps, below[0], False), "jump")
            paths = self.take(steps, "select", i)[2]
            self.holds(self.dest(below[0]), ("node", below[0]))
            self.subjects -= 1
            need(len(paths) == len(below) - 1, "paths")
            before = dict(self.cells)
            self.put(to, ("node", i))  # the path that is not written: the runtime puts none there, and then releases the subject
            self.remove(self.dest(below[0]), ("node", below[0]))
            joined, self.cells = self.cells, before
            arms = tree.nodes[i][17]
            for k, path in enumerate(paths):
                self.cells = dict(before)
                if k < int(arms):
                    self.put(tree.variable["var", i, k, 0], ("var", i, k, 0))
                self.remove(self.dest(below[0]), ("node", below[0]))
                self.path(path, i, below[k + 1], last, joined)
            self.cells = joined
            return True
        if op == "rules":
            paths = self.take(steps, "match", i)[2]
            need(self.cells == self.formals and len(paths) == len(below), "search of the rules")
            joined, some = {**self.formals, to: ("node", i)}, False
            for k, path in enumerate(paths):
                self.cells = dict(self.formals)
                for where, cell in tree.variable.items():
                    if where[:3] == ("var", i, k):
                        self.put(cell, where)
                some |= self.path(path, i, below[k], last, joined)
            self.cells = joined
            return some
        if op == "call":
            again = last and string(tree.nodes[i][9]) == self.name.encode()
            self.take(steps, "open", i)
            self.sets.append((i, len(below)))
            self.note()
        for a in below:
            need(self.value(steps, a, False), "jump")
        while steps and steps[0][0] == "release":  # a release may come before the site's own step, if the step does not need the value
            self.release(steps.pop(0)[1])
        for a in below:
            self.holds(self.dest(a), ("node", a))
        if op == "local":
            where = tree.variable["read", i]
            self.holds(tree.cell(i, 11), where)
            if where[0] == "var" and tree.site[where[1]][2] == "rules":  # the runtime reads the argument again for the record
                self.holds(where[3], ("param", where[3]))
        if op != "call":
            self.take(steps, "step", i)
            self.put(to, ("node", i))
            return self.drop(steps, below)
        if again:
            self.take(steps, "tail", i)
            while steps and steps[0][0] == "release":
                self.release(steps.pop(0)[1])
            self.take(steps, "jump", i)
            self.jumped = True
            need(self.loops and not steps and self.cells == {self.dest(a): ("node", a) for a in below} and [s for s, _ in self.sets] == [i] and not self.subjects, "jump")
            # Runtime copies argument to formal j then clears the source.
            # Old formal cells must be empty, including all argument sources.
            need(not set(self.cells) & set(self.formals), "jump destination is held")
            self.sets.pop()
            return False
        self.take(steps, "step", i)
        _, f, site, cells = self.take(steps, "call")
        need(site == i and cells == [self.dest(a) for a in below], "arguments of a call")
        for a in below:
            self.remove(self.dest(a), ("node", a))
        self.calls.append((f, string(tree.nodes[i][9]).decode(), (len(self.cells), len(self.sets), sum(n for _, n in self.sets), self.subjects), len(below)))
        self.sets.pop()
        self.put(to, ("node", i))
        return True

    def drop(self, steps, below):
        """The operands of a paid step go at once here or later. Later is found at the next need of their cells."""
        while steps and steps[0][0] == "release":
            self.release(steps.pop(0)[1])
        return True

    def hand_on(self, steps, i, child, last):
        """The value of `child` is the value of i, and stands in the same cell."""
        if not self.value(steps, child, last):
            return False
        need(self.dest(child) == self.dest(i), f"cell of site {i}")
        self.remove(self.dest(i), ("node", child))
        self.cells[self.dest(i)] = ("node", i)
        return True

    def path(self, steps, i, child, last, joined):
        steps = list(steps)
        if not self.hand_on(steps, i, child, last):
            return False
        while steps and steps[0][0] == "release":
            self.release(steps.pop(0)[1])
        need(not steps and self.cells == joined, f"{self.name}: the paths at {i} meet in different states")
        return True


def certify(start, raw, subject=None):
    """Refused, or the least sizes of the four tables."""
    text = Text(raw)
    digest = string(text.image[0]) or b""
    need(isinstance(subject,str) and re.fullmatch(rb"[0-9a-f]{64}", digest) and subject == digest.decode(), "subject")
    tree = Tree(start, text)
    body, waiting = {}, [("root", tree.entry)]
    while waiting:
        f, name = waiting.pop()
        if f in body:
            need(body[f].name == name, "a function for two definitions")
        else:
            need(f in text.bodies and name is not None, "no function for a call, or one of no definition")
            body[f] = Body(tree, name, *text.bodies[f], f == "root")
            waiting.extend((g, callee) for g, callee, _, _ in body[f].calls)
        if not waiting:  # a function that nothing calls must be right too. Its first step at a site tells whose it is
            waiting = [(g, tree.site.get(next((s[1] for s in steps if s[0] in SITED), 0), (None,))[0]) for g, (_, steps) in text.bodies.items() if g not in body][:1]
    need(body.keys() == text.bodies.keys(), "a function was not read")
    # Entry commit gives root level 1; maximum 64 frames, 63 entered calls.
    # Runtime checks before each push/acquisition, so count the post-insertion
    # simultaneous occupancy (not occupancy plus an additional spare).
    # While a callee receives arguments the caller set is open and argument
    # cells empty. The blocked depth-64 call can still open and stage arguments.
    own = {f: [max(p[k] for p in b.peaks) for k in range(4)] for f, b in body.items()}
    most = {f: list(v) for f, v in own.items()}
    for _ in range(DEPTH - 1):
        longer = {f: [max([own[f][k], *(held[k] + (n if k == 0 else 0) for _, _, held, n in b.calls),
                           *(held[k] - (k == 1) - (n if k == 2 else 0) + most[g][k] for g, _, held, n in b.calls)]) for k in range(4)] for f, b in body.items()}
        if longer == most:
            break
        most = longer
    least = most["root"]
    for name, n in zip(("tickets", "sets", "positions", "subjects"), least):
        need(text.size.get("loom_a1_" + name, 0) >= n, f"{name}: {n} needed")
    return dict(zip(("tickets", "sets", "positions", "subjects"), least))


def check(start, raw, subject=None):
    """(accepted, why)"""
    if subject is None:
        return False, "UNBOUND: no independently supplied subject digest"
    sys.setrecursionlimit(20000)
    try:
        return True, certify(start, raw, subject)
    except Refused as why:
        return False, str(why)
    except Exception as fault:  # whatever goes wrong here is a refusal
        return False, f"not read: {type(fault).__name__} {fault}"


def once(pairs):
    need(len(dict(pairs)) == len(pairs), "a member twice")
    return dict(pairs)


if __name__ == "__main__":
    try:
        need(len(sys.argv) in (3,4), "usage: certify.py START C [SUBJECT]")
        with open(sys.argv[1], "rb") as a, open(sys.argv[2], "rb") as b:
            document = json.loads(a.read(), object_pairs_hook=once)
            source = b.read()
    except (Refused, ValueError, OSError) as fault:
        print("REFUSED, input:", fault)
        sys.exit(1)
    subject = sys.argv[3] if len(sys.argv) == 4 else None
    accepted, why = check(document, source, subject)
    print("CERTIFIED, capacity bound" if accepted else "UNBOUND" if subject is None else "REFUSED", why)
    sys.exit(0 if accepted else 2 if subject is None else 1)
