"""A second writer of the C text of a program: first its plan, from ../machine/LAYOUT.md, then the text, line for line.

It takes programs of editions 3 and 4 that the emitter accepts and that run, and imports nothing from ../machine. It was
made after the emitter and with it at hand. So equal texts mean: the emitter did what the page says. Texts that differ
mean: look, for either side can be right. A rule that the page itself has wrong shows only when a compiled program runs
beside the evaluator.

L1 to L17 are the rules of that page. A line without a rule follows the emitter alone: names, spaces and the order of
the parts of the text. The digest of the program is given by the caller, since ../machine has two makers of it that are
compared with each other."""
from dataclasses import dataclass, field
import re

BUILT_IN = [("option", 2), ("order", 3), ("truth", 2)]
EDITIONS = {"a3a-pair": 3, "a3b-pair": 3, "a4-pair": 4}
RULES = "rules."
PRIMITIVES = {"prim", "get", "length"}


@dataclass(eq=False)
class Site:
    """One site of a definition's tree. A site that is written at two places has two of these (L2)."""
    name: str
    item: list
    definition: int
    parent: "Site | None" = None
    position: int = 0
    operands: list = field(default_factory=list)
    row: int = 0
    giver: "Site | None" = None  # the outermost site whose value is this one's: it alone has a temporary (L10)
    temporary: int = 0
    cell: int = 0
    # For a let one list with its cell, for a choice a list of cells for each path.
    variables: list = field(default_factory=list)
    # Of rules: for each rule and parameter the tags, the cell and the variable's name.
    heads: list = field(default_factory=list)
    # Of a read: the site that binds the variable, or None for a parameter, and the cell.
    source: "tuple | None" = None

    @property
    def form(self):
        return self.item[0]

    @property
    def paths(self):
        """The operands of which only one is evaluated."""
        return {"case_of": self.operands[1:], RULES: self.operands}.get(self.form, [])


# The plan

class Plan:
    def __init__(self, start, depth):
        program = start["program"]
        self.profile = start["context"]["descriptors"]["profile"]
        self.edition = EDITIONS[self.profile]
        self.definitions = program["definitions"]
        # L1
        self.names = [program["entry"], *sorted(set(self.definitions) - {program["entry"]})]
        self.number = {name: f for f, name in enumerate(self.names)}
        self.parameters = [self.definitions[name]["parameters"] for name in self.names]
        # L4
        declared = start["declarations"]
        self.declared = [tuple(pair) for pair in (declared.items() if isinstance(declared, dict) else declared)]
        self.choices = BUILT_IN + sorted(self.declared, key=lambda pair: pair[0].encode("utf-8"))
        self.choice = {name: i for i, (name, _) in enumerate(self.choices)}
        self.rows = [None]  # row 0 is `entry` (L3)
        self.trees = [Tree(self, f) for f in range(len(self.names))]
        self.calls = [site for site in self.rows[1:] if site.form == "call"]
        self.first, self.written = self.copies_and_literals()
        self.sort_calls()
        self.groups = self.find_groups()
        self.tables = self.find_tables(depth)
        self.order = self.find_order()

    def callee(self, call):
        return self.number[call.item[1]]

    def copies_and_literals(self):
        """L3: for each row that of the site's first copy. L4: the rows of the literals in the order of the document."""
        known = {(0, None): 0}
        first = [0] + [known.setdefault((site.definition, site.name), site.row) for site in self.rows[1:]]
        written = [known[self.number[name], occ] for name, definition in self.definitions.items()
                   for occ, item in definition["sites"].items() if item[0] == "literal"]
        return first, written

    def sort_calls(self):
        """L5 and L6: which calls jump, which are handed over, and is the entry printed twice?"""
        last = [call for call in self.calls if call.giver is self.trees[call.definition].root]
        self.jumps = {call for call in last if self.callee(call) == call.definition}
        self.entry_twice = any(self.callee(call) == 0 and call not in self.jumps for call in self.calls)
        self.handed = {call for call in last if self.edition == 4 and call not in self.jumps
                       and (call.definition or self.entry_twice)}
        self.handing = {call.definition for call in self.handed}

    def kind(self, call, is_root):
        if call in self.jumps:
            return "jump"
        return "hand" if call in self.handed and not is_root else "wait"

    def find_groups(self):
        """L7: for each group its ways, as pairs of the call's row and the callee, and the places of its array."""
        joined = {}
        for call in self.handed:
            one, other = (joined.get(f, {f}) for f in (call.definition, self.callee(call)))
            members = one | other
            joined.update((f, members) for f in members)
        self.group = {f: min(members) for f, members in joined.items()}
        groups = {}
        for call in self.calls:
            callee = self.callee(call)
            if callee in joined and call not in self.jumps and (call in self.handed or callee in self.handing):
                ways, places = groups.get(self.group[callee], ([], 0))
                ways = [*ways, (call.row, callee)]
                groups[self.group[callee]] = ways, max(places, len(call.operands))
        return groups

    def function(self, callee):
        """L7: whom a waiting call calls."""
        return f"group_{self.group[callee]}" if callee in self.handing else f"definition_{callee}"

    def find_tables(self, depth):
        """L15: the places of the tables for tickets, argument sets, positions and subjects."""
        count = range(len(self.names))
        needs = [(tree.cells, *nesting(tree.root)) for tree in self.trees]
        waiting = lambda f, is_root: {self.callee(call) for call in self.calls
                                      if call.definition == f and self.kind(call, is_root) == "wait"}
        behind = [waiting(f, False) for f in count]
        frame = [self.successors(f) for f in count]  # the definitions that can come to have the frame of this one
        most = lambda best, callees: max((best[g] for f in callees for g in frame[f]), default=0)
        tables = []
        for own in zip(*needs):
            best = [0] * len(own)  # over chains of no frame, then of one more each time
            for _ in range(depth - 1):
                longer = [own[f] + most(best, behind[f]) for f in count]
                if longer == best:
                    break
                best = longer
            tables.append(own[0] + most(best, waiting(0, True)))
        return [tables[0] + 1, *tables[1:]]

    def successors(self, f):
        found, waiting = {f}, [f]
        while waiting:
            g = waiting.pop()
            new = {self.callee(call) for call in self.handed if call.definition == g} - found
            found |= new
            waiting += new
        return found

    def find_order(self):
        """L17: the bodies in the order of the text."""
        left = [{self.callee(call) for call in self.calls if call.definition == f} for f in range(len(self.names))]
        callers = [[g for g, callees in enumerate(left) if f in callees] for f in range(len(left))]
        order, unprinted, pile = [], set(range(len(left))), [f for f, callees in enumerate(left) if not callees]
        while unprinted:
            f = pile.pop() if pile else max(unprinted)
            unprinted.remove(f)
            order.append(f)
            for g in callers[f]:
                left[g].remove(f)
                if not left[g] and g in unprinted:
                    pile.append(g)
        return order

    def screened(self):
        """E4/EDITION.md, E4-d, "The screen covers" and "Live": an analysis that is a live operand of a primitive, or
        None. Which one, if there are several, follows the emitter alone."""
        reached, waiting = set(), [0]
        while waiting:
            f = waiting.pop()
            if f in reached:
                continue
            reached.add(f)
            for site in self.live(self.trees[f]):
                if site.form == "call":
                    waiting.append(self.callee(site))
                for operand in site.operands if site.form in PRIMITIVES else ():
                    while operand.form == "let":
                        operand = operand.operands[1]
                    if operand.form == "case_of":
                        return f"{self.names[f]}.{operand.name}"
        return None

    def live(self, tree):
        root = tree.root
        if root.form != RULES:
            return tree.sites
        always = [all(name and not tags for tags, _, name in head) for head in root.heads]
        waiting = root.operands[:always.index(True) + 1] if True in always else list(root.operands)
        found = []
        while waiting:
            found.append(waiting.pop())
            waiting += found[-1].operands
        return found


def nesting(site):
    """L14: the sets, positions and subjects that this site needs."""
    below = [nesting(operand) for operand in site.operands] or [(0, 0, 0)]
    sets, positions = max(need[0] for need in below), max(need[1] for need in below)
    if site.form == "call":
        sets, positions = sets + 1, positions + len(site.operands)
    return sets, positions, max(need[2] + (site.form == "case_of" and k == 0) for k, need in enumerate(below))


class Tree:
    """The sites of one definition with their rows (L3) and cells (L8 to L10)."""

    def __init__(self, plan, number):
        self.plan, self.number, self.name = plan, number, plan.names[number]
        self.definition = plan.definitions[self.name]
        self.variables = self.temporaries = 0  # how many of each are taken at this point of the walk
        self.shown = {}  # for each cell of a variable, the names of those that are in it
        self.sites = []
        scope = {f"{self.name}.{name}": (None, cell) for cell, name in enumerate(self.definition["parameters"])}
        self.root = self.walk(self.definition.get("root", RULES), None, None, 0, scope)
        start = len(self.definition["parameters"]) + len(self.shown)  # L8
        for site in self.sites:
            site.cell = start + site.giver.temporary
        self.cells = 1 + max(site.cell for site in self.sites)

    def walk(self, name, giver, parent, position, scope):
        """Go through the tree in the order of evaluation. It numbers rows (L3), variables (L9) and temporaries (L10).
        `giver`: the site that has the cell for this one's value, or None if that is this site."""
        item = [RULES] if name == RULES else self.definition["sites"][name]
        site = Site(name, item, self.number, parent, position)
        site.giver = giver or site
        getattr(self, {"let": "let", "case_of": "analysis", RULES: "rules"}.get(site.form, "plain"))(site, scope)
        if giver is None:  # L10
            site.temporary = self.temporaries
            self.temporaries += 1
        site.row = len(self.plan.rows)
        self.plan.rows.append(site)
        self.sites.append(site)
        return site

    def operand(self, site, name, scope, gives=False):
        site.operands.append(self.walk(name, site.giver if gives else None, site, len(site.operands) + 1, scope))

    def variable(self, name):
        """L9: the next cell."""
        cell = len(self.definition["parameters"]) + self.variables
        self.variables += 1
        self.shown.setdefault(cell, []).append(name)
        return cell

    def plain(self, site, scope):
        form, *rest = site.item
        if form == "local":
            site.source = scope[rest[0]]
        names = {"local": [], "literal": [], "tuple": rest[0], "case": rest[2:]}.get(form, rest)
        for name in rest[1] if form in ("prim", "call") else names:
            self.operand(site, name, scope)

    def let(self, site, scope):
        _, value, body = site.item
        self.operand(site, value, scope)
        name = f"{self.name}.{site.name}"
        site.variables = [[self.variable(name)]]
        self.operand(site, body, {**scope, name: (site, site.variables[0][0])}, gives=True)

    def analysis(self, site, scope):
        _, subject, _, arms, otherwise = site.item
        temporaries = self.temporaries
        self.operand(site, subject, scope)
        paths = [([f"{self.name}.{site.name}.b{k}"], body) for k, (_, body) in enumerate(arms)]
        paths += [] if otherwise is None else [([], otherwise)]
        self.choice(site, temporaries, paths, scope)

    def rules(self, site, scope):
        heads = [[self.pattern(pattern, f"{self.name}.r{r}") for pattern in rule["patterns"]]
                 for r, rule in enumerate(self.definition["rules"])]
        paths = [([name for _, name in head if name], rule["body"])
                 for head, rule in zip(heads, self.definition["rules"])]
        self.choice(site, 0, paths, {})
        for head, cells in zip(heads, site.variables):
            cells = iter(cells)
            site.heads.append([(tags, next(cells) if name else 0, name) for tags, name in head])

    def pattern(self, pattern, rule):
        tags = []
        while pattern[0] == "con":
            _, choice, alternative, below = pattern
            tags.append((self.plan.choice[choice], alternative))
            if not below:
                return tags, None
            pattern = below[0]
        return tags, f"{rule}.{pattern[1]}"

    def choice(self, site, temporaries, paths, scope):
        """L9 and L10: every path begins at one place, and what follows begins after the largest that one has used."""
        variables, most, highest = self.variables, self.variables, self.temporaries
        for names, body in paths:
            self.variables, self.temporaries = variables, temporaries
            cells = [self.variable(name) for name in names]
            site.variables.append(cells)
            inside = {name: (site, cell) for name, cell in zip(names, cells)}
            self.operand(site, body, {**scope, **inside}, gives=True)
            most, highest = max(most, self.variables), max(highest, self.temporaries)
        self.variables, self.temporaries = most, highest

    def cell_names(self, is_root):
        """L11"""
        prefix = "" if is_root else self.name + "."
        names = ["root"] if is_root else [f"{self.name}.{name}" for name in self.definition["parameters"]]
        for cell, shown in sorted(self.shown.items()):
            names.append(shown[0] if len(shown) == 1 else f"{self.name}.cell.{cell}")
        return names + [f"{prefix}t{k + 1}" for k in range(self.cells - len(names))]


# The text

def quoted(text, keep=r"A-Za-z0-9_. -"):
    if text is None:
        return "NULL"
    octal = lambda sign: "".join(f"\\{byte:03o}" for byte in sign[0].encode("utf-8"))
    return '"' + re.sub(f"[^{keep}]", octal, text) + '"'


def braces(values):
    return "{" + ",".join(map(str, values)) + "}"


def unsigned(number):
    """C reads a plain number as signed."""
    return f"{number}u" if number >= 1 << 63 else str(number)


def write(start, subject, depth):
    """The C text of this program for at most `depth` frames. `subject`: the digest of the program."""
    plan = Plan(start, depth)
    lines = ['#include "a1.h"', *table_lines(plan), *array_lines(plan), "static const node nodes[]={"]
    entry = [quoted("entry"), quoted(plan.names[0] + ".entry"), "NULL", "ENTRY", 0, 0, 0, 0, quoted(plan.names[0])]
    lines.append(braces([*entry, "NULL", 0, 0, 0, "NULL", "NULL", 0, 0, 0, "NULL", "NULL"]) + ",")
    lines += [braces(row_columns(plan, site)) + "," for site in plan.rows[1:]]
    lines += ["};", image_line(plan, subject), "const image *a1_image(void) { return &program; }",
              "A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {",
              "volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })"]
    lines += [f"static bool definition_{f}(run *,activation *,size_t,cell *);"
              for f in range(len(plan.names)) if f or plan.entry_twice]
    for number, (ways, places) in sorted(plan.groups.items()):
        lines += driver_lines(number, ways, places)
    for f in plan.order:
        if f == 0 and plan.entry_twice:  # L6
            lines += Body(plan, f, False).lines
        lines += Body(plan, f, f == 0).lines
    lines += ["m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }", *message_lines(plan)]
    return ("\n".join(lines) + "\n").encode("utf-8")


def table_lines(plan):
    """L15"""
    tickets, sets, positions, subjects = plan.tables
    return [f"ticket loom_a1_tickets[{tickets}]={{0}};",
            f"uint64_t loom_a1_visits[{len(plan.rows)}]={{0}};",
            "cell loom_a1_projection={0};",
            *([f"argument_set loom_a1_sets[{sets}]={{0}};"] if sets else []),
            *([f"producer loom_a1_positions[{positions}]={{0}};"] if sets else []),
            *([f"open_subject loom_a1_subjects[{subjects}]={{0}};"] if subjects else [])]


def array_lines(plan):
    lines = [f"static const char *const formals_{f}[]="
             + braces(quoted(f"{plan.names[f]}.{name}") for name in plan.parameters[f]) + ";"
             for f in sorted({plan.callee(call) for call in plan.calls})]
    for site in plan.rows[1:]:
        if site.operands:
            lines.append(f"static const size_t args_{site.row}[]={braces(o.row for o in site.operands)};")
        if site.form == "case_of" and site.item[3]:
            name = f"{plan.names[site.definition]}.{site.name}"
            arms = [braces([unsigned(alternative), cells[0], quoted(f"{name}.b{k}")])
                    for k, ((alternative, _), cells) in enumerate(zip(site.item[3], site.variables))]
            lines.append(f"static const arm arms_{site.row}[]={braces(arms)};")
        if site.form == RULES:
            lines += head_lines(site)
    pair = lambda name, count: braces([quoted(name), quoted(str(count))])
    choices = lambda pairs: braces([*(pair(*p) for p in pairs), "{NULL,NULL}"])
    lines += [f"static const size_t written[]={braces([*plan.written, 0])};",
              f"static const m1_choice declared[]={choices(plan.declared)};",
              f"static const m1_choice choices[]={choices(plan.choices)};",
              "static const char *const spoiled[]={NULL};"]
    if plan.first != list(range(len(plan.rows))):  # L3
        lines.append(f"static const size_t first[]={braces(plan.first)};")
    if ruled(plan):
        lines.append(f"static const size_t ruled[]={braces(ruled(plan))};")
    return lines


def ruled(plan):
    return [tree.root.row for tree in plan.trees if tree.root.form == RULES]


def head_lines(site):
    tags, places = [], []
    for head in site.heads:
        for asked, cell, name in head:
            places.append(braces([f"tags_{site.row}+{len(tags)}", len(asked), cell, quoted(name)]))
            tags += [braces(map(unsigned, tag)) for tag in asked]
    places.append(braces([f"tags_{site.row}+{len(tags)}", 0, 0, "NULL"]))
    return [f"static const struct case_tag tags_{site.row}[]={braces([*tags, '{0,0}'])};",
            f"static const pattern heads_{site.row}[]={braces(places)};"]


def row_columns(plan, site):
    """The members of `node` in ../runtime/a1.h, in their order."""
    form, item, owner = site.form, site.item, plan.names[site.definition]
    call, arms = form == "call", form == "case_of" and bool(item[3])
    operation = item[1] if form == "prim" else {"case_of": "analysis", RULES: "rules"}.get(form, form)
    binder, binding = site.source or (None, site.variables[0][0] if form == "let" else 0)
    return [quoted(site.name), quoted(f"{owner}.{site.name}"), quoted(item[1] if form == "literal" else None),
            operation.upper(),
            0, 0, site.parent.row if site.parent else 0, site.position,
            quoted(owner), quoted(item[1] if call else None),
            len(site.operands), binding, site.cell,
            f"args_{site.row}" if site.operands else "NULL", f"formals_{plan.callee(site)}" if call else "NULL",
            binder.row if binder else 0, *map(unsigned, tag_columns(plan, site)),
            f"arms_{site.row}" if arms else "NULL", f"heads_{site.row}" if form == RULES else "NULL"]


def tag_columns(plan, site):
    if site.form == "case":
        return plan.choice[site.item[1]], site.item[2]
    if site.form == "case_of":
        return plan.choice[site.item[2]], len(site.item[3])
    if site.form == RULES:
        return len(plan.parameters[site.definition]), len(site.operands)
    return 0, 0


def image_line(plan, subject):
    """The members of `image` in ../runtime/a1.h, in their order."""
    tickets, sets, positions, subjects = plan.tables
    screened, rules = plan.screened(), ruled(plan)
    return "static const image program=" + braces([
        quoted(subject), quoted(plan.profile, keep="\0"), quoted(plan.names[0]),
        quoted(f"{plan.names[0]}.{plan.parameters[0][0]}"),
        "nodes", len(plan.rows), tickets, "loom_a1_tickets", "loom_a1_visits", "&loom_a1_projection",
        "loom_a1_sets" if sets else "NULL", "loom_a1_positions" if sets else "NULL", sets, positions,
        "written", len(plan.written), 0, plan.edition,
        "declared", len(plan.declared), "choices", len(plan.choices), "spoiled", 0, "{NULL,NULL}",
        "first" if plan.first != list(range(len(plan.rows))) else "NULL",
        "loom_a1_subjects" if subjects else "NULL", subjects,
        quoted(screened and "analysis as a live primitive operand at " + screened),
        "ruled" if rules else "NULL", len(rules)]) + ";"


def driver_lines(number, ways, places):
    """L7"""
    calls = [f"if(call=={row}) {{ if(!definition_{f}(r,caller,{row},pass)) return false; }}" for row, f in ways]
    return [f"static __attribute__((noinline,unused)) bool group_{number}"
            "(run *r,activation *caller,size_t call,cell *given) {",
            f"cell pass[{places}];", f"a1_carry(r,call,given,pass,{places});", "do {",
            calls[0], *("else " + call for call in calls[1:]),
            "else return a1_lost(r);", "} while((call=r->handed));", "return true; }"]


class Body:
    """One function: `root`, or the definition as any call finds it. The order of its steps is L13."""

    def __init__(self, plan, number, is_root):
        self.plan, self.tree, self.is_root = plan, plan.trees[number], is_root
        self.parameters = range(len(plan.parameters[number]))
        self.failed = "M1_INVALID" if is_root else "false"
        self.spare = any(site.paths or site.form == "case_of" for site in self.tree.sites)  # L12
        self.lines = []
        self.open(number)
        if self.visit(self.tree.root, []):
            self.step("move" if is_root else "return", self.tree.root.cell)
            self.release(reversed(self.parameters))
            if is_root:
                self.lines += ["if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; "
                               "return M1_INVALID; }",
                               "if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;"]
            self.lines.append("return M1_DONE;" if is_root else "return true;")
        self.close()

    def step(self, name, number):
        self.lines.append(f"if(!a1_{name}(r,&f,{number})) goto stop;")

    def release(self, cells):
        self.lines += [f"if(!a1_release(r,&f,{cell},false)) return {self.failed};" for cell in cells]

    def open(self, number):
        frame = f"cell frame[{self.tree.cells}]={{0}};"
        if self.is_root:
            self.lines += ["static __attribute__((noinline)) m1_status root(run *r) {",
                           frame + " activation f={.cells=frame};"]
        else:
            self.lines += [f"static __attribute__((noinline,unused)) bool definition_{number}"
                           "(run *r,activation *caller,size_t call,cell *pass) {", frame,
                           "activation f={.cells=frame,.number=r->activation,"
                           ".origin={call,r->im->visits[call],r->prefix},"
                           ".caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};"]
            self.lines += [] if self.parameters else ["(void)pass;"]
        self.lines += ["int b;"] if self.spare else []
        if self.is_root:
            self.step("step", 0)
        else:
            self.lines += [f"if(!a1_receive(r,&f,{cell},pass+{cell})) return false;" for cell in self.parameters]
            self.lines.append("a1_close(r,&f);")
        if any(call.definition == number for call in self.plan.jumps):
            self.lines.append("body:")

    def close(self):
        self.lines += ["stop:", f"if(r->fault) return {self.failed};",
                       f"for(size_t i={self.tree.cells};i-->0;) "
                       f"if(!a1_release(r,&f,i,true)) return {self.failed};",
                       "a1_abandon(r,&f);"]
        if self.is_root:
            self.lines += ["if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) "
                           "return M1_INVALID; return M1_INCOMPLETE; }", "return a1_project(r)?M1_DONE:M1_INCOMPLETE;"]
        else:
            self.lines.append("return false;")
        self.lines.append("}")

    def visit(self, site, held):
        """The steps of this site. `held`: the variables that a jump from here must release, the inner first.
        Is there a value afterwards? There is none where every path has jumped or was handed over."""
        if site.form == "let":
            value, body = site.operands
            self.visit(value, held)
            self.step("bind", site.row)
            cells = site.variables[0]
            given = self.visit(body, cells + held)
            self.release(cells if given else [])
            return given
        if site.form in ("case_of", RULES):
            return self.visit_choice(site, held)
        kind = self.plan.kind(site, self.is_root) if site.form == "call" else None
        if kind:
            self.step("open", site.row)
        for operand in site.operands:
            self.visit(operand, held)
        if kind in ("jump", "hand"):
            self.leave(site, kind, held)
            return False
        self.step("step", site.row)
        if kind:
            self.call(site)
        else:
            self.release(operand.cell for operand in reversed(site.operands))
        return True

    def visit_choice(self, site, held):
        if site.form == "case_of":
            self.step("enter", site.row)
            self.visit(site.operands[0], held)
        name = "match" if site.form == RULES else "select"
        self.lines.append(f"b=a1_{name}(r,&f,{site.row}); if(b<0) goto stop;")
        given = site.form == "case_of"  # the selection itself can give a none
        for k, (path, cells) in enumerate(zip(site.paths, site.variables)):
            self.lines.append(f"}} else if(b=={k}) {{" if k else "if(b==0) {")
            if self.visit(path, cells[::-1] + held):
                self.release(reversed(cells))
                given = True
        self.lines += ["}"] if site.paths else []
        return given

    def leave(self, site, kind, held):
        """A jump, or a call that is handed over."""
        self.step("tail", site.row)
        self.release([*held, *reversed(self.parameters)])
        if kind == "jump":
            self.step("jump", site.row)
            self.lines.append("goto body;")
        else:
            self.lines += [f"if(!a1_hand(r,&f,{site.row},pass)) goto stop;", "return true;"]

    def call(self, site):
        """A call that waits: L7 and L12."""
        cells = [f"frame[{operand.cell}]" for operand in site.operands]
        empty = f"pass[{len(cells)}]" if self.spare else "(cell){0}"
        self.lines += [f"{{ cell pass[{len(cells) + self.spare}]={braces(cells + ['{NULL,0,0}'] * self.spare)};",
                       *(f"{cell}={empty};" for cell in cells),
                       "A1_GUARD(stack_call,fill();)",
                       f"if(!{self.plan.function(self.plan.callee(site))}(r,&f,{site.row},pass)) goto stop; }}"]


def message_lines(plan):
    """What a fault calls a cell (L11)."""
    empty = lambda name: f"return read?{quoted('empty read source ' + name)}:{quoted('empty ' + name)};"
    full = lambda name: f"return {quoted('full destination ' + name)};"
    each = lambda f, is_root, say: [f"if(i=={cell}) {say(name)}"
                                    for cell, name in enumerate(plan.trees[f].cell_names(is_root))]
    calls = {}
    for call in plan.calls:
        calls.setdefault(plan.callee(call), []).append(call.row)

    def by_call(say):
        for f, rows in calls.items():
            yield from (f"case {row}:" for row in rows)
            yield from each(f, False, say)
            yield "break;"
    return ["const char *a1_empty(size_t i,bool read) {", *each(0, True, empty), empty("projection") + " }",
            "const char *a1_full(size_t i) {", *each(0, True, full), full("projection") + " }",
            "const char *a1_cell_name(size_t call,size_t i,bool read) {", "if(i==SIZE_MAX) return a1_empty(i,read);",
            "switch(call) {", *by_call(empty), "} return a1_empty(i,read); }",
            "const char *a1_cell_full(size_t call,size_t i) {", "if(i==SIZE_MAX) return a1_full(i);",
            "switch(call) {", *by_call(full), "} return a1_full(i); }"]
