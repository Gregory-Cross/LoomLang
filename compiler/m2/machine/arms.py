"""A-3b, bodies with arms: what the lowering and its checks need where the paths of one body part and meet.

An analysis `case s of a.j(x) => e, ..., else => e'` is one node with op "analysis". Its arguments are the subject and
then its paths in written order: the arms, and the else if there is one. `binders` has one cell for each arm. The number
of a path is its place in this list, never the alternative j. One more path is always there and is not written: a
subject of another choice, or one that is no case, gives none, and the selection itself puts it into the join's cell.
So a value can always come back from an analysis, also when every written path jumps.

The join is the point where the paths meet again. Each analysis has one join cell: the last form of every path writes
there, through lets and inner analyses. A frame has the parameters, then the variables of lets and arms, then the
temporaries. A stop drops each group from the last cell to the first, and that must be the reverse of the order in which
it was filled (A1 O9, S3 B07).

Only one path runs, so all paths of an analysis use the same cells. Each of them starts at one number in both groups, and
what follows the analysis starts after the largest. The paths' temporaries start where the subject's did, since the
subject is gone before a path runs. The variable of an arm is there before the subject goes, but in the other group. The
join cell comes after the temporaries of the subject and of every path: it is written while a path's last operands are
still there, or the subject, when the selection itself gives none.

In the lowered code an analysis is `enter`, the subject, `select`, then for each path `arm` with its number and the
path's own steps, then `join`. The steps between two of these marks belong to one path only. An analysis without a path,
of a choice without alternatives, has no `arm` and no `join`."""

import re

if __package__:
    from .a1_emit import require
else:
    from a1_emit import require


WRITTEN = "case_of"
OP = "analysis"
# These forms hand on the value of a later argument: a let that of its body, an analysis that of the path taken.
CARRIERS = {"let", OP}
PRIMITIVES = {"add", "sub", "compare", "get", "length"}


# The written form ["case_of", subject, choice, [[j, body], ...], else or null].

def written(program):
    """Is there an analysis anywhere, also in a definition that nothing calls? The reader judges any other shape."""
    definitions = program.get("definitions") if isinstance(program, dict) else None
    for definition in definitions.values() if isinstance(definitions, dict) else ():
        sites = definition.get("sites") if isinstance(definition, dict) else None
        for item in sites.values() if isinstance(sites, dict) else ():
            if isinstance(item, list) and item[:1] == [WRITTEN]:
                return True
    return False


def written_children(item):
    require(len(item) == 5 and isinstance(item[3], (list, tuple))
            and all(isinstance(arm, (list, tuple)) and len(arm) == 2 for arm in item[3]), "Name analysis form")
    return (item[1], *(body for _, body in item[3]), *(() if item[4] is None else (item[4],)))


def binder_name(site, k):
    return f"{site}.b{k}"


def visits(occ, item):
    """The order in which Name visits an analysis. The binder of an arm is in scope in that arm only."""
    subject, *paths = written_children(item)
    yield subject, occ, 1, "enter"
    for k, body in enumerate(paths):
        bound = k < len(item[3])
        if bound:
            yield occ, None, k, "arm"
        yield body, occ, k + 2, "enter"
        if bound:
            yield occ, None, k, "end arm"


# The graph against the source.

def said(item):
    """What a site says of itself: its operation, its children in written order, and its literal, its callee and its choice."""
    form, *rest = item
    literal, callee, choice = None, None, ()
    if form == WRITTEN:
        subject, name, listed, otherwise = rest
        choice = (name,)
        form, children = OP, [subject, *(body for _, body in listed)] + ([] if otherwise is None else [otherwise])
    elif form == "local":
        children = ()
    elif form == "literal":
        (literal,), children = rest, ()
    elif form == "prim":
        form, children = rest
    elif form == "call":
        callee, children = rest
    elif form == "case":
        *choice, child = rest
        children = (child,)
    elif form == "tuple":
        children, = rest
    else:
        require(form in {"let", "add", "sub", "get", "length"}, "Source form")
        children = rest
    return form, children, (literal, callee, tuple(choice))


def check_source(written, definitions, nodes):
    """Does the graph have the program that is written? The later checks compare the code with the graph alone.

    Read here from the written form itself, not through what Name uses: the names of the definitions and parameters, each
    site's operation, children, literal, callee and choice, the arms' numbers and binders, and for each `local` the cell and
    the site of the name it reads. The rules of choices aren't in the graph: those are choices.py's. Cells may be numbered
    freely, as long as no two names share one where both are in scope."""
    require([(d.name, d.parameters) for d in definitions]
            == [(w.name, tuple(f"{w.name}.{formal}" for formal in w.parameters)) for w in written], "Source definitions")
    for f, (source, definition) in enumerate(zip(written, definitions)):
        at = {nodes[i].occ: i for i in definition.sites}
        require(len(at) == len(definition.sites) and at.keys() == source.sites.keys() and at[source.root] == definition.root
                and all(nodes[i].definition == f for i in at.values()), "Source sites")
        for occ, item in source.sites.items():
            i, node = at[occ], nodes[at[occ]]
            require((node.op == OP) == (item[0] == WRITTEN), "Source analysis")
            listed = ()
            if item[0] == WRITTEN:
                _, subject, _, listed, otherwise = item
                paths = [subject, *(body for _, body in listed)] + ([] if otherwise is None else [otherwise])
                require(node.args == tuple(at[site] for site in paths), "Source order of the paths")
                require(len(node.binders) == len(listed), "Source binder for each arm")
            require(node.alternatives == tuple(j for j, _ in listed), "Source alternatives")
            operation, children, names = said(item)
            require(node.op == operation, "Source operation")
            require(node.args == tuple(at[site] for site in children), "Source children")
            callee = None if node.callee is None else written[node.callee].name
            require((node.literal, callee, node.choice) == names, "Source literal, callee or choice")
        check_names(source, at, nodes)


def check_names(source, at, nodes):
    """Walk the written body with the names in scope. Each has a cell that no other name in scope has, and the site that binds it."""
    named = {f"{source.name}.{formal}": (cell, 0) for cell, formal in enumerate(source.parameters)}
    used = set(range(len(source.parameters)))
    walk = [("site", source.root, None)]
    while walk:
        action, what, place = walk.pop()
        if action == "leave":
            used.remove(named.pop(what)[0])
            continue
        if action == "bind":
            require(what not in named and place[0] not in used, "Source cells of the names")
            named[what] = place
            used.add(place[0])
            continue
        item, node = source.sites[what], nodes[at[what]]
        if item[0] == "local":
            require((node.binding, node.binder_site) == named.get(item[1]), "Source name that is read")
        name = f"{source.name}.{what}"
        bound = {"let": [(name, node.binding)], WRITTEN: [(f"{name}.b{k}", cell) for k, cell in enumerate(node.binders)]}.get(item[0], [])
        for k, child in reversed(tuple(enumerate(said(item)[1]))):
            if 0 < k <= len(bound):  # the first child is the let's value or the subject
                variable, cell = bound[k - 1]
                walk.extend((("leave", variable, None), ("site", child, None), ("bind", variable, (cell, at[what]))))
            else:
                walk.append(("site", child, None))


# Positions in the resolved tree.

def carried(nodes, i):
    """Is the value of site i the value of its parent? Then both have one cell, and i is in tail position if the parent is."""
    parent = nodes[i].parent
    return bool(parent) and nodes[parent].op in CARRIERS and nodes[i].position >= 2


def tail_calls(f, definition, nodes):
    """The self tail calls of definition f: at the root, and from there in a let's body and in every path of an analysis."""
    found = set()
    pending = [definition.root]
    while pending:
        i = pending.pop()
        if nodes[i].op in CARRIERS:
            pending.extend(nodes[i].args[1:])
        elif nodes[i].op == "call" and nodes[i].callee == f:
            found.add(i)
    return frozenset(found)


def gone(nodes, again):
    """The sites that never give a value: each self tail call, and each let around it up to its arm or the root."""
    result = set(again)
    for i in again:
        while carried(nodes, i) and nodes[nodes[i].parent].op == "let":
            i = nodes[i].parent
            result.add(i)
    return result


def leaving(nodes, i):
    """The binders on the path to a site in tail position, inner first: those of lets and those of arms."""
    cells = []
    while nodes[i].parent:
        parent = nodes[nodes[i].parent]
        if parent.op == "let":
            cells.append(parent.binding)
        elif nodes[i].position - 2 < len(parent.binders):
            cells.append(parent.binders[nodes[i].position - 2])
        i = nodes[i].parent
    return cells


def arm_read(nodes, i):
    """Which arm's variable does the read i take? The arms of one analysis can share a cell, so only the place of the read tells: it is the
    arm around it. None: the read is in no arm of the analysis that it names, or that arm has another cell. Of a let the answer is 0."""
    site, inside = nodes[nodes[i].binder_site], i
    if site.op != OP:
        return 0
    while nodes[inside].parent and nodes[inside].parent != nodes[i].binder_site:
        inside = nodes[inside].parent
    k = nodes[inside].position - 2
    return k if nodes[inside].parent and 0 <= k < len(site.binders) and site.binders[k] == nodes[i].binding else None


def after(nodes, i):
    """The mark that ends the path whose last form is site i, or None if no path of an analysis ends there."""
    while carried(nodes, i):
        k = nodes[i].position - 1
        i = nodes[i].parent
        if nodes[i].op == OP:
            return ("arm", k) if k < len(nodes[i].args) - 1 else ("join", i)
    return None


# Lower.

def steps(nodes, i, silent):
    """The lowering of one analysis. `visit` stands for the steps of an argument. A path that jumps has released its binder."""
    subject, *paths = nodes[i].args
    code = [("enter", i), ("visit", subject), ("select", i)]
    for k, body in enumerate(paths):
        code.extend((("arm", k), ("visit", body)))
        if k < len(nodes[i].binders) and body not in silent:
            code.append(("release", nodes[i].binders[k]))
    if paths:
        code.append(("join", i))
    return code


def owed(nodes, i):
    """What must follow at once when argument i of an analysis has its value. The last entry comes first."""
    parent = nodes[nodes[i].parent]
    k = nodes[i].position - 2
    if k < 0:
        return [("select", nodes[i].parent)]
    return [after(nodes, i), *([("release", parent.binders[k])] if k < len(parent.binders) else [])]


class Paths:
    """The analyses whose paths are being walked, inner last. Each keeps the state in which its paths part.

    A state is the set of full cells with the stack of open argument sets and subjects. Every path starts in the same
    one, and a path that does not jump must end in it with one more full cell, the join's. The path that is not written
    ends so by the selection itself. Since the states are equal, one walk of what follows the join is a walk for all.

    `names` tells for each cell of a variable which one was put there last: the site that binds it, and which arm. Only a full
    cell counts, so an entry may stay when its variable goes."""

    def __init__(self, nodes):
        self.nodes = nodes
        self.open = []
        self.names = {}

    def part(self, i, live, sets):
        """After the selection. Returns the state after an analysis that has no written path."""
        if len(self.nodes[i].args) > 1:
            self.open.append([i, frozenset(live), tuple(sets), 0])  # and the number of paths so far
            return None
        return live | {self.nodes[i].destination}

    def outside(self, cell):
        """Was this binder full when the paths of the innermost analysis parted? Then its own scope goes on after the join."""
        return bool(self.open) and cell in self.open[-1][1]

    def meet(self, action, operand, live, sets, jumped):
        """At `arm` and `join`: the path before the mark ends, and the next path or the common one starts."""
        require(bool(self.open), "Lower path outside an analysis")
        i, parted, before, k = self.open[-1]
        self.open[-1][3] += 1
        node = self.nodes[i]
        joined = parted | {node.destination}
        require((action, operand) == (("arm", k) if k < len(node.args) - 1 else ("join", i)), "Lower order of the paths")
        require(not k or jumped or (live == joined and tuple(sets) == before), "Lower paths meet in different states")
        sets[:] = before
        if action == "join":
            self.open.pop()
            return set(joined)
        if operand < len(node.binders):
            require(node.binders[operand] not in parted, "Lower occupied binder")
            self.names[node.binders[operand]] = i, operand
            return {*parted, node.binders[operand]}
        return set(parted)


# Form.

def places(definition, nodes):
    """The cell of each site and those of its variables, and how many cells there are. Worked out from the tree alone, by sizes: what a site
    needs in the two groups comes up from its children, and where it starts comes down from its parent."""
    sizes, starts, cells, variables = {}, {}, {}, {}
    for i in definition.sites:
        node, below = nodes[i], [sizes[a] for a in nodes[i].args]
        if node.op == OP:
            (bound, held), *paths = below
            bound += max(((k < len(node.binders)) + path[0] for k, path in enumerate(paths)), default=0)
            held = max([held, *(path[1] for path in paths)])
        else:
            bound, held = sum(b for b, _ in below) + (node.op == "let"), sum(h for _, h in below)
        sizes[i] = bound, held + (not carried(nodes, i))
    first = len(definition.parameters)
    starts[definition.root] = first, first + sizes[definition.root][0]
    for i in reversed(definition.sites):
        node, (bound, held) = nodes[i], starts[i]
        cells[i] = cells[node.parent] if carried(nodes, i) else held + sizes[i][1] - 1
        if node.op == OP:
            subject, *paths = node.args
            starts[subject] = bound, held
            bound += sizes[subject][0]
            for k, path in enumerate(paths):
                starts[path] = bound + (k < len(node.binders)), held
            variables[i] = (bound,) * len(node.binders)
            continue
        for k, a in enumerate(node.args):
            if node.op == "let" and k:
                variables[i] = bound,
                bound += 1
            starts[a] = bound, held
            bound, held = bound + sizes[a][0], held + sizes[a][1]
    return cells, variables, first + sum(sizes[definition.root])


def check_cells(nodes, i):
    """Every path of analysis i writes the join's cell."""
    node = nodes[i]
    paths = len(node.args) - 1
    require(len(node.binders) <= paths <= len(node.binders) + 1, "Form analysis paths")
    require(all(nodes[a].destination == node.destination for a in node.args[1:]), "Form join cell")


def scope(nodes, i):
    """The site in which the variable that i reads is in scope, or 0 if its binder and its cell don't fit."""
    node = nodes[nodes[i].binder_site]
    if node.op == "let":
        return node.args[1] if node.binding == nodes[i].binding else 0
    k = arm_read(nodes, i) if node.op == OP else None
    return 0 if k is None else node.args[k + 1]


def last_step(nodes, i):
    """The last step of a site that gives a value: the operands of `add` and `sub` go from the last to the first."""
    node = nodes[i]
    if node.op == "let":
        return "release", node.binding
    if node.op == OP:
        return "join" if len(node.args) > 1 else "select", i
    if node.op == "call":
        return "pass", i
    return ("release", nodes[node.args[0]].destination) if node.args else ("step", i)


def check_endings(nodes, again, silent, code, releases, finish):
    """Every path starts at its analysis and ends in its own way, and the common ending stands after the last join.

    A path with a self tail call releases the binders on its way and the formals, jumps, and is over. Any other path of
    an analysis ends with the last step of its value, and then with the release of its binder, if it has one."""
    walked = []
    jumps = []
    for at, (action, i) in enumerate(code):
        if action == "select":
            if len(nodes[i].args) > 1:
                walked.append([i, 0])
        elif action in ("arm", "join"):
            require(bool(walked), "Form path outside an analysis")
            analysis, k = walked[-1]  # and the number of its paths so far
            node = nodes[analysis]
            require((action, i) == (("arm", k) if k < len(node.args) - 1 else ("join", analysis)), "Form order of the paths")
            walked[-1][1] += 1
            if not k:
                require(code[at - 1] == ("select", analysis), "Form path without its selection")
            elif node.args[k] in silent:
                require(code[at - 1][0] == "jump", "Form path without its jump")
            else:
                ending = (last_step(nodes, node.args[k]), *(("release", cell) for cell in node.binders[k - 1:k]))
                require(code[at - len(ending):at] == ending, "Form path without its ending")
            if action == "join":
                walked.pop()
        elif action == "tail":
            mark = after(nodes, i)
            ending = (*(("release", cell) for cell in leaving(nodes, i)), *releases, ("jump", i),
                      *(finish if mark is None else (mark,)))
            require(code[at + 1:at + 1 + len(ending)] == ending, "Form jump and its releases")
            jumps.append(i)
    require(not walked, "Form analysis without its join")
    require(len(jumps) == len(again) and set(jumps) == again, "Form jumps")


def screened(definitions, nodes):
    """An analysis that is an operand of a primitive, also at the end of lets, in a definition that calls reach from the entry, or None.
    The edition runs no such program, since the operand could be a none that no event paid for (S3 B14)."""
    reached, waiting = set(), [0]
    while waiting:
        f = waiting.pop()
        if f in reached:
            continue
        reached.add(f)
        for i in definitions[f].sites:
            if nodes[i].op == "call":
                waiting.append(nodes[i].callee)
            elif nodes[i].op in PRIMITIVES:
                for operand in nodes[i].args:
                    while nodes[operand].op == "let":
                        operand = nodes[operand].args[1]
                    if nodes[operand].op == OP:
                        return operand
    return None


# Print. `b` is the number of the path taken. One variable serves every analysis of a body: a chain of `else if` reads
# it before any step of a path can set it again. Separate `if` statements would not do.

TEXT = {"enter": "if(!a1_enter(r,&f,{0})) goto stop;", "select": "b=a1_select(r,&f,{0}); if(b<0) goto stop;",
        "arm": "}} else if(b=={0}) {{", "join": "}}"}
FIRST_ARM = "if(b==0) {"
_DECIMAL = "(0|[1-9][0-9]*)"
_FORMS = {"enter": re.compile(rf"if\(!a1_enter\(r,&f,{_DECIMAL}\)\) goto stop;"),
          "select": re.compile(rf"b=a1_select\(r,&f,{_DECIMAL}\); if\(b<0\) goto stop;"),
          "arm": re.compile(rf"\}} else if\(b=={_DECIMAL}\) \{{")}


def opening(definition, nodes):
    return ("int b;",) if any(nodes[i].op == OP for i in definition.sites) else ()


def text(action, i):
    return FIRST_ARM if (action, i) == ("arm", 0) else TEXT[action].format(i)


_TABLE = re.compile(r"static const arm arms_(\d+)\[\]=\{(\{[^{}]+\}(?:,\{[^{}]+\})*)\};")


def table(i, node, names):
    """The arms of analysis i for the runtime. `names`: those of the variables, as C prints them. C reads a plain number as signed."""
    return "static const arm arms_%d[]={%s};" % (i, ",".join(
        "{%d%s,%d,%s}" % (j, "u" * (j >= 1 << 63), cell, name) for j, cell, name in zip(node.alternatives, node.binders, names)))


def read_table(line):
    """The site of a printed table and its rows, or None if the line is no such table."""
    found = _TABLE.fullmatch(line)
    return found and (int(found[1]), [(int(j.removesuffix("u")), int(cell), name) for j, cell, name in
                                      (row.split(",") for row in found[2][1:-1].split("},{"))])


class Text:
    """Reads the lines of analyses back. A closing brace is a join while an analysis is open, and otherwise not ours."""

    def __init__(self):
        self.selected = 0
        self.open = []

    def read(self, line):
        """The step that this line prints, or None if it is no line of an analysis."""
        if line == FIRST_ARM:
            require(self.selected, "Print path without a selection")
            self.open.append(self.selected)
            self.selected = 0
            return "arm", 0
        if line == "}" and self.open:
            return "join", self.open.pop()
        for action, pattern in _FORMS.items():
            if item := pattern.fullmatch(line):
                i = int(item[1])
                if action == "arm":
                    require(self.open and i, "Print path outside an analysis")
                elif action == "select":
                    self.selected = i
                return action, i
        return None
