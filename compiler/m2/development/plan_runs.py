"""Does the printed plan do what the program says? No build, no image.
Run: python -B compiler/m2/development/plan_runs.py            all parts, about a minute
     python -B compiler/m2/development/plan_runs.py PART ...   some of frozen, examples, kept, random, random-e4, trees, texts

`Plan` runs the C text that the emitter prints, line by line, as a1_runtime.c does: a full cell is one holder of a value with the
payment that made it. `Meaning` runs the written program by the pages alone and has no cells. At every payment both must have
the same record, and the full cells of every frame must be the names in scope and the operands already obtained. A plan that keeps a
value too long can show only there. After a cut or the end nothing may be left. The lines of lets, analyses and searches, which have no
payment, are compared too: where they stand, what they bind or give, and after a cut the subjects that are still open.

From E3 on a prim can have one site at both positions. The program is read as it is written: that site runs twice. The plan has two
nodes for it, and takes the visit and the literal from the node that the printed table `first` names, as the runtime does.

Both ask `price`, so its numbers and the order of the events are held against outside sources: the frozen streams of E1
and E2, the desk predictions of edition E3 in its checks.json, which no implementation has made, and for the seven operations of E4 the tables
TOLD and ENDS, read once from the reference evaluator. Both ask the same `price`, so nothing else sees a wrong number of E4.

A form, a line of C or a row that this file doesn't know is an error and never skipped. Whoever adds one to the emitter adds
it here: to FORMS and `price` with an outside source, to `Meaning.term` and `written`, to LINES and `Plan.call`. What no program of this test reaches is
printed and must equal NEVER.

It doesn't look at the image header, the names of definitions and the binders' sites in the rows, the arrays of formals and of
written literals, the diagnostics, or C itself."""

from collections import Counter, namedtuple
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path
import random
import re
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "machine"))
import a1_emit
import arms
import calls as c

sys.setrecursionlimit(20000)
sys.set_int_max_str_digits(0)  # a difference is told with its numbers, and a shifted one can be long
FROZEN = HERE.parent / "frozen/A1"
E3 = HERE.parent / "editions/E3"
SEED, PROGRAMS = 12, 100  # programs for each profile and shape

# The forms for which each profile has a row in the emitter, with the number of children. None: any number.
LEAVES = {"local": 0, "literal": 0}
E1 = {**LEAVES, "call": None, "let": 2}
E2 = {**E1, "tuple": None, "add": 2, "sub": 2, "get": 2, "length": 1}
LATER = {**E2, "compare": 2, "case": 1}
CHOOSING = {**LATER, "case_of": None}  # its children: the subject, the bodies of the arms, and the else
OF_E4 = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
FORMS = {"b2-pair": LEAVES, "b3-pair": E1, "b4-pair": LEAVES, "b8-pair": LEAVES, "b13-pair": {**E1, "sub": 2},
         "a1-add-pair": {**E1, "sub": 2, "add": 2}, "a2-tuple-pair": {**E1, "tuple": None}, "a2-pair": E2, "a3a-pair": LATER, "a3b-pair": CHOOSING,
         "a4-pair": {**CHOOSING, **dict.fromkeys(OF_E4, 2)}}
FREE = {"let", "case_of"}  # no payment and no place in a list of unfinished forms
OPERATORS = ("add", "sub", "compare", "get", "length", *OF_E4)
SHARING = ("add", "sub", "compare", *OF_E4)  # from E3 on, one site can stand at both positions

GUARD = "stack guard"


class Fault(Exception):
    """The plan broke a rule of the runtime: an empty read, a full destination, something left at the end."""


class Cut(Exception):
    """The run stops at an event that it can't pay."""


class TooLong(Exception):
    pass


# Values and prices. A natural is an int. Equal compounds are one object, since a loop can double a tuple at each turn.

class Compound:
    def __init__(self, head, parts):
        self.head, self.parts = head, parts  # "tuple", or a case's choice and number

    def __repr__(self):
        return f"{self.head} of {len(self.parts)}"


MADE = {}


def made(head, *parts):
    return MADE.setdefault((head, parts), Compound(head, parts))


EMPTY = made("tuple")
NONE = made(("option", 0), EMPTY)


def is_tuple(v):
    return type(v) is Compound and v.head == "tuple"


def bits(n):
    return n.bit_length() or 1


def header(v):
    return bits(v) if type(v) is int else 1


def shown(v):
    if type(v) is int:
        return str(v)
    parts = ",".join(map(shown, v.parts))
    return f"⟨{parts}⟩" if is_tuple(v) else f"{v.head[0]}.{v.head[1]}({parts})"


def price(op, v, tag):
    """Work, construction and value of a paid form over the values of its operands. A case has its choice and its number as `tag`.
    The value of a left shift is a function: only a run that has paid for it may form it, since its amount can be any number."""
    naturals = all(type(x) is int for x in v)
    if op in ("entry", "local", "literal", "call"):
        return 1, 0, None
    if op == "tuple":
        return sum(map(header, v)) + len(v) + 1, len(v) + 1, made("tuple", *v)
    if op == "case":
        return header(v[0]) + 2, 2, made(tag, *v)
    if op == "length" and is_tuple(v[0]):
        n = len(v[0].parts)
        return 1 + bits(n), bits(n), n
    if op == "get" and is_tuple(v[0]) and type(v[1]) is int and v[1] < len(v[0].parts):
        return 2 + bits(v[1]), 0, v[0].parts[v[1]]
    if op in ("add", "sub", "compare") and naturals:
        a, b = map(bits, v)
        m, p = max(a, b), 4 * bits(2 * (a + b + 2))
        if op == "compare":
            return a + b + 3 + p + 1 + 2 * m * (a == b), 2, made(("order", (v[0] > v[1]) - (v[0] < v[1]) + 1), EMPTY)
        value = v[0] + v[1] if op == "add" else max(v[0] - v[1], 0)
        return a + b + (m + 1 if op == "add" else a) + p + 2 * (m + 1), bits(value), value
    if op in OF_E4 and naturals:
        x, y = v
        a, b = map(bits, v)
        r, p = {"mul": a + b, "and": min(a, b)}.get(op, max(a, b)), bits(2 * (a + b + 2))
        if op == "mul":
            return a + b + r + (r + 8 * p) + a * b + 2 * r, bits(x * y), x * y
        if op == "divmod" and y == 0:
            return a + b + 4, 3, made("tuple", 0, x)
        if op == "divmod":
            q, rest = divmod(x, y)
            work = (a + 4) + 8 * p + (a + 4 if a < b else (a + 2) + (b + 1) + (a - b + 1) * ((b + 1) + 1) + b + (a + 4))
            return a + b + work, 3 + bits(q) + bits(rest), made("tuple", q, rest)
        if op == "shl":  # its R comes from the width of the amount. Of a stop that the runtime certifies without a price this is still the price
            if not x:  # a row of its own: one digit is written, whatever the amount
                return a + b + 1 + 4 * bits(2 * (1 + 2)) + 1, 1, 0
            r = a + 2 ** b - 1
            return a + b + r + 4 * bits(2 * (r + 2)) + b + r, a + y, lambda: x << y
        if op == "shr":
            r, s = (1, 0) if b > bits(a) else (max(1, a - (2 ** (b - 1) if b > 1 else 0)), b)
            return a + b + r + 4 * bits(2 * (a + 2)) + s + r, max(1, a - y), x >> y
        value = {"and": x & y, "or": x | y, "xor": x ^ y}[op]
        return a + b + r + 4 * p + r + 1, bits(value), value
    c.require(op in OPERATORS, "no price for " + op)
    return sum(map(header, v)) + 1, 0, NONE


def pool(document):
    values = {}

    def of(label):
        if label not in values:
            x = document["pool"][label]
            if type(x) is not list:
                values[label] = int(x)
            elif x[0] == "natural":
                values[label] = sum(1 << i for i, digit in enumerate(x[2]) if digit == "1")
            else:
                c.require(x[0] in ("tuple", "case"), "unknown value")
                values[label] = made("tuple", *map(of, x[1])) if x[0] == "tuple" else made((x[1], x[3]), of(x[4]))
        return values[label]
    for label in document["pool"]:
        of(label)
    return values


class Account:
    """What both sides do at a payment."""

    def __init__(self, document, grant, limit):
        self.pool = pool(document)
        self.given = self.pool[document["admissions"][document["offered"][0]]]
        self.work, self.construction = grant
        self.limit, self.visits, self.events, self.owed, self.prefix, self.axis = limit, Counter(), [], [], 0, None
        self.lines, self.subjects = [], []  # what has no payment, and the analyses whose subject is running

    def line(self, kind, site, activation, *more):
        """A line without a payment. It stands after the payments so far. `more` holds values and not only names: equal ones are one object."""
        self.lines.append((len(self.events), kind, site, activation, *more))

    def enter(self, site, activation, counter=None):
        """`counter`: what counts the visits, if not the site."""
        counter = site if counter is None else counter
        self.visits[counter] += 1
        self.subjects.append((site, activation, self.visits[counter]))
        self.line("enter", site, activation, self.visits[counter])

    def select(self, site, activation, path, value):
        """path: the number of the arm, "else" or "none". value: what the arm's variable gets, or none. The visit is that of the open subject."""
        self.line("select", site, activation, self.subjects.pop()[2], path, value)

    def pay(self, op, site, activation, operands, value, guarded, pending, tag=None, counter=None):
        """operands: pairs (value, payment). Returns the new pair, or raises Cut. `value` is that of a read. `counter`: as in `enter`."""
        if len(self.events) >= self.limit:
            raise TooLong
        counter = site if counter is None else counter
        self.visits[counter] += 1
        w, k, result = price(op, [x[0] for x in operands], tag)
        self.axis = ("work" if w > self.work else "construction" if k > self.construction else GUARD if guarded else None)
        self.events.append(dict(site=site, event=op, visit=self.visits[counter], activation=activation, before=[self.work, self.construction],
                                prefix=self.prefix, request=[w, k], none=op in OPERATORS and result is NONE, stop=self.axis, origins=[x[1] for x in operands], **pending))
        self.owed.append(self.live())
        if self.axis:
            raise Cut
        self.work, self.construction, self.prefix = self.work - w, self.construction - k, self.prefix + 1
        result = result() if callable(result) else result
        return result if value is None else value, self.prefix


PENDING = {"call": "pending_arguments", "tuple": "pending_construction", "case": "pending_construction"}  # any other form: pending_primitives


def pending(open_forms):
    """The forms whose operands are being obtained, outer first: site, activation, op, position, child, operands so far."""
    lists = dict(pending_arguments=[], pending_construction=[], pending_primitives=[])
    for site, activation, op, position, child, done in open_forms:
        row = [site, activation, position, child, [[j, x[1]] for j, x in enumerate(done, 1)]]
        if op in ("tuple", "case"):
            row.append([[j, header(x[0])] for j, x in enumerate(done, 1)])
        lists[PENDING.get(op, "pending_primitives")].append(row)
    return lists


# The written program.

class Meaning(Account):
    def __init__(self, document, grant, limit=400):
        super().__init__(document, grant, limit)
        self.program, self.open, self.activation = document["program"], [], 0
        self.frames = [dict(activation=None, names={}, done=[])]
        self.result, self.from_arms, self.from_rules, self.handed, self.nones = None, 0, 0, 0, {}  # nones: the payment that stands for each analysis without a fitting case
        self.hands = c.a2_subject.edition_name(document["context"]["descriptors"]["profile"]) == "E4"  # a call in last place needs no frame
        try:
            entry = self.program["entry"]
            _, first = self.pay("entry", entry + ".entry", None, [], self.given, False, pending([]))
            self.activation, self.frames = 1, []
            self.result = self.body(entry, [(self.given, first)])[0]
        except Cut:
            pass

    def live(self):
        return [(f["activation"], holders([*f["names"].values(), *(x for done in f["done"] for x in done)])) for f in self.frames]

    def body(self, name, arguments):
        frame = dict(activation=self.activation, names={}, done=[], root=len(self.frames) == 0)
        self.frames.append(frame)
        while True:
            definition = self.program["definitions"][name]
            frame["names"] = {f"{name}.{p}": x for p, x in zip(definition["parameters"], arguments)}
            root = self.search(name, definition["rules"], arguments, frame) if "rules" in definition else definition["root"]
            value = self.term(name, root, frame, True)
            if type(value) is tuple:
                self.frames.pop()
                return value
            name, *arguments = value  # a list: the frame goes on with this definition, for a call in last place
            frame["activation"] = self.activation

    def search(self, name, rules, arguments, frame):
        """The first rule whose head fits (S3 B05). Its variables come into scope at once, and the arguments stay where they are."""
        for k, rule in enumerate(rules):
            found = [opened(pattern, value) for pattern, (value, _) in zip(rule["patterns"], arguments)]
            if None not in found:
                break
        found = [(j, *x) for j, x in enumerate(found, 1) if x]
        self.line("rule", f"{name}.rules.", frame["activation"], k, *(value for *_, value in found))
        frame["names"].update((f"{name}.r{k}.{x}", (value, self.prefix + j * PLACE)) for j, x, value in found)
        return rules[k]["body"]

    def term(self, name, occ, frame, last):
        op, *rest = self.program["definitions"][name]["sites"][occ]
        site = f"{name}.{occ}"
        if op == "let":
            value = self.term(name, rest[0], frame, False)
            self.line("let", site, frame["activation"], value[0], value[1])
            frame["names"][site] = value
            value = self.term(name, rest[1], frame, last)
            frame["names"].pop(site, None)
            return value
        if op == "case_of":
            return self.choose(name, site, rest, frame, last)
        if op == "local":
            return self.pay(op, site, frame["activation"], [], frame["names"][rest[0]][0], False, pending(self.open))
        if op == "literal":
            return self.pay(op, site, frame["activation"], [], self.pool[rest[0]], False, pending(self.open))
        tag = None
        if op in ("prim", "call"):
            target, children = rest
            op = target if op == "prim" else op
        elif op == "case":
            tag, children = tuple(rest[:2]), rest[2:]
        else:
            c.require(op in ("tuple", "get", "length", "add", "sub"), "no meaning for " + op)
            children = rest[0] if op == "tuple" else rest
        done = []
        frame["done"].append(done)
        for position, child in enumerate(children, 1):
            self.open.append((site, frame["activation"], op, position, child, done))
            done.append(self.term(name, child, frame, False))
            self.open.pop()
        jumps = op == "call" and target == name and last  # "arm": in last place inside an arm
        hands = op == "call" and target != name and last and self.hands and not frame["root"]  # the first frame stays under such a call
        paid = self.pay(op, site, frame["activation"], done, None, op == "call" and not (jumps or hands) and len(self.frames) == c.DEPTH, pending(self.open), tag)
        frame["done"].pop()
        if op != "call":
            return paid
        self.activation += 1
        self.from_arms += jumps == "arm"
        self.from_rules += bool(jumps) and "rules" in self.program["definitions"][name]
        self.handed += bool(hands)
        return [target, *done] if jumps or hands else (self.body(target, done)[0], paid[1])


    def choose(self, name, site, form, frame, last):
        """An analysis (S3 B01, B02). While its subject runs, nothing of it is in a cell. Then the variable of the arm is in scope until the arm
        ends. A value of another choice, or no case at all, gives none, and the subject's payment stands for it."""
        subject, choice, listed, otherwise = form
        self.enter(site, frame["activation"])
        value, paid = self.term(name, subject, frame, False)
        if type(value) is int or value.head == "tuple" or value.head[0] != choice:
            self.nones[self.subjects[-1]] = paid
            self.select(site, frame["activation"], "none", NONE)
            return NONE, paid
        k = next((k for k, (number, _) in enumerate(listed) if number == value.head[1]), None)
        if k is None:
            self.select(site, frame["activation"], "else", None)
            return self.term(name, otherwise, frame, last and "arm")
        self.select(site, frame["activation"], k, value.parts[0])
        names, named = frame["names"], f"{site}.b{k}"
        if named in names:  # the variable b0 of rule 0 is spelled as the first arm's at a site r0. It is hidden in the arm, and still an owner
            names["outer", named] = names.pop(named)
        names[named] = value.parts[0], paid + BOUND
        value = self.term(name, listed[k][1], frame, last and "arm")
        names.pop(named, None)
        if ("outer", named) in names:
            names[named] = names.pop(("outer", named))
        return value


# The variable of an arm has no payment. In the lists of holders it stands right after the payment of the subject that it came from. Those of a
# head stand after the payment of the call, each by its parameter.
BOUND, PLACE = .5, .01


def opened(pattern, value):
    """What a pattern takes from a value: the name of its variable and the payload, () without a variable, or None if it doesn't fit."""
    while pattern[0] == "con":
        _, choice, number, below = pattern
        if type(value) is int or value.head != (choice, number):
            return None
        value, = value.parts
        if not below:
            return () if value is EMPTY else None
        pattern, = below
    return pattern[1], value


def holders(pairs):
    """Every holder has a payment of its own."""
    return sorted(pairs, key=lambda pair: pair[1])


# The printed plan.

BAD = "(?:M1_INVALID|false)"
LINES = [(kind, re.compile(pattern)) for kind, pattern in (
    ("do", r"if\(!a1_(step|tail|open|bind|return|jump|enter)\(r,&f,(\d+)\)\) goto stop;"),
    ("select", r"b=a1_select\(r,&f,(\d+)\); if\(b<0\) goto stop;"), ("match", r"b=a1_match\(r,&f,(\d+)\); if\(b<0\) goto stop;"),
    ("path", r"if\(b==(\d+)\) \{"), ("next path", r"\} else if\(b==(\d+)\) \{"), ("paths end", r"\}"), ("nothing", "int b;"),
    ("move", r"if\(!a1_move\(r,&f,(\d+)\)\) goto stop;"),
    ("receive", r"if\(!a1_receive\(r,&f,(\d+),pass\+(\d+)\)\) return false;"),
    ("release projection", r"if\(!a1_release\(r,&f,SIZE_MAX,false\)\) return M1_INVALID;"),
    ("release", rf"if\(!a1_release\(r,&f,(\d+),false\)\) return {BAD};"),
    ("sweep", rf"for\(size_t i=(\d+);i-->0;\) if\(!a1_release\(r,&f,i,true\)\) return {BAD};"),
    ("copy", r"\{ cell pass\[(\d+)\]=\{([^{}]+(?:,\{NULL,0,0\})*)\};"), ("hand", r"if\(!a1_hand\(r,&f,(\d+),pass\)\) goto stop;"), ("clear", r"frame\[(\d+)\]=\(cell\)\{0\};"),
    ("clear by the spare", r"frame\[(\d+)\]=pass\[(\d+)\];"),
    ("invoke", r"if\(!(definition|group)_(\d+)\(r,&f,(\d+),pass\)\) goto stop; \}"),
    ("frame", r"cell frame\[(\d+)\]=\{0\};(?: activation f=\{\.cells=frame\};)?"),
    ("close", r"a1_close\(r,&f\);"), ("goto", "goto body;"), ("body", "body:"), ("stop", "stop:"), ("abandon", r"a1_abandon\(r,&f\);"),
    ("done", "return (?:true|M1_DONE);"), ("stopped", r"return (?:false|a1_project\(r\)\?M1_DONE:M1_INCOMPLETE);"),
    ("project", r"if\(!a1_project\(r\)\) \{ if\(r->transport_stop \|\| r->resource\) goto stop; return M1_INVALID; \}"),
    # Nothing to do in a run without a fault of the runtime, of the host or of the transport.
    ("nothing", rf"if\(r->fault\) return {BAD};"), ("nothing", r"A1_GUARD\(stack_call,fill\(\);\)"), ("nothing", r"\(void\)pass;"),
    ("nothing", r"if\(r->transport_stop \|\| r->resource\) \{ if\(!a1_release\(r,&f,SIZE_MAX,true\)\) return M1_INVALID; return M1_INCOMPLETE; \}"),
    ("nothing", re.escape("activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,"
                          ".call=call,.bound=r->prefix,.level=caller->level+1};")))]
# The printer for a single tree of E1 has these two steps in one line.
JOINED = re.compile(r"if\(!a1_move\(r,&f,(\d+)\) \|\| !a1_release\(r,&f,(\d+),false\)\) return M1_INVALID;")
FUNCTION = re.compile(r"\nstatic __attribute__\(\((?:noinline\)\) m1_status (root)|noinline,unused\)\) bool definition_(\d+))\([^\n]*\) \{\n(.*?)\n\}(?=\n(?:static|m1_status|const) )", re.S)
DRIVER = re.compile(r"\nstatic __attribute__\(\(noinline,unused\)\) bool group_(\d+)\(run \*r,activation \*caller,size_t call,cell \*given\) \{\ncell pass\[(\d+)\];\na1_carry\(r,call,given,pass,(\d+)\);\ndo \{\n(.*?)\nelse return a1_lost\(r\);\n"
                    r"\} while\(\(call=r->handed\)\);\nreturn true; \}(?=\nstatic )", re.S)
WAY = re.compile(r"(?:else )?if\(call==(\d+)\) \{ if\(!definition_(\d+)\(r,caller,(\d+),pass\)\) return false; \}")
Row = namedtuple("Row", "occ site literal op parent position callee arity binding cell children tag arms heads first")


def read_line(line):
    if joined := JOINED.fullmatch(line):
        return [("move", (int(joined[1]),)), ("release", (int(joined[2]),))]
    for kind, pattern in LINES:
        if found := pattern.fullmatch(line):
            if kind == "copy":
                cells = tuple(int(x) for x in re.findall(r"frame\[(\d+)\]", found[2]))
                return [(kind, (int(found[1]), int(found[1]) - found[2].count("NULL"), cells))]
            return [(kind, tuple(int(x) if x.isdigit() else x for x in found.groups()))]
    raise ValueError("unknown line " + line)


def past(code, at):
    """The next path of the same analysis, or its end. `at` is the place after the head of a path."""
    depth = 0
    while depth or code[at][0] not in ("next path", "paths end"):
        depth += (code[at][0] == "path") - (code[at][0] == "paths end")
        at += 1
    return at


def c_text(column):
    if column == "NULL":
        return None
    c.require(column[0] == column[-1] == '"', "unknown text " + column)
    raw = re.sub(rb"\\([0-7]{3})", lambda x: bytes([int(x[1], 8)]), column[1:-1].encode("latin-1"))
    return raw.decode("utf-8")


def read_plan(source):
    """The rows, the bodies, and the sizes of the three tables."""
    text = source.decode()
    arrays = {found[1]: tuple(map(int, found[2].split(","))) for found in re.finditer(r"static const size_t (args_\d+)\[\]=\{([^{}]+)\};", text)}
    texts = lambda found: [x.split(",") for x in re.findall(r"\{([^{}]*)\}", found[1])] if found else []
    choices = [c_text(x[0]) for x in texts(re.search(r"static const m1_choice choices\[\]=\{(.*)\};", text))]
    listed = {found[1]: tuple((int(x[0]), int(x[1])) for x in texts(re.match(r"(.*)", found[2]))) for found in re.finditer(r"static const arm (arms_\d+)\[\]=\{(.*)\};", text)}
    asked = {found[1]: [(choices[int(x[0])], int(x[1].rstrip("u"))) for x in texts(re.match(r"(.*)", found[2]))[:-1]]
             for found in re.finditer(r"static const struct case_tag (tags_\d+)\[\]=\{(.*)\};", text)}

    def places(line):
        """Of each place in the heads: the tags, the variable's cell and whether it has a name. The last row ends the list."""
        found = []
        for where, depth, cell, name in texts(re.match(r"(.*)", line))[:-1]:
            tags, start = where.split("+")
            found.append((tuple(asked[tags][int(start):int(start) + int(depth)]), int(cell), name != "NULL"))
        return tuple(found)
    heads = {found[1]: places(found[2]) for found in re.finditer(r"static const pattern (heads_\d+)\[\]=\{(.*)\};", text)}
    rows, first = [], re.search(r"static const size_t first\[\]=\{([0-9,]+)\};", text)
    c.require(bool(first) == (re.search(r"\nstatic const image program=\{.*,first,(?:NULL|loom_a1_subjects),", text) is not None), "a table of first copies that the image doesn't name")
    first = [int(x) for x in first[1].split(",")] if first else None
    for line in re.search(r"static const node nodes\[\]=\{\n(.*?)\n\};", text, re.S)[1].split("\n"):
        columns = line[1:-2].split(",")
        c.require(line[0] == "{" and line[-2:] == "}," and len(columns) in (16, 20), "unknown row " + line)
        op = columns[3].lower()
        left, right, parent, position, arity, binding, cell = (int(columns[k]) for k in (4, 5, 6, 7, 10, 11, 12))
        children = arrays[columns[13]] if columns[13] != "NULL" else (left, right) if op in ("add", "sub", "let") else ()
        tag, branches = None, ()
        if op in ("case", "analysis"):
            tag = choices[int(columns[16])], int(columns[17].rstrip("u"))
            branches = listed[columns[18]] if columns[18] != "NULL" else ()
            c.require(op == "case" or len(branches) == tag[1], "unknown arms " + line)
        if op == "rules":
            tag = int(columns[16]), int(columns[17])
            c.require(len(heads[columns[19]]) == tag[0] * tag[1] and tag[1] == len(children), "unknown heads " + line)
        rows.append(Row(*map(c_text, columns[:3]), op, parent, position, c_text(columns[9]), arity, binding, cell, children, tag, branches, heads[columns[19]] if op == "rules" else (), first[len(rows)] if first else len(rows)))
    bodies = {found[1] or int(found[2]): [step for line in found[3].split("\n") for step in read_line(line)] for found in FUNCTION.finditer(text)}
    for found in DRIVER.finditer(text):  # by site: the definition that it calls, with the site's own number
        ways = [WAY.fullmatch(line) for line in found[4].split("\n")]
        c.require(found[2] == found[3], "room of a driver")
        c.require(all(way and way[1] == way[3] for way in ways) and len({way[1] for way in ways}) == len(ways), "unknown driver")
        bodies["group", int(found[1])] = {**{int(way[1]): int(way[2]) for way in ways}, "room": int(found[2])}
    c.require(text.count("bool group_") == sum(type(name) is tuple for name in bodies), "unknown driver")
    size = lambda name: int((re.search(rf"^{name} loom_a1_\w+\[(\d+)\]", text, re.M) or [0, 0])[1])
    c.require("root" in bodies and sum(type(name) is int for name in bodies) == len(set(re.findall(r"definition_(\d+)\(run \*r", text))), "unknown function")
    return rows, bodies, (size("ticket"), size("argument_set"), size("producer"), size("open_subject"))


class Plan(Account):
    """A cell is None or [value, payment, activation of its frame, already an argument]."""

    def __init__(self, plan, document, grant, limit=400, steps=None):
        super().__init__(document, grant, limit)
        self.rows, self.bodies, self.sizes = plan
        for i, row in enumerate(self.rows):  # as valid_copies in the runtime, with every child in its place
            other = self.rows[row.first]
            said = lambda x: (x.op, x.site, x.literal, x.callee, x.arity, x.tag, [number for number, _ in x.arms], x.heads)
            if other.first != row.first or row.first > i or said(row) != said(other):
                raise Fault("copies that differ")
        self.steps = Counter() if steps is None else steps
        self.walked = set()  # the steps by body and place, and the rows
        self.frames, self.sets, self.holders, self.activation, self.projection, self.result = [], [], 0, 0, None, None
        self.over = None  # a call that is handed over: its site, its arguments, and the activation that paid it
        done = self.call("root", None, 0, ())
        if self.holders or self.sets or self.projection or done == bool(self.axis):
            raise Fault(f"left: {self.holders} holders, {len(self.sets)} sets")

    def live(self):
        return [(f["activation"], holders([tuple(x[:2]) for x in f["cells"] if x])) for f in self.frames]

    def look(self, frame, i, why):
        cells = frame["cells"]
        if not i < len(cells) or not cells[i]:
            raise Fault(f"{why}: empty cell {i}")
        if cells[i][2] != frame["activation"]:
            raise Fault(f"{why}: holder of another activation in cell {i}")
        return cells[i]

    def take(self, frame, i, why):
        found = self.look(frame, i, why)
        frame["cells"][i] = None
        return found

    def put(self, frame, i, holder):
        if not i < len(frame["cells"]) or frame["cells"][i]:
            raise Fault(f"full cell {i}")
        frame["cells"][i] = holder

    def opened(self):
        """The forms around the current site of each frame, by the links of the rows."""
        for frame in self.frames:
            line, i = [], frame["site"]
            while self.rows[i].parent:
                up, position = self.rows[i].parent, self.rows[i].position
                line.append((up, position, i))
                i = up
            for up, position, i in reversed(line):
                form = self.rows[up]
                if form.op not in ("let", "analysis", "rules"):
                    done = [frame["cells"][self.rows[k].cell] for k in form.children[:position - 1]]
                    if None in done:
                        raise Fault("a pending operand is gone")
                    yield form.site, frame["activation"], form.op, position, self.rows[i].occ, done

    def event(self, frame, i, tail):
        form = self.rows[i]
        self.walked.add(i)
        frame["site"] = i
        operands = [self.look(frame, self.rows[k].cell, "operand") for k in form.children]
        value = None
        if form.op == "entry":
            value = self.given
        elif form.op == "literal":
            value = self.pool[self.rows[form.first].literal]
        elif form.op == "local":
            value = self.look(frame, form.binding, "read")[0]
        elif form.op == "call":
            if self.sets[-1:] != [(frame["activation"], i, form.arity)] or form.arity != len(operands):
                raise Fault("argument set")
            if any(x[3] for x in operands) or len({x[1] for x in operands}) != len(operands):
                raise Fault("argument that is no new payment")
        elif form.op in ("let", "analysis", "rules"):
            raise Fault(form.op + " has no event")
        value, payment = self.pay(form.op, form.site, frame["activation"], operands, value,
                                  form.op == "call" and not tail and len(self.frames) == c.DEPTH, pending(self.opened()), form.tag, form.first)
        if form.op == "entry":
            self.activation = frame["activation"] = 1
        if form.op == "call":
            self.activation += 1
            for x in operands:
                x[3] = True
            return payment
        self.put(frame, form.cell, [value, payment, frame["activation"], False])
        self.holders += 1
        if self.holders > self.sizes[0]:
            raise Fault("more holders than tickets")

    def choose(self, frame, i):
        """The step after the subject. The new holder comes first and the subject goes after it, so for a moment both have a ticket."""
        form = self.rows[i]
        if [x[:2] for x in self.subjects[-1:]] != [(form.site, frame["activation"])]:
            raise Fault("the selection of another analysis")
        cell = self.rows[form.children[0]].cell
        value, paid = self.look(frame, cell, "subject")[:2]
        path = len(form.children) - 1
        if type(value) is Compound and value.head[0] == form.tag[0] and value.head != "tuple":
            path = next((k for k, (number, _) in enumerate(form.arms) if number == value.head[1]), len(form.arms))
            if path == len(form.children) - 1:
                raise Fault("an analysis without a path for this case")
        self.walked.add(i)
        if path == len(form.arms) < len(form.children) - 1:
            self.select(form.site, frame["activation"], "else", None)
        else:
            arm = path < len(form.arms)
            if self.holders == self.sizes[0]:
                raise Fault("no ticket for the variable of an arm")
            self.select(form.site, frame["activation"], path if arm else "none", value.parts[0] if arm else NONE)
            self.put(frame, form.arms[path][1] if arm else form.cell, [value.parts[0], paid + BOUND, frame["activation"], False] if arm else [NONE, paid, frame["activation"], False])
            self.holders += 1
        self.take(frame, cell, "subject")
        self.holders -= 1
        return path

    def match(self, frame, i):
        """The search of the rules, right after a call or a jump. Every variable of the head becomes a holder of its own."""
        form = self.rows[i]
        if form.op != "rules":
            raise Fault("a search at another form")
        self.walked.add(i)
        width, count = form.tag
        arguments = [self.look(frame, j, "match")[0] for j in range(width)]
        for path in range(count):
            found = []
            for j, (tags, cell, named) in enumerate(form.heads[path * width:(path + 1) * width]):
                value = arguments[j]
                for tag in tags:
                    if type(value) is int or value.head != tag:
                        break
                    value, = value.parts
                else:
                    if named or value is EMPTY:
                        found.append((j + 1, cell, value) if named else None)
                        continue
                break
            if len(found) == width:
                break
        else:
            raise Fault("no rule")
        found = [x for x in found if x]
        self.line("rule", form.site, frame["activation"], path, *(value for *_, value in found))
        for j, cell, value in found:
            self.put(frame, cell, [value, self.prefix + j * PLACE, frame["activation"], False])
            self.holders += 1
            if self.holders > self.sizes[0]:
                raise Fault("no ticket for the variable of a head")
        return path

    def driven(self, name, caller, site, given):
        """The calls of a driver. The value goes to the first site, as if that call had paid it. The driver's array has `room` places."""
        first, setter = (site, self.prefix), caller["activation"]
        while True:
            if site not in self.bodies[name]:
                raise Fault("a call without its way")
            if not self.call(self.bodies[name][site], caller, site, given, first, setter):
                return False
            if not self.over:
                return True
            (site, given, setter), self.over = self.over, None
            if len(given) > self.bodies[name]["room"]:
                raise Fault("more arguments than places")

    def call(self, name, caller, site, given, first=None, setter=None):
        """One function. True after its normal end, False after a cut. `site` is that of the call, and `first` the site and the payment that get the
        value, if that is another call. `setter` is the activation that opened the set of the arguments."""
        code, at, handed, returned, path = self.bodies[name], 0, None, False, None
        first = first or (site, self.prefix)
        frame = dict(cells=(), activation=self.activation if caller else None, site=0)
        self.frames.append(frame)
        while True:
            if at == len(code):
                raise Fault("the body has no end")
            kind, numbers = code[at]
            self.walked.add((name, at))
            at += 1
            i = numbers[-1] if numbers else None
            self.steps[numbers[0] if kind == "do" else kind] += 1
            if kind == "do":
                kind = numbers[0]
            if kind in ("step", "tail"):
                try:
                    self.event(frame, i, kind == "tail")
                except Cut:
                    at = code.index(("stop", ()))
            elif kind == "frame":
                frame["cells"] = [None] * i
            elif kind == "open":
                self.sets.append((frame["activation"], i, self.rows[i].arity))
                if len(self.sets) > self.sizes[1] or sum(x[2] for x in self.sets) > self.sizes[2]:
                    raise Fault("more argument sets than planned")
            elif kind == "enter":
                self.enter(self.rows[i].site, frame["activation"], self.rows[i].first)
                if len(self.subjects) > self.sizes[3]:
                    raise Fault("more open subjects than planned")
            elif kind == "select":
                path = self.choose(frame, i)
            elif kind == "match":
                path = self.match(frame, i)
            elif kind == "path":
                while code[at - 1][0] != "paths end" and code[at - 1][1][0] != path:
                    at = past(code, at) + 1
            elif kind == "next path":  # the end of the path that ran
                while code[at - 1][0] != "paths end":
                    at = past(code, at) + 1
            elif kind == "bind":
                value = self.look(frame, self.rows[self.rows[i].children[0]].cell, "bind")
                self.line("let", self.rows[i].site, frame["activation"], *value[:2])
                self.put(frame, self.rows[i].binding, self.take(frame, self.rows[self.rows[i].children[0]].cell, "bind"))
            elif kind == "return":
                holder = self.take(frame, i, "return")
                holder[1:] = first[1], caller["activation"], False
                self.put(caller, self.rows[first[0]].cell, holder)
                returned = True
            elif kind == "jump":
                for j, k in enumerate(self.rows[i].children):
                    holder = self.take(frame, self.rows[k].cell, "jump")
                    self.put(frame, j, holder)
                    holder[2] = self.activation
                self.shut(frame["activation"], i)
                frame["activation"] = self.activation
            elif kind == "hand":
                if self.rows[i].op != "call" or not all(self.look(frame, self.rows[k].cell, "hand")[3] for k in self.rows[i].children):
                    raise Fault("hand over without a call")
                self.over = i, [self.take(frame, self.rows[k].cell, "hand") for k in self.rows[i].children], frame["activation"]
                returned = True
            elif kind == "receive":
                if numbers[1] >= len(given):
                    raise Fault("receive")
                self.put(frame, numbers[0], given[numbers[1]])
                given[numbers[1]][2] = frame["activation"]
            elif kind == "close":
                self.shut(caller["activation"] if setter is None else setter, site)
            elif kind == "release":
                self.take(frame, i, "release")
                self.holders -= 1
            elif kind == "copy":
                handed = [self.look(frame, k, "argument") for k in i]
                if numbers[1] != len(handed):
                    raise Fault("width of the transfer")
            elif kind == "clear by the spare":
                if i != len(handed):
                    raise Fault("a cell is emptied by a full one")
                frame["cells"][numbers[0]] = None
            elif kind == "clear":
                frame["cells"][i] = None
            elif kind == "invoke":
                if self.rows[i].op != "call" or not (self.driven(numbers[:2], frame, i, handed) if numbers[0] == "group" else self.call(numbers[1], frame, i, handed)):
                    at = code.index(("stop", ()))
            elif kind == "goto":
                at = code.index(("body", ()))
            elif kind == "move":
                self.projection = self.take(frame, i, "move")
            elif kind == "project":
                if not self.projection:
                    raise Fault("no projection")
                self.result = self.projection[0]
            elif kind == "release projection":
                self.projection = None
                self.holders -= 1
            elif kind == "sweep":
                if i != len(frame["cells"]):
                    raise Fault("a sweep of another size than the frame")
                self.holders -= sum(map(bool, frame["cells"][:i]))
                frame["cells"][:i] = [None] * i
            elif kind == "abandon":
                while self.sets and self.sets[-1][0] == frame["activation"]:
                    self.sets.pop()
            elif kind in ("done", "stopped"):
                if any(frame["cells"]):
                    raise Fault("a cell is left")
                if kind == "done" and returned != (caller is not None):
                    raise Fault("an end without a value")
                self.frames.pop()
                return kind == "done"
            else:
                c.require(kind in ("nothing", "body", "stop", "paths end"), "unknown step " + kind)

    def shut(self, activation, site):
        if self.sets[-1:] != [(activation, site, self.rows[site].arity)]:
            raise Fault("another argument set")
        self.sets.pop()


# Comparisons. Each gives the first difference as text, or None.

def difference(plan, meaning):
    for k, (a, b) in enumerate(zip(plan.events, meaning.events)):
        if a != b:
            name = next(x for x in a if a[x] != b[x])
            return f"record: event {k} {b['site']} {name}: plan {a[name]}, program {b[name]}"
        if plan.owed[k] != meaning.owed[k]:
            return f"cells: event {k} {b['site']}: plan {plan.owed[k]}, program {meaning.owed[k]}"
    if plan.lines != meaning.lines or plan.subjects != meaning.subjects:
        a, b = next(((a, b) for a, b in zip([*plan.lines, "no line"], [*meaning.lines, "no line"]) if a != b), (plan.subjects, meaning.subjects))
        return f"record: lines without a payment: plan {a}, program {b}"
    a, b = ((len(x.events), x.axis, x.result) for x in (plan, meaning))
    return None if a == b else f"record: end: plan {a}, program {b}"


def judged(source, document, grant, meaning, steps=None):
    """The same for a printed text. A fault of the runtime is a difference too."""
    try:
        return difference(Plan(source if type(source) is tuple else read_plan(source), document, grant, len(meaning.events) + 5, steps), meaning)
    except Fault as fault:
        return "fault: " + str(fault)
    except TooLong:
        return "record: more events"


def against_stream(meaning, stream):
    events = [x for x in stream if x["kind"] == "private-event"]

    def number(operand):
        """Its payment. A none of an analysis has no payment: the stream names the analysis, and the program knows what stands for it."""
        if "paid_event" in operand:
            return operand["paid_event"]["commit_ordinal"]
        origin = operand["origin"]
        return meaning.nones.get((origin["site"], origin["activation"], origin["visit"])) if origin["origin"] == "Q-CaseNone" else None
    for k, (e, x) in enumerate(zip(meaning.events, events)):
        if e["stop"] == GUARD:
            return None  # the evaluator has no such limit
        w, k2 = e["request"]
        pairs = dict(site=x["site"], event=x["event"], visit=x["visit"], activation=x["activation"], before=x["balances_before"],
                     prefix=x["committed_prefix_before"], stop=x["terminal"].get("stop", {}).get("axis"),
                     request=[x["requested"][0], k2 if x["requested"][1] is None else x["requested"][1]])
        for name in ("pending_arguments", "pending_construction", "pending_primitives"):
            pairs[name] = [[p["site"], p["activation"], p["position"], p["child"], [[q["position"], number(q)] for q in p["completed"]],
                            *([[[q["position"], q["contribution"]] for q in p["contribution_reads"]]] if name == "pending_construction" else [])]
                           for p in x.get(name, [])]
        for name, theirs in pairs.items():
            if e[name] != theirs:
                return f"event {k} {x['site']} {name}: here {e[name]}, stream {theirs}"
        if x["event_debit"] != ([0, 0] if e["stop"] else [w, k2]):
            return f"event {k} {x['site']}: debit"
        paid = x["fragments"][0]["prepayment"] if x["event"] == "call" else x["source"]["operands"] if e["origins"] and "operands" in (x.get("source") or {}) else None
        if paid is not None and e["origins"] != [number(q) for q in paid]:
            return f"event {k} {x['site']}: payments of the operands"
    if len(events) != len(meaning.events):
        return "number of events"
    ours = [("analysis-" + x[1], *x[2:5]) for x in meaning.lines if x[1] in ("enter", "select")]
    theirs = [(x["transition"], x["site"], x["activation"], x["visit"]) for x in stream if x.get("transition") in ("analysis-enter", "analysis-select")]
    if ours != theirs:
        return f"analyses: here {ours}, stream {theirs}"
    end = next(x["projection"] for x in stream if x["kind"] == "public-projection")
    theirs = (end["stop"]["axis"], None) if "stop" in end else (None, str(end["result"]))
    return None if (meaning.axis, None if meaning.axis else shown(meaning.result)) == theirs else f"end: here {meaning.axis} {meaning.result!r}, stream {theirs}"


# What was reached.

class Reached:
    def __init__(self):
        self.programs, self.outcomes, self.places, self.steps, self.lines, self.shared = set(), set(), set(), Counter(), Counter(), set()

    def document(self, document):
        """Count a program by its text and the order of its sites, not by its start."""
        self.programs.add(sha256(json.dumps(document["program"], ensure_ascii=False).encode()).digest())
        for definition in document["program"]["definitions"].values():
            named = lambda op, children: ("case_of" if op == arms.OP else op, children)
            sites = {occ: named(*arms.said(item)[:2]) for occ, item in definition["sites"].items()}
            self.places.update((op, min(position, 3), sites[child][0]) for op, children in sites.values() for position, child in enumerate(children, 1))
            self.shared.update((op, sites[children[0]][0]) for op, children in sites.values() if op in SHARING and children[0] == children[1])

    def run(self, profile, meaning):
        edition = c.a2_subject.edition_name(profile)
        for e in meaning.events:
            self.outcomes.add((edition, e["event"] + " of a wrong kind" * e["none"], e["stop"] or "paid"))
        self.lines.update("select " + (x[5] if type(x[5]) is str else "arm") if x[1] == "select" else "rule %s" % ("later" if x[4] else 0) if x[1] == "rule" else x[1] for x in meaning.lines)
        self.steps["jump out of an arm"] += meaning.from_arms
        self.steps["jump out of a rule"] += meaning.from_rules
        self.steps["handed over"] += meaning.handed
        self.lines["cut with %s open" % min(len(meaning.subjects), 2)] += bool(meaning.axis and meaning.subjects)


def never(reached):
    """What the forms allow and nothing reached."""
    forms = {}
    for profile, table in FORMS.items():
        forms.setdefault(c.a2_subject.edition_name(profile), {}).update(table)
    lines = []
    for edition, table in forms.items():
        free = {"entry", "local", "literal", "call", "get"}  # these construct nothing
        wrong = [op + " of a wrong kind" for op in OPERATORS if op in table and edition != "E1"]
        for op in ("entry", *(x for x in table if x not in FREE), *wrong):
            for stop in ("paid", "work", *(() if op in free or op in wrong else ("construction",)), *((GUARD,) if op == "call" else ())):
                if (edition, op, stop) not in reached.outcomes:
                    lines.append(f"{edition} {op} {stop}")
    every = {op: arity for table in forms.values() for op, arity in table.items()}
    lines += [f"{child} as child {position} of {op}" for op, arity in every.items() for position in range(1, (3 if arity is None else arity) + 1)
              for child in every if (op, position, child) not in reached.places]
    lines += [f"{child} at both positions of {op}" for op in SHARING for child in (*LATER, *OF_E4) if (op, child) not in reached.shared]
    lines += [f"line {kind}" for kind in ("let", "enter", "select arm", "select else", "select none", "rule 0", "rule later", "cut with 1 open", "cut with 2 open") if not reached.lines[kind]]
    lines += [f"step {kind}" for kind in ("step", "tail", "open", "bind", "return", "jump", "jump out of an arm", "jump out of a rule", "handed over", "enter", *dict.fromkeys(k for k, _ in LINES if k != "do")) if not reached.steps[kind]]
    return lines


# The parts.

def emitted(document):
    raw = document if type(document) is bytes else json.dumps(document, ensure_ascii=False, separators=(",", ":")).encode()
    return a1_emit.emit(raw, "production")[0]


def frozen(reached):
    """The frozen starts of E1, E2 and E3: plan against program, and program against the frozen stream."""
    count, wrong = Counter(), []
    for path in sorted(FROZEN.rglob("starts/*.json")):
        stream = path.parent.parent / "streams" / f"{path.stem}-ordinary.jsonl"
        raw = path.read_bytes()
        if len(raw) > 20000:
            count["left out: longer than 20,000 bytes"] += 1
            continue
        records = [json.loads(x) for x in stream.read_bytes().splitlines()] if stream.is_file() else []
        if not any(x["kind"] == "private-event" for x in records):
            count["left out: no frozen run"] += 1
            continue
        document = json.loads(raw)
        if document["context"]["schedule"] != "no-external-interruption":
            count["left out: interrupted from outside"] += 1
            continue
        try:
            source = emitted(raw)
        except ValueError as refusal:
            count["refused: " + str(refusal)] += 1
            continue
        grant = tuple(int(document["grant"][k]) for k in "WC")
        reached.document(document)
        try:
            meaning = Meaning(document, grant, 1000)
        except TooLong:
            count["left out: more than 1,000 events"] += 1
            continue
        found = judged(source, document, grant, meaning, reached.steps) or against_stream(meaning, records)
        reached.run(document["context"]["descriptors"]["profile"], meaning)
        count["equal" if found is None else "DIFFERENT"] += 1
        if found:
            wrong.append((path.stem, found))
    return count, wrong


def predicted(x):
    """A result in checks.json: a natural, a printed value, a tuple as a list, or a case as [choice, number, payload]."""
    if type(x) is not list:
        return str(x)
    return f"{x[0]}.{x[1]}({predicted(x[2])})" if x and type(x[0]) is str else "⟨" + ",".join(map(predicted, x)) + "⟩"


def examples(reached):
    """The starts of edition E3 with their predicted result, payment and stop."""
    count, wrong = Counter(), []
    for name, row in json.loads((E3 / "checks.json").read_bytes())["examples"].items():
        raw = (E3 / row["file"]).read_bytes()
        document = json.loads(raw)
        try:
            c.check_profile(document)
        except ValueError as refusal:
            count["refused: " + str(refusal)] += 1
            continue
        if c.program_grounds(document):
            count["only reports"] += 1
            continue
        source = emitted(raw)
        screened = c_text(re.search(rb'static const image program=\{.*,("[^"]*"|NULL),(?:ruled|NULL),\d+\};\n', source)[1].decode()) if row["profile"] == "a3b-pair" else None
        if screened or row["outcome"] == "tool-error":  # the image refuses it, and no plan runs (S3 B14)
            seen = bool(screened and screened.startswith("analysis as a live primitive operand at ")) and row["outcome"] == "tool-error"
            count["refused by its image" if seen else "DIFFERENT"] += 1
            if not seen:
                wrong.append((name, screened))
            continue
        reached.document(document)
        grant = tuple(document["grant"][k] for k in "WC")
        meaning = Meaning(document, grant)
        found = judged(source, document, grant, meaning, reached.steps)
        reached.run(row["profile"], meaning)
        paid = [grant[0] - meaning.work, grant[1] - meaning.construction]
        want = (row["paid"], row["outcome"] == "return", predicted(row["result"]) if row["outcome"] == "return" else None)
        got = (paid, meaning.axis is None, None if meaning.axis else shown(meaning.result))
        if found is None and want != got:
            found = f"predicted {want}, here {got}"
        count["equal" if found is None else "DIFFERENT"] += 1
        if found:
            wrong.append((name, found))
    return count, wrong


# What the reference evaluator (reference/ocaml, observer `ordinary`) said of E4, read once. TOLD: the operands of an operation, with work,
# construction and result as it pays them on a grant of 10,000,000 each. ENDS: of each kept
# start of a4_compared.json without an outside stop, whose stream has the digest written there, the work and the construction paid, and the result or the axis of the stop.
TOLD = {
    "mul": [(0, 0, 43, 1, "0"), (0, 45, 81, 1, "0"), (1, 1, 43, 1, "1"), (45, 6, 103, 9, "270"), (4294967295, 4294967295, 1408, 64, "18446744065119617025"),
        (4294967296, 3, 297, 34, "12884901888"), (18446744073709551615, 18446744073709551615, 4808, 128, "340282366920938463426481119284349108225"), (NONE, 5, 5, 0, "option.0(⟨⟩)"),
        (5, EMPTY, 5, 0, "option.0(⟨⟩)")],
    "divmod": [(0, 0, 6, 3, "⟨0,0⟩"), (45, 0, 11, 3, "⟨0,45⟩"), (0, 1, 53, 5, "⟨0,0⟩"), (1, 1, 53, 5, "⟨1,0⟩"), (0, 5, 46, 5, "⟨0,0⟩"), (6, 45, 63, 7, "⟨0,6⟩"), (6, 7, 77, 7, "⟨0,6⟩"),
        (7, 6, 77, 5, "⟨1,1⟩"), (45, 6, 104, 8, "⟨7,3⟩"), (4294967295, 4294967295, 333, 5, "⟨1,0⟩"), (18446744073709551616, 4294967296, 1589, 37, "⟨4294967296,0⟩"),
        (18446744073709551616, 18446744073709551615, 667, 5, "⟨1,1⟩"), (18446744073709551615, 1, 526, 68, "⟨18446744073709551615,0⟩"), (NONE, 0, 3, 0, "option.0(⟨⟩)"),
        (5, EMPTY, 5, 0, "option.0(⟨⟩)")],
    "shl": [(0, 0, 16, 1, "0"), (0, 6, 18, 1, "0"), (45, 0, 42, 6, "45"), (1, 1, 23, 2, "2"), (1, 2, 29, 3, "4"), (45, 6, 58, 12, "2880"), (1, 31, 103, 32, "2147483648"),
        (1, 33, 173, 34, "8589934592"), (4294967295, 33, 266, 65, "36893488138829168640"),
        (3, 300, 1090, 302, "6111107929003458258805337065228134483154405180997808751908421348063143899290010118550192128"), (NONE, 5, 5, 0, "option.0(⟨⟩)"),
        (5, EMPTY, 5, 0, "option.0(⟨⟩)")],
    "shr": [(0, 0, 17, 1, "0"), (5, 4, 24, 1, "0"), (100, 7, 39, 1, "0"), (100, 8, 33, 1, "0"), (1, 0, 17, 1, "1"), (1, 1, 17, 1, "0"), (45, 1, 40, 5, "22"), (45, 3, 38, 3, "5"), (45, 5, 36, 1, "1"), (45, 6, 36, 1, "0"), (45, 8, 32, 1, "0"),
        (18446744073709551616, 3, 227, 62, "2305843009213693952"), (18446744073709551616, 64, 113, 1, "1"), (18446744073709551616, 65, 113, 1, "0"),
        (18446744073709551616, 127, 113, 1, "0"), (18446744073709551616, 128, 107, 1, "0"), (NONE, 5, 5, 0, "option.0(⟨⟩)"), (5, EMPTY, 5, 0, "option.0(⟨⟩)")],
    "and": [(0, 0, 21, 1, "0"), (0, 1, 21, 1, "0"), (1, 1, 21, 1, "1"), (45, 6, 36, 3, "4"), (45, 45, 45, 6, "45"), (7, 8, 34, 1, "0"), (4294967295, 4294967296, 162, 1, "0"),
        (18446744073709551615, 18446744073709551615, 293, 64, "18446744073709551615"), (EMPTY, 5, 5, 0, "option.0(⟨⟩)")],
    "or": [(0, 0, 21, 1, "0"), (0, 1, 21, 1, "1"), (1, 1, 21, 1, "1"), (45, 6, 42, 6, "47"), (45, 45, 45, 6, "45"), (7, 8, 36, 4, "15"), (4294967295, 4294967296, 164, 33, "8589934591"),
        (18446744073709551615, 18446744073709551615, 293, 64, "18446744073709551615"), (EMPTY, 5, 5, 0, "option.0(⟨⟩)")],
    "xor": [(0, 0, 21, 1, "0"), (0, 1, 21, 1, "1"), (1, 1, 21, 1, "0"), (45, 6, 42, 6, "43"), (45, 45, 45, 1, "0"), (7, 8, 36, 4, "15"), (4294967295, 4294967296, 164, 33, "8589934591"),
        (18446744073709551615, 18446744073709551615, 293, 1, "0"), (EMPTY, 5, 5, 0, "option.0(⟨⟩)"), (18446744073709551615, 18446744073709551614, 293, 1, "1")]}
ENDS = {
    "mul-45-6": (114, 9, "270"), "mul-45-6-w": (11, 0, "work"), "mul-45-6-c": (11, 0, "construction"), "mul-615-615": (4819, 128, "340282366920938463426481119284349108225"),
    "mul-pair-5": (16, 0, "option.0(⟨⟩)"), "divmod-45-6": (115, 8, "⟨7,3⟩"), "divmod-45-6-w": (11, 0, "work"), "divmod-45-6-c": (11, 0, "construction"), "divmod-6-45": (74, 7, "⟨0,6⟩"),
    "divmod-6-45-w": (11, 0, "work"), "divmod-6-45-c": (11, 0, "construction"), "divmod-45-0": (22, 3, "⟨0,45⟩"), "divmod-45-0-w": (11, 0, "work"),
    "divmod-45-0-c": (11, 0, "construction"), "divmod-1-1": (64, 5, "⟨1,0⟩"), "divmod-558-760": (1717, 72, "⟨3737105580,68719476758⟩"), "divmod-pair-5": (16, 0, "option.0(⟨⟩)"),
    "shl-45-6": (69, 12, "2880"), "shl-45-6-w": (11, 0, "work"), "shl-45-6-c": (11, 0, "construction"), "shl-0-6": (29, 1, "0"), "shl-1-9": (76, 10, "512"), "shl-1-1": (34, 2, "2"),
    "shl-pair-5": (16, 0, "option.0(⟨⟩)"), "shr-45-5": (47, 1, "1"), "shr-45-5-w": (11, 0, "work"), "shr-45-5-c": (11, 0, "construction"), "shr-45-45": (45, 1, "0"),
    "shr-617-33": (186, 32, "2147483648"), "shr-1-0": (28, 1, "1"), "shr-pair-5": (16, 0, "option.0(⟨⟩)"), "and-45-6": (47, 3, "4"), "and-45-6-w": (11, 0, "work"),
    "and-45-6-c": (11, 0, "construction"), "and-7-2": (37, 2, "2"), "and-pair-5": (16, 0, "option.0(⟨⟩)"), "or-45-6": (53, 6, "47"), "or-45-6-w": (11, 0, "work"),
    "or-45-6-c": (11, 0, "construction"), "or-pair-5": (16, 0, "option.0(⟨⟩)"), "xor-45-45": (56, 1, "0"), "xor-45-45-w": (11, 0, "work"), "xor-45-45-c": (11, 0, "construction"),
    "xor-592-6": (145, 34, "8589934598"), "xor-pair-5": (16, 0, "option.0(⟨⟩)"), "euclid-48-36": (321, 20, "12"), "power-3-13": (1538, 110, "1594323"),
    "zero-0": (147, 15, "⟨0,0,⟨0,0⟩,option.0(⟨⟩)⟩"), "zero-9": (238, 22, "⟨0,18,⟨9,0⟩,option.0(⟨⟩)⟩"), "bare-9": (124, 12, "⟨⟨0,12⟩,⟨0,0⟩⟩"), "twice-or": (194, 14, "option.0(⟨⟩)"),
    "border-3-5-32-7": (7, 0, "work"), "border-3-5-33-7": (7, 0, "work"), "border-1-5-32-14": (11, 0, "work"), "border-1-5-17-7": (7, 0, "work"), "border-1-5-2-14": (11, 0, "work"),
    "border-0-6-0-7": (7, 0, "work"), "border-shr-45-3-40-0": (11, 0, "work"), "point-1-40": (33, 1, "work"), "other-zero-9": (58, 4, "⟨0,9⟩")}


def kept(reached):
    """The prices of E4 against TOLD. Then its kept starts: plan against program, and the end against ENDS."""
    count, wrong = Counter(), []
    for op, rows in TOLD.items():
        for x, y, *told in rows:
            work, construction, result = price(op, [x, y], None)
            got = [work, construction, shown(result() if callable(result) else result)]
            count["prices equal" if got == told else "DIFFERENT"] += 1
            if got != told:
                wrong.append((op, x, y, f"told {told}, here {got}"))
    for row in json.loads((HERE / "a4_compared.json").read_bytes()):
        document = row["start"]
        if document["context"]["schedule"] != "no-external-interruption":
            count["left out: interrupted from outside"] += 1
            continue
        reached.document(document)
        grant = tuple(document["grant"][k] for k in "WC")
        meaning = Meaning(document, grant)
        found = judged(emitted(document), document, grant, meaning, reached.steps)
        reached.run("a4-pair", meaning)
        got = (grant[0] - meaning.work, grant[1] - meaning.construction, meaning.axis or shown(meaning.result))
        if found is None and got != ENDS.get(row["name"]):
            found = f"told {ENDS.get(row['name'])}, here {got}"
        count["equal" if found is None else "DIFFERENT"] += 1
        if found:
            wrong.append((row["name"], found))
    return count, wrong


# Parts of names that only E3 and E4 allow. Some would end a row or an array of C if they were printed as they are.
ODD = [",", "π", " ", "1", "};", "%d", "é"]


DECLARED = "\u00e9 m"  # a choice of the program's own
CHOICES = [(DECLARED, 3), ("option", 2), ("order", 3), ("truth", 2)]
WIDE = (45, 2 ** 32 - 1, 2 ** 64)  # in the pools of E4 alone. As the amount of a left shift the last two are never paid


def written(rng, profile, single):
    """A random program and its pool. `single`: one definition without a call, for the other printer of E1."""
    forms, edition = FORMS[profile], c.a2_subject.edition_name(profile)
    unary = profile in ("b13-pair", "a1-add-pair")
    names = {"d": 1} if single else {"d": 1, "f": 1 if unary else rng.randint(1, 3), "g": 1 if unary else 2}
    later = edition in c.a2_subject.LATER  # the document of E3
    label = (lambda x: x) if not later else (lambda x: rng.choice(["", *ODD]) + x)
    names = {label(name): arity for name, arity in names.items()}
    entry = next(iter(names))
    labels = {k: label(k) for k in ("v0", "v1", "v2", "v300", *(("t0", "t2") if edition != "E1" else ()), *(f"v{n}" for n in WIDE if edition == "E4"))}
    values = {labels["v0"]: 0, labels["v1"]: 1, labels["v2"]: 2, labels["v300"]: 300}
    if edition != "E1":
        values.update({labels["t0"]: ["tuple", []], labels["t2"]: ["tuple", [labels["v300"], labels["v1"]]]})
    if edition == "E4":
        values.update({labels[f"v{n}"]: n for n in WIDE})
    if later:
        values.update({label(f"c{k}"): ["case", choice, count, j, rng.choice(list(values))] for k, (choice, count, j) in
                       enumerate([(DECLARED, 3, 0), (DECLARED, 3, 2), ("option", 2, 1), ("order", 3, 1)])})
    usable = [op for op in forms if not (single and op in ("call", "let"))]
    inner = [op for op in usable if op not in LEAVES]
    definitions = {}

    def pattern(x, depth):
        """A pattern that ends in the variable x, or in nothing."""
        if depth == 0 or rng.random() < .4:
            return ["var", x]
        choice, count = rng.choice(CHOICES)
        return ["con", choice, rng.randrange(count), [pattern(x, depth - 1)] if rng.random() < .8 else []]

    heads = {}  # of the definitions by rules. The entry is none, and the last head of each has variables only
    for name, arity in names.items():
        if "case_of" in inner and name != entry and rng.random() < .5:
            heads[name] = [[pattern(label(f"x{j}"), depth) for j in range(arity)] for depth in [2] * rng.randint(0, 3) + [0]]
    for name, arity in names.items():
        free = [label(f"n{k}") for k in range(400)]
        rng.shuffle(free)
        parameters = [label(f"p{k}") for k in range(arity)]
        sites = {}

        def fitting(scope, depth, choice, count):
            occ = free.pop()
            sites[occ] = ["case", choice, rng.randrange(count), term(scope, depth - 1, False)]
            return occ

        def matching(scope, depth, pattern):
            """An argument that fits this pattern."""
            if pattern[0] == "var":
                return term(scope, depth - 1, False)
            occ = free.pop()
            sites[occ] = ["case", *pattern[1:3], matching(scope, depth, pattern[3][0]) if pattern[3] else free.pop()]
            if not pattern[3]:
                sites[sites[occ][3]] = ["tuple", []]
            return occ

        def term(scope, depth, last, plain=False):
            """last: in last place, also inside arms, where a call of itself is a jump. plain: an operand, which may be no analysis."""
            occ = free.pop()
            op = rng.choice(inner) if inner and depth > 0 and rng.random() < .8 else rng.choice(["local", "literal"])
            if last and "call" in inner and depth > 0 and rng.random() < .15:
                op = "self"
            if "case_of" in inner and depth > 0 and rng.random() < .25:
                op = "case_of"
            if op == "case_of" and plain:
                op = "case"
            below = lambda plain=False: term(scope, depth - 1, False, plain)
            if op == "local" and not scope:  # a head can have no variable
                op = "literal"
            if op == "local":
                item = [op, rng.choice(scope)]
            elif op == "literal":
                item = [op, rng.choice(list(values))]
            elif op == "let":
                first = below()
                item = [op, first, term([*scope, f"{name}.{occ}"], depth - 1, last, plain)]
            elif op == "case":
                choice, count = rng.choice(CHOICES)
                item = [op, choice, rng.randrange(count), below()]
            elif op == "case_of":
                choice, count = rng.choice(CHOICES)
                numbers = rng.sample(range(count), rng.randint(0, count))
                subject = below() if rng.random() < .3 else fitting(scope, depth, choice, count)  # a term drawn at random rarely gives a case of it
                bodies = [[j, term([*scope, f"{name}.{occ}.b{k}"], depth - 1, last)] for k, j in enumerate(numbers)]
                item = [op, subject, choice, bodies, term(scope, depth - 1, last) if len(numbers) < count or rng.random() < .3 else None]
            elif op in ("call", "self"):
                target = name if op == "self" else rng.choice(list(names))
                head = rng.choice(heads[target]) if target in heads and rng.random() < .7 else None  # arguments drawn at random rarely fit a tag
                item = ["call", target, [matching(scope, depth, x) for x in head] if head else [below() for _ in range(names[target])]]
            elif op == "tuple":
                item = [op, [below() for _ in range(rng.choice([0, 1, 2, 3 if edition == "E4" else 2, 3]))]]
            elif op == "get" and edition == "E4" and rng.random() < .5:  # a part of a division. An index drawn at random rarely fits
                pair, part = free.pop(), free.pop()
                sites[pair], sites[part] = ["prim", "divmod", [below(True), below(True)]], ["literal", labels[rng.choice(["v0", "v1"])]]
                item = [op, pair, part]
            else:
                c.require(op in OPERATORS, "no program with " + op)
                children = [below(True)] * 2 if later and op in SHARING and rng.random() < (.5 if edition == "E4" else .35) else [below(True) for _ in range(forms[op])]
                item = ["prim", op, children] if op in SHARING and (op == "compare" or edition != "E2") else [op, *children]
            sites[occ] = item
            return occ
        def rule(k, patterns):
            scope = [f"{name}.r{k}.{x}" for x in re.findall(r'\["var", "([^"]*)"\]', json.dumps(patterns, ensure_ascii=False))]
            return dict(patterns=patterns, body=term(scope, 2, True))
        if name in heads:
            body = dict(rules=[rule(k, patterns) for k, patterns in enumerate(heads[name])])
        else:
            body = dict(root=term([f"{name}.{p}" for p in parameters], 4 if name == entry else 2, True))
        order = list(sites)
        rng.shuffle(order)
        definitions[name] = dict(parameters=parameters, **body, sites={occ: sites[occ] for occ in order})
    order = list(definitions)
    rng.shuffle(order)
    return entry, {name: definitions[name] for name in order}, values, rng.choice(list(values))


def document(profile, entry, definitions, values, given):
    edition = c.a2_subject.edition_name(profile)
    data = dict(batch="PLAN", start="S", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=profile),
                export="b", program="P", schedule="no-external-interruption", scope="serial-root"), pool=values, admissions=dict(h=given), offered=["h"],
                grant=dict(W=0, C=0), declarations=[[DECLARED, 3]] if edition in c.a2_subject.LATER else {}, selection=[entry, "entry", 1], program=dict(entry=entry, definitions=definitions))
    if edition in c.a2_subject.LATER:
        data["builtin_pool"] = []
    if profile in ("b13-pair", "a1-add-pair"):
        data["reading"] = "metered"
    return data


def grants(rng, meaning, budget):
    """Up to the end or the 60th event, and cuts by one unit of work or construction at events drawn from the whole run."""
    paid = [tuple(b - e["before"][k] + e["request"][k] for k, b in enumerate(budget)) for e in meaning.events if not e["stop"]]
    if not paid:
        return [(0, 0)]
    w, k = paid[-1]
    found = [(w, k)]
    for x, y in rng.sample(paid, min(5, len(paid))):
        found.append((x - 1, k))
    grows = [(x, y) for (_, before), (x, y) in zip([(0, 0), *paid], paid) if y > before]
    for x, y in rng.sample(grows, min(3, len(grows))):
        found.append((w, y - 1))
    return list(dict.fromkeys(found))


BUDGET = (10 ** 9, 10 ** 9)
SHORT = (10 ** 5, 10 ** 5)  # for E4: no left shift longer than this is formed
BEFORE = [profile for profile in FORMS if profile != "a4-pair"]  # a4-pair has draws and counts of its own, so that those of the others stay


def first_events(data, limit, budget=BUDGET):
    """The run on a large grant, or its first events if it is longer."""
    class Short(Meaning):
        def pay(self, *arguments):
            if len(self.events) == limit:
                self.axis = "long"
                raise Cut
            return super().pay(*arguments)
    return Short(data, budget, limit + 1)


def randoms(reached, profiles=BEFORE, seed=SEED, budget=BUDGET):
    count, wrong = Counter(), []
    rng = random.Random(seed)
    for profile in profiles:
        alone = c.a2_subject.edition_name(profile) == "E1"
        for single in ((False, True) if alone else (False,)):
            for _ in range(10 * PROGRAMS if profile == "a4-pair" else PROGRAMS // 3 if FORMS[profile] is LEAVES else 2 * PROGRAMS if "case" in FORMS[profile] else PROGRAMS):
                data = document(profile, *written(rng, profile, single))
                source = read_plan(emitted(data))
                reached.document(data)
                for grant in grants(rng, first_events(data, 60, budget), budget):
                    meaning = Meaning(data, grant)
                    found = judged(source, data, grant, meaning, reached.steps)
                    reached.run(profile, meaning)
                    count["equal" if found is None else "DIFFERENT"] += 1
                    count["events"] += len(meaning.events)
                    count["ends: " + (meaning.axis or "result")] += 1
                    if found:
                        wrong.append((profile, grant, found))
    # 64 live frames, which no short run reaches. In the last program each of them has an open subject.
    for profile in [x for x in ("b3-pair", "a2-pair", "a3a-pair", "a3b-pair", "a4-pair") if x in profiles]:
        body = dict(r=["call", "g", ["x"]], x=["call", "d", ["y"]], y=["local", "d.p"])
        if "case_of" in FORMS[profile]:
            body = dict(r=["case_of", "x", "option", [], "z"], x=["call", "d", ["y"]], y=["local", "d.p"], z=["local", "d.p"])
        data = document(profile, "d", dict(d=dict(parameters=["p"], root="r", sites=body), g=dict(parameters=["q"], root="z", sites=dict(z=["local", "g.q"]))),
                        dict(v=7), "v")
        meaning = Meaning(data, (9999, 9999))
        found = judged(emitted(data), data, (9999, 9999), meaning, reached.steps)
        reached.document(data)
        reached.run(profile, meaning)
        assert len(meaning.subjects) == (c.DEPTH if "case_of" in FORMS[profile] else 0)
        count["equal" if found is None and meaning.axis == GUARD else "DIFFERENT"] += 1
        count["ends: " + str(meaning.axis)] += 1
        if found:
            wrong.append((profile, "deep", found))
    return count, wrong


def randoms_e4(reached):
    return randoms(reached, ["a4-pair"], SEED + 16, SHORT)  # the first seed found whose programs reach all that E4 allows


# Planted faults.

def small(profile):
    """d(p) = f(sub(let a = p in a, two), p) or without f's second argument, with f(q, r) = q, and g like f. In E4 with shl for sub."""
    e1, unary = c.a2_subject.edition_name(profile) == "E1", profile in ("b13-pair", "a1-add-pair")
    e3, op = c.a2_subject.edition_name(profile) in c.a2_subject.LATER, "shl" if profile == "a4-pair" else "sub"
    sites = dict(r=["call", "f", ["s"] if unary else ["s", "p2"]], s=["prim", op, ["l", "k"]] if e1 or e3 else ["sub", "l", "k"], k=["literal", "two"],
                 **(dict(l=["local", "d.p"]) if e3 else dict(l=["let", "v", "a"], v=["local", "d.p"], a=["local", "d.l"])),
                 **({} if unary else dict(p2=["local", "d.p"])))
    one = lambda name, read: dict(parameters=["q"] if unary else ["q", "r"], root="t", sites=dict(t=["literal", "two"] if read is None else ["local", f"{name}.{read}"]))
    return document(profile, "d", dict(d=dict(parameters=["p"], root="r", sites=sites), f=one("f", "q"), g=one("g", None)), dict(two=2, seven=7), "seven")


def change(occ, **members):
    def planted(definitions, nodes):
        i = next(i for i, n in enumerate(nodes) if (n.definition, n.occ) == (0, occ))
        return definitions, tuple(replace(n, **{k: v(n) for k, v in members.items()}) if j == i else n for j, n in enumerate(nodes))
    return planted


def exchanged(definitions, nodes):
    """The two operands of s in each other's place, sound in itself: the graph of sub(k, l)."""
    other = small(exchanged.profile)
    pair = other["program"]["definitions"]["d"]["sites"]["s"]
    pair = pair[2] if pair[0] == "prim" else pair
    pair[-2:] = pair[-1], pair[-2]
    return c._resolve.right(c.read(other), None)[:2]


def renamed(definitions, nodes):
    return tuple(replace(d, name={"f": "g", "g": "f"}.get(d.name, d.name)) for d in definitions), nodes


TREES = {
    "add for sub": (change("s", op=lambda n: "add"), "Source operation"),
    "two operands exchanged": (exchanged, "Source children"),
    "two operands exchanged in the row only": (change("s", args=lambda n: n.args[::-1]), "Source children"),
    "another literal": (change("k", literal=lambda n: "seven"), "Source literal, callee or choice"),
    "another callee": (change("r", callee=lambda n: 3 - n.callee), "Source literal, callee or choice"),
    "two definitions with each other's name": (renamed, "Source definitions"),
}
TREES_E4 = {"shr for shl": (change("s", op=lambda n: "shr"), "Source operation"), **{name: row for name, row in TREES.items() if name != "add for sub"}}


def trees():
    """A wrong graph comes out of Name. The emitter refuses it. Without that check the plan runs and differs, unless a later check of
    the emitter, which knows only the graph, refuses the graph as unsound."""
    rows = []
    right, check = c._resolve, arms.check_source
    for profile in ("a1-add-pair", "a2-pair", "a3a-pair", "a4-pair"):
        data = small(profile)
        meaning = Meaning(data, (500, 50))
        assert meaning.axis is None and judged(emitted(data), data, (500, 50), meaning) is None, profile
        for name, (planted, refusal) in (TREES_E4 if profile == "a4-pair" else TREES).items():
            exchanged.profile = profile
            faulty = []

            def wrong(written, trace):
                found = right(written, trace)
                changed = planted(*found[:2])
                assert changed != found[:2], name
                faulty.append(name)
                return (*changed, c.dependencies(*changed))
            wrong.right = right
            c._resolve = wrong
            try:
                try:
                    emitted(data)
                    said = "PRINTED"
                except ValueError as e:
                    said = str(e)
                arms.check_source = lambda *_: None
                try:
                    without = judged(emitted(data), data, (500, 50), meaning) or "NOTHING"
                except ValueError as e:
                    without = "refused: " + str(e)
            finally:
                c._resolve, arms.check_source = right, check
            assert len(faulty) == 2 and said == refusal and without != "NOTHING", (profile, name, said, without)
            rows.append(f"{profile}, {name}: {said} | without the check: {without[:90]}")
    # The printer for a single tree of E1 has a Name and a comparison of its own: sub(p, two).
    data = document("a1-add-pair", "d", dict(d=dict(parameters=["p"], root="s", sites=dict(s=["prim", "sub", ["l", "k"]], l=["local", "d.p"], k=["literal", "two"]))),
                    dict(two=2, seven=7), "seven")
    meaning, right_tree, check_tree = Meaning(data, (500, 50)), a1_emit.resolve, a1_emit.check_source
    assert judged(emitted(data), data, (500, 50), meaning) is None
    for name, planted in {"add for sub": lambda l, k, s: [l, k, ("s", "add", *s[2:])], "two operands exchanged": lambda l, k, s: [k, l, s],
                          "another literal": lambda l, k, s: [l, (*k[:2], "seven", k[3]), s]}.items():
        a1_emit.resolve = lambda parsed: (*right_tree(parsed)[:2], planted(*right_tree(parsed)[2]))
        try:
            try:
                emitted(data)
                said = "PRINTED"
            except ValueError as e:
                said = str(e)
            a1_emit.check_source = lambda *_: None
            without = judged(emitted(data), data, (500, 50), meaning) or "NOTHING"
        finally:
            a1_emit.resolve, a1_emit.check_source = right_tree, check_tree
        assert said == "Source tree" and without != "NOTHING", (name, said, without)
        rows.append(f"a single tree of E1, {name}: {said} | without the check: {without[:90]}")
    # The tag of a case, in the graph that Name makes. E2 has a case only in an image that reports.
    data = small("a2-pair")
    data["program"]["definitions"]["f"]["sites"] = dict(t=["case", "truth", 1, "u"], u=["local", "f.q"])
    graph = right(c.read(data), None)[:2]
    check(c.read(data), *graph)
    for name, choice in {"another choice": ("option", 1), "another number": ("truth", 0), "no choice": ()}.items():
        nodes = tuple(replace(n, choice=choice) if n.op == "case" else n for n in graph[1])
        try:
            check(c.read(data), graph[0], nodes)
            raise AssertionError(name)
        except ValueError as e:
            assert str(e) == "Source literal, callee or choice", e
            rows.append(f"a case with {name}: {e}")
    return rows


def with_body(plan, name, body):
    return plan[0], {**plan[1], name: body}, plan[2]


def dropped(plan, body, at, rng):
    return with_body(plan, body, plan[1][body][:at] + plan[1][body][at + 1:])


def swapped(plan, body, at, rng):
    code = plan[1][body]
    return with_body(plan, body, [*code[:at], code[at + 1], code[at], *code[at + 2:]]) if at + 1 < len(code) else None


def late(plan, body, at, rng):
    """A release after the payment that follows it, where neither uses the other's cell. Only the cells can show it."""
    return swapped(plan, body, at, rng) if plan[1][body][at][0] == "release" and plan[1][body][at + 1][1][:1] == ("step",) else None


def member(name, values, ops=None):
    """Another value in one column of a row."""
    def plant(plan, i, rng):
        if ops and plan[0][i].op not in ops:
            return None
        new = plan[0][i]._replace(**{name: rng.choice(values(plan[0], plan[0][i]))})
        return [*plan[0][:i], new, *plan[0][i + 1:]], *plan[1:]
    plant.ops = ops
    return plant


STEPS = {"a step left out": dropped, "two steps exchanged": swapped, "a release one step late": late}
ROWS = {"another operation": member("op", lambda rows, row: sorted({x.op for x in rows[1:]})),
        "another literal": member("literal", lambda rows, row: sorted(x.literal for x in rows if x.literal is not None), {"literal"}),
        "another binder": member("binding", lambda rows, row: range(4), {"local", "let"}),
        "another cell": member("cell", lambda rows, row: range(8)),
        "children reversed": member("children", lambda rows, row: [row.children[::-1]]),
        "another choice or number": member("tag", lambda rows, row: [(x, j) for x, n in CHOICES for j in ([row.tag[1]] if row.op == "analysis" else range(n))], {"case", "analysis"}),
        "arms in another order": member("arms", lambda rows, row: [row.arms[1:] + row.arms[:1]], {"analysis"}),
        "the arms' variables in another cell": member("arms", lambda rows, row: [tuple((x[0], cell) for x in row.arms) for cell in range(8)], {"analysis"}),
        "heads in another order": member("heads", lambda rows, row: [row.heads[row.tag[0]:] + row.heads[:row.tag[0]]], {"rules"}),
        "a head's place asks for something else": member("heads", lambda rows, row: [row.heads[:k] + ((tags, x[1], x[2]),) + row.heads[k + 1:] for k, x in enumerate(row.heads)
                                                                                     for tags in (((DECLARED, 0),), ((DECLARED, 2),), ()) if tags != x[0]], {"rules"}),
        "a head's variable in another cell": member("heads", lambda rows, row: [row.heads[:k] + ((x[0], cell, x[2]),) + row.heads[k + 1:] for k, x in enumerate(row.heads) for cell in range(8)], {"rules"}),
        "a counter of its own": lambda plan, i, rng: ([*plan[0][:i], plan[0][i]._replace(first=i), *plan[0][i + 1:]], *plan[1:])}


def texts(profiles=("b3-pair", "a1-add-pair", "a2-pair", "a3a-pair", "a3b-pair"), seed=SEED + 1, budget=BUDGET, programs=250):
    """Faults in the printed plan itself, only in steps and rows that the healthy runs of this program reach. Who sees them? Some
    change nothing: two releases exchanged, a step left out that does nothing in these runs, a cell renumbered with nobody in the way."""
    rng, seen, quiet = random.Random(seed), {name: Counter() for name in (*STEPS, *ROWS)}, Counter()
    for k in range(programs):  # after the first hundred, faults in the heads alone
        profile = profiles[k % len(profiles)] if k < 100 else "a3b-pair"
        data = document(profile, *written(rng, profile, False))
        if k >= 100 and not any("rules" in d for d in data["program"]["definitions"].values()):
            continue
        plan = read_plan(emitted(data))
        runs = [(grant, Meaning(data, grant)) for grant in grants(rng, first_events(data, 40, budget), budget)]
        walked = set().union(*(Plan(plan, data, grant).walked for grant, _ in runs))
        rows, steps = sorted(x for x in walked if type(x) is int and x), sorted((x for x in walked if type(x) is tuple), key=str)
        for name, plant in (*STEPS.items(), *ROWS.items()) if k < 100 else [x for x in ROWS.items() if getattr(x[1], "ops", None) == {"rules"}]:
            for _ in range(8 if plant is late else 4):
                if name in STEPS:
                    body, at = rng.choice(steps)
                    wrong, what = plant(plan, body, at, rng), plan[1][body][at:at + (1 if plant is dropped else 2)]
                else:
                    fit = [i for i in rows if (plan[0][i].first != i if name == "a counter of its own" else not plant.ops or plan[0][i].op in plant.ops)]
                    at = rng.choice(fit) if fit else 0
                    wrong, what = plant(plan, at, rng) if at else None, [plan[0][at].op]
                if wrong is None or wrong == plan:
                    continue
                kinds = set()
                for grant, meaning in runs:
                    try:
                        kinds.add((judged(wrong, data, grant, meaning) or "nothing").split(":")[0])
                    except (LookupError, ValueError, TypeError):  # this plan can't even be walked
                        kinds.add("fault")
                by = next(x for x in ("fault", "record", "cells", "nothing") if x in kinds)
                seen[name][by] += 1
                if by == "nothing":
                    quiet[name, " ".join(x if type(x) is str else x[1][0] if x[0] == "do" else x[0] for x in what)] += 1
    return seen, quiet


# The counts of a full run. A change of the programs, of the emitter's refusals or of what a fault meets changes them.
SEEN = {
    "frozen": {"equal": 400, "left out: interrupted from outside": 1, "left out: longer than 20,000 bytes": 12,
        "left out: more than 1,000 events": 1, "left out: no frozen run": 135},
    "examples": {"equal": 173, "only reports": 2, "refused by its image": 2,
        "refused: a definition by rules that may not match not supported yet": 3},
    "kept": {"equal": 60, "left out: interrupted from outside": 27, "prices equal": 82},
    "random": {"ends: construction": 1698, "ends: result": 962, "ends: stack guard": 4, "ends: work": 5854,
        "equal": 8518, "events": 153436},
    "random-e4": {"ends: construction": 2070, "ends: result": 773, "ends: stack guard": 1, "ends: work": 4683, "equal": 7527, "events": 111613},
    "a step left out": {"cells": 16, "fault": 297, "nothing": 67, "record": 20},
    "two steps exchanged": {"cells": 30, "fault": 149, "nothing": 194, "record": 11},
    "a release one step late": {"cells": 35},
    "another operation": {"fault": 271, "nothing": 1, "record": 69},
    "another literal": {"cells": 135, "fault": 10, "nothing": 1, "record": 59},
    "another binder": {"cells": 21, "fault": 164, "nothing": 7, "record": 12},
    "another cell": {"fault": 282, "nothing": 74},
    "children reversed": {"fault": 57},
    "another choice or number": {"cells": 33, "nothing": 2, "record": 23},
    "arms in another order": {"nothing": 1, "record": 17},
    "the arms' variables in another cell": {"fault": 15, "nothing": 7},
    "heads in another order": {"cells": 4, "fault": 12, "record": 28},
    "a head's place asks for something else": {"cells": 4, "fault": 13, "nothing": 29, "record": 14},
    "a head's variable in another cell": {"fault": 31, "nothing": 18},
    "a counter of its own": {"record": 36},
    "E4: a step left out": {"cells": 2, "fault": 329, "nothing": 54, "record": 15},
    "E4: two steps exchanged": {"cells": 30, "fault": 174, "nothing": 166, "record": 10},
    "E4: a release one step late": {"cells": 68},
    "E4: another operation": {"fault": 278, "nothing": 2, "record": 70},
    "E4: another literal": {"cells": 68, "fault": 109, "nothing": 4, "record": 74},
    "E4: another binder": {"cells": 12, "fault": 207, "nothing": 5, "record": 15},
    "E4: another cell": {"fault": 324, "nothing": 44, "record": 1},
    "E4: children reversed": {"fault": 101},
    "E4: another choice or number": {"cells": 51, "fault": 92, "nothing": 19, "record": 95},
    "E4: arms in another order": {"fault": 14, "nothing": 24, "record": 47},
    "E4: the arms' variables in another cell": {"fault": 73, "nothing": 54},
    "E4: heads in another order": {"fault": 4},
    "E4: a head's place asks for something else": {"cells": 2, "fault": 14, "nothing": 6, "record": 2},
    "E4: a head's variable in another cell": {"fault": 15, "nothing": 6},
    "E4: a counter of its own": {"record": 236},
    "programs": 2612,
}
# The edition refuses an analysis as an operand (S3 B14).
NEVER = [f"case_of as child {k} of {op}" for op, k in (("sub", 1), ("sub", 2), ("add", 1), ("add", 2), ("get", 1), ("get", 2), ("length", 1), ("compare", 1), ("compare", 2),
                                                          *((op, k) for op in OF_E4 for k in (1, 2)))]


def main(parts):
    assert {profile: set(forms) for profile, forms in FORMS.items()} == {profile: set(rows) - {arms.RULES} for profile, rows in c.A1_ROWS.items()}, \
        "the emitter has another table of forms: add the new ones here"
    reached, failed = Reached(), False
    for name, part in {"frozen": frozen, "examples": examples, "kept": kept, "random": randoms, "random-e4": randoms_e4}.items():
        if parts and name not in parts:
            continue
        began = time.perf_counter()
        count, wrong = part(reached)
        print(f"{name}: {dict(sorted(count.items()))} {time.perf_counter() - began:.1f} s")
        for row in wrong[:10]:
            print("  DIFFERENT", row)
        failed |= bool(wrong) or SEEN.get(name) != dict(count)
    if not parts or "trees" in parts:
        for row in trees():
            print("tree:", row)
    if not parts or "texts" in parts:
        began = time.perf_counter()
        for edition, (seen, quiet) in {"": texts(), "E4: ": texts(["a4-pair"], SEED + 3, SHORT, 100)}.items():
            for name, row in seen.items():
                print(f"text: {edition}{name}: {dict(sorted(row.items()))}")
                failed |= SEEN.get(edition + name) != dict(row)
            print("  nobody sees:", "; ".join(f"{name}, {what} ({n})" for (name, what), n in sorted(quiet.items())))
        print(f"texts {time.perf_counter() - began:.1f} s")
    if not parts:
        lines = never(reached)
        print(f"{len(reached.programs)} distinct programs. Never reached: {len(lines)}")
        for line in lines:
            print("  never:", line)
        failed |= lines != NEVER or len(reached.programs) != SEEN.get("programs")
    print("plan runs:", "FAILED, or other counts than SEEN and NEVER" if failed else "pass")
    return failed


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
