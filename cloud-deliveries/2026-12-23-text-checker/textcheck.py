"""python3 textcheck.py START.json PROGRAM.C : does every run of this C text write the evaluator's record?

ACCEPT (exit 0): yes, given what RUNTIME.md says of the runtime and LIMITS.md of the rest; the proof is in THEOREM.md.
REFUSE (exit 1): the text is not shown to be right, and the first line that isn't what the program needs is named.
OUTSIDE (exit 2): the program has a form that this checker doesn't handle; the form is named.

It reads the program and the text. It imports nothing of the emitter and believes no note of it. It walks the program's tree, and at each point asks
the text for the one line that the program needs next. Free in the text are: the cells, the order of the definitions and of their rows, the numbers of the
functions, the order of the tables, how much larger than needed a table is, the number of `formals` tables, and the words of diagnostics. `self.full` is the relation's part H (RELATION.md): the cells that hold a value.
PROGRAM.C is the text of calls.py without the prefix of #defines. The start is one that the evaluator's reader accepts."""
import hashlib, json, re, sys

DEPTH = 64          # A1_DEPTH: the runtime stops before one more waiting frame
NUM = "(0|[1-9][0-9]*)"
BUILT_IN = [("option", 2), ("order", 3), ("truth", 2)]
PRIMITIVES = {"add", "sub", "compare", "get", "length"}


class Refuse(Exception): pass
class Outside(Exception): pass


def need(ok, why):
    if not ok: raise Refuse(why)


def inside(ok, form):
    if not ok: raise Outside(form)


def c(name):
    """A name as a C string: what could end the string, the row or the array, and `?`, is written in octal."""
    return "NULL" if name is None else '"' + re.sub(r"[^A-Za-z0-9_. -]", lambda x: "".join("\\%03o" % b for b in x[0].encode()), name) + '"'


def u(n):
    inside(n < 1 << 64, "a case number beyond a machine word")
    return str(n) + "u" * (n >= 1 << 63)


# 1. The program: one node for each place of the tree, in the order in which values come to be (children first). A shared operand stands twice.

class Node:
    up = pos = 0; literal = callee = binder = None; tag = (0, 0); cell = 0; numbers = (); cells = ()


def below(s):
    if s[0] == "case_of": return [s[1], *(b for _, b in s[3]), *([] if s[4] is None else [s[4]])]
    return {"local": [], "literal": [], "tuple": s[1], "call": s[-1], "prim": s[-1], "case": s[3:]}.get(s[0], s[1:])


class Program:
    def __init__(self, start):
        p, x = start["program"], start["context"]
        self.start, self.entry, self.definitions = start, p["entry"], p["definitions"]
        self.profile = x["descriptors"]["profile"]
        inside(self.profile in ("a3a-pair", "a3b-pair"), "a profile of another edition: " + self.profile)
        for name, d in self.definitions.items(): inside("rules" not in d, "a definition by rules: " + name)
        pairs = start["declarations"]
        self.pairs = [tuple(q) for q in (pairs.items() if isinstance(pairs, dict) else pairs)]
        names = [n for n, _ in self.pairs]
        inside(len({*names, *dict(BUILT_IN)}) == len(names) + 3, "a program with a ground: declarations")
        self.table = BUILT_IN + sorted(self.pairs, key=lambda q: q[0].encode())
        self.count, self.number = dict(self.table), {n: i for i, (n, _) in enumerate(self.table)}
        self.bound = {}                                                 # for the subject: what each local reads
        self.trees = {name: self.tree(name, d) for name, d in self.definitions.items()}

    def tree(self, name, d):
        nodes, sites = [], d["sites"]
        at = self.at = {s: i for i, s in enumerate(sites)}

        def visit(occ, scope):
            s, n = sites[occ], Node()
            n.occ, n.op = occ, {"prim": s[1], "case_of": "analysis"}.get(s[0], s[0])
            need(n.op in PRIMITIVES | {"local", "literal", "let", "call", "tuple", "case", "analysis"}, "form of site " + occ)
            bind = [None] * len(below(s))
            if n.op == "local":
                need(s[1] in scope, "a local without a binder")
                n.binder, self.bound[name, occ] = scope[s[1]]
            elif n.op == "literal": n.literal = s[1]
            elif n.op == "let": bind[1] = f"{name}.{occ}", ((n, 0), ["let", at[occ]])
            elif n.op == "call":
                n.callee = s[1]
                need(len(s[2]) == len(self.definitions[s[1]]["parameters"]) > 0, "arity")
            elif n.op in ("case", "analysis"):
                choice = s[1] if n.op == "case" else s[2]
                inside(choice in self.count and (n.op == "case" or self.profile == "a3b-pair"), "a program with a ground at " + occ)
                if n.op == "case": n.tag = self.number[choice], s[2]
                else:
                    n.numbers = [j for j, _ in s[3]]
                    n.tag = self.number[choice], len(n.numbers)
                    inside(len(set(n.numbers)) == len(n.numbers) and (s[4] is not None or len(n.numbers) == self.count[choice]), "a program with a ground at " + occ)
                    for k in range(len(n.numbers)): bind[k + 1] = f"{name}.{occ}.b{k}", ((n, k), ["arm", at[occ], k])
                inside(all(j < self.count[choice] for j in n.numbers or [s[2]] * (n.op == "case")), "a program with a ground at " + occ)
            need(not any(b and b[0] in scope for b in bind), "a name bound twice")
            n.kids = [visit(k, scope if b is None else {**scope, b[0]: b[1]}) for k, b in zip(below(s), bind)]
            for j, k in enumerate(n.kids, 1): k.up, k.pos = n, j
            if n.op in PRIMITIVES:
                for k in n.kids:
                    while k.op == "let": k = k.kids[1]
                    inside(k.op != "analysis", "an analysis as an operand of a primitive at " + occ)
            nodes.append(n)
            return n
        visit(d["root"], {f"{name}.{q}": (("parameter", j), ["param", j]) for j, q in enumerate(d["parameters"])})
        need({n.occ for n in nodes} == set(sites), "a site that is not in the tree")
        return nodes

    def subject(self):
        """The digest that names the program in an offer: P2-2, written after the page of the record that a2_subject.py cites."""
        def say(x):
            if isinstance(x, (list, tuple)): return b"L%d:" % len(x) + b"".join(map(say, x))
            x = x if isinstance(x, bytes) else str(x).encode()
            return b"A%d:" % len(x) + x
        def form(name, occ, s, at):
            kids = [at[k] for k in below(s)]
            if s[0] == "local": return ["local", *self.bound[name, occ]]
            if s[0] == "call": return ["call", order[s[1]], kids]
            if s[0] == "case_of": return ["case_of", kids[0], s[2], [[j, at[b]] for j, b in s[3]], kids[1 + len(s[3]):]]
            return {"literal": s, "case": [*s[:3], *kids], "prim": [s[1], *kids], "tuple": ["tuple", kids]}.get(s[0], [s[0], *kids])
        start, x, order = self.start, self.start["context"], {n: i for i, n in enumerate(self.definitions)}
        tree, literals = [], []
        for f, (name, d) in enumerate(self.definitions.items()):
            at = {s: i for i, s in enumerate(d["sites"])}
            tree.append([name, d["parameters"], ["root", at[d["root"]]], [[o, form(name, o, s, at)] for o, s in d["sites"].items()]])
            literals += [[f, i, s[1]] for i, s in enumerate(d["sites"].values()) if s[0] == "literal"]
        value = lambda v: ["natural", v] if type(v) is int else ["binary", v[2]] if v[0] == "natural" else v
        found, more = set(), {q for _, _, q in literals}
        while more:
            found |= more
            more = {q for v in map(start["pool"].get, more) if type(v) is list for q in (v[1] if v[0] == "tuple" else v[4:])} - found
        pool = [[q, value(v)] for q, v in start["pool"].items() if q in found]
        return hashlib.sha256(say(["P2-2", say([x["program"], order[self.entry], tree]), self.pairs, literals, pool, self.profile, x["build"],
                                   list(x["descriptors"].items()), [x["admission"], x["admission_map"]], list(start["admissions"].items())])).hexdigest()


# 2. The text. Every line is asked for by what the program needs, or is one of a few forms that do nothing.

TYPES = {"tickets": "ticket", "visits": "uint64_t", "sets": "argument_set", "positions": "producer", "subjects": "open_subject"}
WORDS = r"(?:[A-Za-z0-9_. -]|\\[0-3][0-7][0-7])"
EMPTY, FULL = rf'(if\(i=={NUM}\) return read\?"empty read source {WORDS}*":"empty {WORDS}*";\n)*', rf'(if\(i=={NUM}\) return "full destination {WORDS}*";\n)*'
SAID = "".join((r"const char \*a1_empty\(size_t i,bool read\) \{\n", EMPTY, r'return read\?"empty read source projection":"empty projection"; \}\n',
                r"const char \*a1_full\(size_t i\) \{\n", FULL, r'return "full destination projection"; \}\n',
                r"const char \*a1_cell_name\(size_t call,size_t i,bool read\) \{\nif\(i==SIZE_MAX\) return a1_empty\(i,read\);\nswitch\(call\) \{\n",
                rf"((case {NUM}:\n)+{EMPTY}break;\n)*", r"\} return a1_empty\(i,read\); \}\n",
                r"const char \*a1_cell_full\(size_t call,size_t i\) \{\nif\(i==SIZE_MAX\) return a1_full\(i\);\nswitch\(call\) \{\n",
                rf"((case {NUM}:\n)+{FULL}break;\n)*", r"\} return a1_full\(i\); \}\n"))


class Text:
    def __init__(self, program, raw):
        need(raw.isascii() and raw.endswith(b"\n"), "text not plain")
        self.p, self.lines, self.at = program, raw.decode().split("\n")[:-1], 0
        self.line('#include "a1.h"')
        size, arrays, projection = {}, {}, 0
        while (line := self.next()) != "static const node nodes[]={":
            if m := re.fullmatch(rf"(\w+) loom_a1_(\w+)\[{NUM}\]=\{{0\}};", line):
                need(TYPES.get(m[2]) == m[1] and m[2] not in size and m[3] != "0", line); size[m[2]] = int(m[3])
            elif m := re.fullmatch(r"static const (size_t |m1_choice |arm |char \*const )(\w+)\[\]=\{(.+)\};", line):
                need(m[2] not in arrays, line); arrays[m[2]] = m[1] + m[3]
            else: need(line == "cell loom_a1_projection={0};" and not projection, "declaration " + line[:80]); projection = 1
        need(projection, "no cell for the projection")
        self.rows(arrays)
        self.image(arrays, size)
        need(not arrays, "a table that nothing names: " + " ".join(arrays))
        self.line("const image *a1_image(void) { return &program; }")
        self.line("A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {")
        self.line("volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })")
        declared = []
        while m := re.fullmatch(rf"static bool definition_{NUM}\(run \*,activation \*,size_t,cell \*\);", self.lines[self.at]): declared.append(int(m[1])); self.at += 1
        self.owner, self.own, self.calls = {}, {}, []
        while (line := self.next()) != "m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }": self.body(line)
        said = "\n".join(self.lines[self.at:]) + "\n"
        need(re.fullmatch(SAID, said), "the texts of diagnostics")
        for half in said.split("const char *a1_cell_full("): need(len(set(k := re.findall(r"\ncase (\d+):", half))) == len(k), "a case twice in the diagnostics")
        need(self.owner.pop("root", None) == program.entry, "no root")
        need(sorted(declared) == sorted(self.owner), "declared functions that aren't those with a body")
        need({program.entry, *self.owner.values()} == set(program.trees) and len(set(self.owner.values())) == len(self.owner), "a definition without a body, or with two")
        for f, g, callee, _ in self.calls: need(self.owner.get(g) == callee, f"{f} calls definition_{g}, which is not {callee}")
        self.tables(size)

    def next(self):
        need(self.at < len(self.lines), "end of the text")
        self.at += 1
        return self.lines[self.at - 1]

    def line(self, want):
        got = self.next()
        need(got == want, f"line {self.at}: {got[:100]!r} in place of {want[:100]!r}")

    def rows(self, arrays):
        """Row i of the image says what node i says. The cells are the text's choice; `body` checks them."""
        name, self.nodes = None, [None]
        def table(kind, name, want): need(arrays.pop(name, "") == kind + want, f"table {name}, needed {want[:80]}")
        self.line("{%s,%s,NULL,ENTRY,0,0,0,0,%s,NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL}," % (c("entry"), c(self.p.entry + ".entry"), c(self.p.entry)))
        left, formals = {c(n): n for n in self.p.trees}, {}
        while (line := self.next()) != "};":
            name = left.pop((line.split(",") + [""] * 9)[8], None)
            need(name is not None, "row of no definition, or a second one: " + line[:80])
            self.at -= 1
            for n in self.p.trees[name]:
                n.i, n.name = len(self.nodes), name
                self.nodes.append(n)
            for n in self.p.trees[name]:
                part = (self.next().split(",") + ["", "", "", ""] * 5)[:20]
                need(all(re.fullmatch(NUM, x) for x in part[11:13]), f"cells of row {n.i}")
                n.cell, n.dest, kids = int(part[11]), int(part[12]), len(n.kids)
                need(n.op in ("let", "local") or not n.cell, f"binding of row {n.i}")
                if kids: table("size_t ", f"args_{n.i}", ",".join(str(k.i) for k in n.kids))
                if n.numbers:
                    m = re.fullmatch(r"arm " + ",".join([r"\{\d+u?,%s,[^{},]*\}" % NUM] * len(n.numbers)), arrays.get(f"arms_{n.i}", ""))
                    need(m, f"arms of row {n.i}")
                    n.cells = [int(x) for x in m.groups()]
                    table("arm ", f"arms_{n.i}", ",".join("{%s,%d,%s}" % (u(j), x, c(f"{name}.{n.occ}.b{k}")) for k, (j, x) in enumerate(zip(n.numbers, n.cells))))
                if n.callee is not None:
                    need(re.fullmatch("formals_" + NUM, part[14]) and formals.setdefault(part[14], n.callee) == n.callee, f"formals of row {n.i}")
                self.at -= 1
                self.line("{" + ",".join(map(str, (c(n.occ), c(f"{name}.{n.occ}"), c(n.literal), n.op.upper(), 0, 0, n.up.i if n.up else 0, n.pos, c(name), c(n.callee),
                    kids, n.cell, n.dest, f"args_{n.i}" if kids else "NULL", part[14] if n.callee is not None else "NULL",
                    n.binder[0].i if n.binder and n.binder[0] != "parameter" else 0, n.tag[0], u(n.tag[1]), f"arms_{n.i}" if n.numbers else "NULL", "NULL"))) + "},")
        need(not left, "a definition without rows")
        for a, callee in formals.items(): table("char *const ", a, ",".join(c(f"{callee}.{q}") for q in self.p.definitions[callee]["parameters"]))

    def image(self, arrays, size):
        def table(kind, name, want): need(arrays.pop(name, "") == kind + want, f"table {name}, needed {want[:80]}")
        p, least, nodes = self.p, {}, self.nodes
        first = [0] + [least.setdefault((n.name, n.occ), n.i) for n in nodes[1:]]   # the copies of a shared operand count their visits together
        written = [least[name, o] for name, d in p.definitions.items() for o, s in d["sites"].items() if s[0] == "literal"]
        pairs = lambda q: "".join('{%s,"%d"},' % (c(n), k) for n, k in q) + "{NULL,NULL}"
        table("size_t ", "written", ",".join(map(str, [*written, 0])))
        table("m1_choice ", "declared", pairs(p.pairs)); table("m1_choice ", "choices", pairs(p.table)); table("char *const ", "spoiled", "NULL")
        shared = first != [*range(len(nodes))]
        if shared: table("size_t ", "first", ",".join(map(str, first)))
        need(size.get("visits") == len(nodes) and size.get("tickets"), "sizes of tables")
        part = lambda t: (f"loom_a1_{t}", str(size[t])) if t in size else ("NULL", "0")
        (sets, a), (positions, b), (subjects, s) = map(part, ("sets", "positions", "subjects"))
        entry = f"{p.entry}.{p.definitions[p.entry]['parameters'][0]}"
        self.line("static const image program={" + ",".join((c(p.subject()), '"' + "".join("\\%03o" % x for x in p.profile.encode()) + '"', c(p.entry), c(entry), "nodes", str(len(nodes)),
            str(size["tickets"]), "loom_a1_tickets,loom_a1_visits,&loom_a1_projection", sets, positions, a, b, "written", str(len(written)), "0,3,declared", str(len(p.pairs)),
            "choices", str(len(p.table)), "spoiled,0,{NULL,NULL}", "first" if shared else "NULL", subjects, s, "NULL,NULL,0")) + "};")

    # 3. A body. `full`: the cells that hold a value now. A step may only write an empty cell, so a value stays where it is until its release.

    def body(self, head):
        top = head == "static __attribute__((noinline)) m1_status root(run *r) {"
        m = re.fullmatch(rf"static __attribute__\(\(noinline,unused\)\) bool definition_{NUM}\(run \*r,activation \*caller,size_t call,cell \*pass\) \{{", head)
        need(top or m, "line " + head[:80])
        f = "root" if top else int(m[1])
        need(f not in self.owner, "a second " + head[:80])
        i = next((int(m[1]) for x in self.lines[self.at:] if (m := re.fullmatch(rf"if\(!a1_(?:step|open|enter)\(r,&f,{NUM}\)\) goto stop;", x)) and m[1] != "0"), 0)
        need(0 < i < len(self.nodes), "a body without a step")
        self.f, self.name = f, self.nodes[i].name                                   # whose body is it? Its first step says so, and all others must agree
        self.owner[f], d, nodes = self.name, self.p.definitions[self.name], self.p.trees[self.name]
        n, root, bad, loops = len(d["parameters"]), nodes[-1], "M1_INVALID" if top else "false", self.tails(nodes[-1])
        self.bad, self.full, self.sets, self.subjects, self.used, self.peak = bad, set(), [], 0, set(), [0] * 4
        m = re.fullmatch(rf"cell frame\[{NUM}\]=\{{0\}};" + r" activation f=\{\.cells=frame\};" * top, self.next())
        need(m, "frame of " + head[:80])
        if not top:
            self.line("activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};")
            if not n: self.line("(void)pass;")
        self.b = any(x.op == "analysis" for x in nodes)
        if self.b: self.line("int b;")
        if top: self.step("step", 0)
        for j in range(n):
            if not top: self.line(f"if(!a1_receive(r,&f,{j},pass+{j})) return false;")
            self.put(j)
        if not top: self.line("a1_close(r,&f);")
        if loops: self.line("body:")
        if self.value(root, [*range(n)], []):
            self.step("move" if top else "return", root.dest)
            self.full.remove(root.dest)
            for j in reversed(range(n)): self.release(j)
            for x in (["if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }", "if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;", "return M1_DONE;"]
                      if top else ["return true;"]): self.line(x)
        for x in ("stop:", f"if(r->fault) return {bad};", f"for(size_t i={m[1]};i-->0;) if(!a1_release(r,&f,i,true)) return {bad};", "a1_abandon(r,&f);",
                  *(("if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }",
                     "return a1_project(r)?M1_DONE:M1_INCOMPLETE;") if top else ("return false;",)), "}"): self.line(x)
        need(self.used == {*range(int(m[1]))}, "the frame has a cell of no value, or lacks one")
        self.own[f] = self.peak

    def tails(self, n):
        """Is there a call of itself in last place?"""
        if n.op == "let": return self.tails(n.kids[1])
        if n.op == "analysis": return any(map(self.tails, n.kids[1:]))
        return n.op == "call" and n.callee == n.name

    def step(self, helper, i): self.line(f"if(!a1_{helper}(r,&f,{i})) goto stop;")

    def note(self):
        now = len(self.full), len(self.sets), sum(self.sets), self.subjects
        self.peak = [*map(max, self.peak, now)]

    def put(self, cell):
        need(cell not in self.full, f"line {self.at}: cell {cell} of {self.name} still holds a value")
        self.full.add(cell); self.used.add(cell); self.note()

    def release(self, cell):
        self.line(f"if(!a1_release(r,&f,{cell},false)) return {self.bad};")
        self.full.remove(cell)

    def value(self, n, scope, last):
        """The lines of node n. Afterwards its value is in n.dest and nothing else has changed; or, False, this path went back to `body:`.
        `scope`: the parameters' cells. `last`: the cells of the variables around n, if n stands in last place, else None."""
        if n.op == "let":
            a, b = n.kids
            self.value(a, scope, None)
            self.step("bind", n.i)
            self.put(n.cell); self.full.remove(a.dest)
            return self.path(n, b, scope, last, [n.cell])
        if n.op == "analysis":
            self.step("enter", n.i)
            self.subjects += 1; self.note()
            s, *paths = n.kids
            self.value(s, scope, None)
            self.line(f"b=a1_select(r,&f,{n.i}); if(b<0) goto stop;")
            self.subjects -= 1
            before = set(self.full)
            for k, x in enumerate(paths):
                self.line("} else if(b==%d) {" % k if k else "if(b==0) {")
                self.full = set(before)
                if k < len(n.cells): self.put(n.cells[k])                            # the variable comes before the subject goes
                self.full.remove(s.dest)
                self.path(n, x, scope, last, [*n.cells[k:k + 1]])
            if paths: self.line("}")
            self.full = set(before)                                                   # and the way that is not written: no case of this choice
            self.put(n.dest); self.full.remove(s.dest)
            return True
        jump = n.op == "call" and last is not None and n.callee == n.name
        if n.op == "call":
            need(not jump or n.dest not in self.full, f"row {n.i} names a full cell")
            self.step("open", n.i)
            self.sets.append(len(n.kids)); self.note()
        for a in n.kids: self.value(a, scope, None)
        cells = [a.dest for a in n.kids]
        if n.op == "local":
            b, k = n.binder
            need(n.cell == (k if b == "parameter" else b.cells[k] if b.op == "analysis" else b.cell), f"row {n.i} reads another cell than its binder's")
        if jump:
            self.step("tail", n.i)
            for x in [*reversed(last), *reversed(scope)]: self.release(x)
            need(self.full == set(cells), "values left at a jump")
            self.step("jump", n.i); self.line("goto body;")
            self.sets.pop(); self.used.add(n.dest)                                    # the row names a cell for a value that never comes
            return False
        self.step("step", n.i)
        if n.op != "call":
            self.put(n.dest)
            for x in reversed(cells): self.release(x)
            return True
        spare = ",{NULL,0,0}" * self.b
        self.line("{ cell pass[%d]={%s%s};" % (len(cells) + self.b, ",".join(f"frame[{x}]" for x in cells), spare))
        for x in cells: self.line(f"frame[{x}]=" + (f"pass[{len(cells)}];" if self.b else "(cell){0};"))
        self.line("A1_GUARD(stack_call,fill();)")
        m = re.fullmatch(rf"if\(!definition_{NUM}\(r,&f,{n.i},pass\)\) goto stop; \}}", self.next())
        need(m, f"line {self.at}: the call of {n.callee}")
        self.full -= set(cells); self.sets.pop()
        self.calls.append((self.f, int(m[1]), n.callee, (len(self.full), len(self.sets), sum(self.sets), self.subjects)))
        self.put(n.dest)
        return True

    def path(self, n, child, scope, last, variable):
        """The value of `child` is that of n. Then the variable goes."""
        need(child.dest == n.dest, f"row {child.i} leaves the value of row {n.i} in another cell")
        if not self.value(child, scope, None if last is None else last + variable): return False
        for x in variable: self.release(x)
        return True

    def tables(self, size):
        """The most that one run can hold at once, over chains of at most DEPTH frames. The runtime takes a place before it gives one up."""
        most = self.own
        for _ in range(DEPTH - 1):
            longer = {f: list(v) for f, v in self.own.items()}
            for f, g, _, held in self.calls: longer[f] = [max(a, h + b) for a, h, b in zip(longer[f], held, most[g])]
            if longer == most: break
            most = longer
        for name, least in zip(("tickets", "sets", "positions", "subjects"), most["root"]):
            need(least <= size.get(name, 0) <= 200 * len(self.nodes), f"table {name}: {size.get(name, 0)} places, {least} needed")


def once(pairs):
    need(len(dict(pairs)) == len(pairs), "a member twice")
    return dict(pairs)


def check(start, raw):
    """(verdict, why) for the bytes of a start and of a text."""
    sys.setrecursionlimit(20000); sys.set_int_max_str_digits(0)
    try:
        Text(Program(json.loads(start.decode(), object_pairs_hook=once)), raw)
        return "ACCEPT", ""
    except Outside as why: return "OUTSIDE", str(why)
    except RecursionError: return "OUTSIDE", "a program or a value nested too deeply for this checker"
    except Refuse as why: return "REFUSE", str(why)
    except Exception as why: return "REFUSE", f"not read: {type(why).__name__} {why}"   # whatever goes wrong here says nothing for the text


if __name__ == "__main__":
    a, b = (open(x, "rb").read() for x in sys.argv[1:3])
    verdict, why = check(a, b)
    print(verdict, why)
    sys.exit(("ACCEPT", "REFUSE", "OUTSIDE").index(verdict))
