"""A-3b, bodies with arms: what the lowering and its checks need where the paths of one body part and meet.

An analysis `case s of a.j(x) => e, ..., else => e'` is one node with op "analysis". Its arguments are the subject and
then its paths in written order: the arms, and the else if there is one. `binders` has one cell for each arm. The number
of a path is its place in this list, never the alternative j. One more path is always there and is not written: a
subject of another choice, or one that is no case, gives none, and the selection itself puts it into the join's cell.
So a value can always come back from an analysis, also when every written path jumps.

A definition by rules has the same shape, without a subject. Its root is one node with op "rules", which no site names, and its
arguments are the bodies in written order. The variables of a head are the binders of its path, in the order of the parameters.
The search puts all of them there at once. No path is unwritten here, so if every body jumps, no value comes back.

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
of a choice without alternatives, has no `arm` and no `join`. A definition by rules has `match` in place of the first three."""

from dataclasses import dataclass
import re

if __package__:
    from .a1_emit import require
else:
    from a1_emit import require


WRITTEN = "case_of"
OP = "analysis"
RULES = "rules"
SEARCH = "rules."  # the occurrence of that node. No site can have this name, since a name has no dot
PARTING = {OP: "select", RULES: "match"}  # the forms with paths, and the step after which they part
# These forms hand on the value of a later argument: a let that of its body, the others that of the path taken.
CARRIERS = {"let", OP, RULES}
PRIMITIVES = {"add", "sub", "compare", "get", "length", "mul", "divmod", "shl", "shr", "and", "or", "xor"}  # the last seven in E4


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


@dataclass(frozen=True)
class Position:
    """One parameter's place in a head: the tags that it asks for from outside to inside, and the variable at the end with its cell."""
    tags: tuple  # (number of the choice, alternative)
    choices: tuple  # their names, for the program's record only
    variable: str | None  # None: the last payload must be the empty tuple
    cell: int = 0


def first(op):
    """How many arguments of a form come before its paths, or before the let's body."""
    return 0 if op == RULES else 1


def paths(node):
    return node.args[first(node.op):]


def bound(node, k):
    """The cells of the variables of path k, in the order in which they are filled."""
    if node.op == RULES:
        return tuple(place.cell for place in node.heads[k] if place.variable is not None)
    return node.binders[k:k + 1]


def variables_of(node):
    return (node.binding,) if node.op == "let" else tuple(cell for k in range(len(paths(node))) for cell in bound(node, k)) if node.op in PARTING else ()


def variable_name(definition, r, x):
    """Rule 0's variable b0 has the spelling of the first arm's variable at a site r0. So no check may go by a variable's name alone."""
    return f"{definition}.r{r}.{x}"


def spelling(definition, nodes, i):
    """The written name of the variable that the read i takes, which must be in scope there."""
    site, k = nodes[nodes[i].binder_site], arm_read(nodes, i)
    if site.op == RULES:
        return variable_name(definition, k, next(place.variable for place in site.heads[k] if place.cell == nodes[i].binding))
    return definition + "." + site.occ if site.op == "let" else binder_name(definition + "." + site.occ, k)


def path_names(definition, occ, item, k):
    """The names of the variables that path k has in scope, in the order of their cells."""
    if item[0] == RULES:
        return [variable_name(definition, k, place.variable) for place in item[2][k] if place.variable is not None]
    return [binder_name(definition + "." + occ, k)] if k < len(item[3]) else []


def written_children(item):
    if item[0] == RULES:
        return item[1]
    require(len(item) == 5 and isinstance(item[3], (list, tuple))
            and all(isinstance(arm, (list, tuple)) and len(arm) == 2 for arm in item[3]), "Name analysis form")
    return (item[1], *(body for _, body in item[3]), *(() if item[4] is None else (item[4],)))


def binder_name(site, k):
    return f"{site}.b{k}"


def visits(occ, item):
    """The order in which Name visits an analysis or the rules. The variables of a path are in scope in that path only."""
    children = written_children(item)
    before = first(RULES if item[0] == RULES else OP)
    if before:
        yield children[0], occ, 1, "enter"
    for k, body in enumerate(children[before:]):
        yield occ, None, k, "arm"
        yield body, occ, before + k + 1, "enter"
        yield occ, None, k, "end arm"


# The graph against the source.

def said(item):
    """What a site says of itself: its operation, its children in written order, and its literal, its callee and its choice."""
    form, *rest = item
    literal, callee, choice = None, None, ()
    if form == RULES:
        children = rest[0]
    elif form == WRITTEN:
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


def written_line(pattern):
    """What a pattern asks for: (choice, alternative) from outside to inside, and its variable or None."""
    asked = []
    while pattern[0] == "con":
        _, choice, j, below = pattern
        asked.append((choice, j))
        if not below:
            return asked, None
        pattern, = below
    return asked, pattern[1]


def check_rules(source, node, at):
    """The heads and the bodies in the order in which they are written. `source.rules` is the document's own list."""
    require(node.op == RULES and node.args == tuple(at[rule["body"]] for rule in source.rules), "Source bodies of the rules")
    require([[([(name, j) for name, (_, j) in zip(place.choices, place.tags)], place.variable) for place in head] for head in node.heads]
            == [[written_line(pattern) for pattern in rule["patterns"]] for rule in source.rules], "Source heads")
    require(all(len(place.choices) == len(place.tags) for head in node.heads for place in head)
            and node.tag == (len(source.parameters), len(source.rules)), "Source heads")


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
        require((source.rules is None) == (nodes[definition.root].op != RULES), "Source rules")
        for occ, item in source.sites.items():
            i, node = at[occ], nodes[at[occ]]
            if occ == SEARCH:
                check_rules(source, node, at)
                continue
            require((node.op == OP) == (item[0] == WRITTEN) and not node.heads, "Source analysis")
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
    """Walk the written body with the names in scope. Each has a cell that no other name in scope has, and the site that binds it. Two binders in
    scope can have one spelling. Then no read may use it. The body of a rule sees no parameter, but their cells are full."""
    named = {} if source.rules is not None else {f"{source.name}.{formal}": [(cell, 0)] for cell, formal in enumerate(source.parameters)}
    used = set(range(len(source.parameters)))
    walk = [("site", source.root, None)]
    while walk:
        action, what, place = walk.pop()
        if action == "leave":
            used.remove(named[what].pop()[0])
            continue
        if action == "bind":
            require(place[0] not in used, "Source cells of the names")
            named.setdefault(what, []).append(place)
            used.add(place[0])
            continue
        item, node = source.sites[what], nodes[at[what]]
        if item[0] == "local":
            require([(node.binding, node.binder_site)] == named.get(item[1]), "Source name that is read")
        name = f"{source.name}.{what}"
        if item[0] == RULES:  # for each child, the names that are in scope in it alone
            groups = [[(f"{source.name}.r{r}.{place.variable}", place.cell) for place in head if place.variable is not None] for r, head in enumerate(node.heads)]
        else:  # the first child is the let's value or the subject
            groups = [[], *({"let": [[(name, node.binding)]], WRITTEN: [[(f"{name}.b{k}", cell)] for k, cell in enumerate(node.binders)]}.get(item[0], []))]
        for k, child in reversed(tuple(enumerate(said(item)[1]))):
            group = groups[k] if k < len(groups) else []
            walk.extend((*(("leave", variable, None) for variable, _ in group), ("site", child, None),
                         *(("bind", variable, (cell, at[what])) for variable, cell in reversed(group))))


# Positions in the resolved tree.

def carried(nodes, i):
    """Is the value of site i the value of its parent? Then both have one cell, and i is in tail position if the parent is."""
    parent = nodes[i].parent
    return bool(parent) and nodes[parent].op in CARRIERS and nodes[i].position > first(nodes[parent].op)


def tail_calls(f, definition, nodes):
    """The self tail calls of definition f: at the root, and from there in a let's body and in every path of an analysis or of the rules."""
    found = set()
    pending = [definition.root]
    while pending:
        i = pending.pop()
        if nodes[i].op in CARRIERS:
            pending.extend(paths(nodes[i]))
        elif nodes[i].op == "call" and nodes[i].callee == f:
            found.add(i)
    return frozenset(found)


def last_calls(f, definition, nodes):
    """The calls of other definitions in the same places as the self tail calls. In E4 such a call is handed over: definition f gives up all that
    it holds, returns, and its group's driver calls the next definition. The entry, printed as `root`, never hands over: it runs once."""
    found = set()
    pending = [definition.root]
    while pending:
        i = pending.pop()
        if nodes[i].op in CARRIERS:
            pending.extend(paths(nodes[i]))
        elif nodes[i].op == "call" and nodes[i].callee != f:
            found.add(i)
    return frozenset(found)


@dataclass(frozen=True)
class Group:
    """Definitions that hand calls to each other, in either direction and through others. Its driver is printed as group_N."""
    number: int  # the smallest of them
    members: tuple
    ways: tuple  # (site, callee) in the order of the sites: the calls that are handed over and those that the driver is called for
    room: int  # how many arguments the widest of these calls has


def groups(definitions, nodes, called):
    """For each definition that hands a call over or gets one, its group. `called`: does a call open a frame for the entry, so that it is printed as an
    ordinary definition too? A definition that hands over none and gets one keeps its direct calls, so not every member is in `drivers`."""
    given = [last_calls(f, d, nodes) if f or called else frozenset() for f, d in enumerate(definitions)]
    group = list(range(len(definitions)))

    def find(f):
        while group[f] != f:
            f = group[f]
        return f
    for f, sites in enumerate(given):
        for i in sites:
            low, high = sorted((find(f), find(nodes[i].callee)))
            group[high] = low
    joined = {}
    for f in range(len(definitions)):
        if given[f] or any(nodes[i].callee == f for sites in given for i in sites):
            joined.setdefault(find(f), []).append(f)
    own = {i for f, d in enumerate(definitions) for i in tail_calls(f, d, nodes)}
    handed = frozenset().union(*given)
    result = {}
    for number, members in joined.items():
        ways = tuple((i, node.callee) for i, node in enumerate(nodes) if node.op == "call" and node.callee in members and i not in own and (i in handed or given[node.callee]))
        made = Group(number, tuple(members), ways, max(len(nodes[i].args) for i, _ in ways))
        result.update((f, made) for f in members)
    return result, frozenset(f for f, sites in enumerate(given) if sites)


def gone(nodes, again):
    """The sites that never give a value: each self tail call and each call that is handed over, each let around it up to its path or the root, and the rules if every body is one."""
    result = set(again)
    for i in again:
        while carried(nodes, i) and nodes[nodes[i].parent].op == "let":
            i = nodes[i].parent
            result.add(i)
    roots = {nodes[i].parent for i in result if nodes[nodes[i].parent].op == RULES}
    return result | {i for i in roots if result.issuperset(nodes[i].args)}


def leaving(nodes, i):
    """The binders on the path to a site in tail position, inner first: those of lets, arms and heads. The variables of one head go from the last
    to the first (S3 B10)."""
    cells = []
    while nodes[i].parent:
        parent = nodes[nodes[i].parent]
        cells.extend([parent.binding] if parent.op == "let" else reversed(bound(parent, nodes[i].position - 1 - first(parent.op))))
        i = nodes[i].parent
    return cells


def arm_read(nodes, i):
    """Which path's variable does the read i take? The paths can share a cell, so only the place of the read tells: it is the path around it.
    None: the read is in no path of the form that it names, or that path has no variable in this cell. Of a let the answer is 0."""
    site, inside = nodes[nodes[i].binder_site], i
    if site.op not in PARTING:
        return 0
    while nodes[inside].parent and nodes[inside].parent != nodes[i].binder_site:
        inside = nodes[inside].parent
    k = nodes[inside].position - 1 - first(site.op)
    return k if nodes[inside].parent and k >= 0 and nodes[i].binding in bound(site, k) else None


def after(nodes, i):
    """The mark that ends the path whose last form is site i, or None if no path ends there."""
    while carried(nodes, i):
        position = nodes[i].position
        i = nodes[i].parent
        if nodes[i].op in PARTING:
            k = position - first(nodes[i].op)
            return ("arm", k) if k < len(paths(nodes[i])) else ("join", i)
    return None


# Lower.

def steps(nodes, i, silent):
    """The lowering of one analysis or of the rules. `visit` stands for the steps of an argument. A path that jumps has released its binders."""
    node = nodes[i]
    code = [("match", i)] if node.op == RULES else [("enter", i), ("visit", node.args[0]), ("select", i)]
    for k, body in enumerate(paths(node)):
        code.extend((("arm", k), ("visit", body)))
        if body not in silent:
            code.extend(("release", cell) for cell in reversed(bound(node, k)))
    if paths(node):
        code.append(("join", i))
    return code


def owed(nodes, i):
    """What must follow at once when argument i of an analysis or of the rules has its value. The last entry comes first."""
    parent = nodes[nodes[i].parent]
    k = nodes[i].position - 1 - first(parent.op)
    if k < 0:
        return [("select", nodes[i].parent)]
    return [after(nodes, i), *(("release", cell) for cell in bound(parent, k))]


class Paths:
    """The forms whose paths are being walked, inner last. Each keeps the state in which its paths part.

    A state is the set of full cells with the stack of open argument sets and subjects. Every path starts in the same
    one, and a path that does not jump must end in it with one more full cell, the join's. The path of an analysis that is
    not written ends so by the selection itself. Rules have no such path: if every body jumps, that cell stays empty.
    Since the states are equal, one walk of what follows the join is a walk for all.

    `names` tells for each cell of a variable which one was put there last: the site that binds it, and which arm. Only a full
    cell counts, so an entry may stay when its variable goes."""

    def __init__(self, nodes):
        self.nodes = nodes
        self.open = []
        self.names = {}

    def part(self, i, live, sets):
        """After the selection. Returns the state after an analysis that has no written path."""
        if paths(self.nodes[i]):
            self.open.append([i, frozenset(live), tuple(sets), 0, self.nodes[i].op == OP])  # the number of paths so far, and does one give a value?
            return None
        return live | {self.nodes[i].destination}

    def outside(self, cell):
        """Was this binder full when the innermost paths parted? Then its own scope goes on after the join."""
        return bool(self.open) and cell in self.open[-1][1]

    def meet(self, action, operand, live, sets, jumped):
        """At `arm` and `join`: the path before the mark ends, and the next path or the common one starts."""
        require(bool(self.open), "Lower path outside an analysis")
        i, parted, before, k, _ = self.open[-1]
        self.open[-1][3] += 1
        self.open[-1][4] |= k > 0 and not jumped
        node = self.nodes[i]
        joined = parted | {node.destination}
        require((action, operand) == (("arm", k) if k < len(paths(node)) else ("join", i)), "Lower order of the paths")
        require(not k or jumped or (live == joined and tuple(sets) == before), "Lower paths meet in different states")
        sets[:] = before
        if action == "join":
            return set(joined if self.open.pop()[4] else parted)
        cells = bound(node, operand)
        require(len(set(cells)) == len(cells) and parted.isdisjoint(cells), "Lower occupied binder")
        self.names.update((cell, (i, operand)) for cell in cells)
        return {*parted, *cells}


# Form.

def owned(node):
    """How many variables each path has. No cell is read here."""
    if node.op == RULES:
        return [sum(place.variable is not None for place in head) for head in node.heads]
    return [int(k < len(node.binders)) for k in range(len(node.args) - 1)]


def places(definition, nodes):
    """The cell of each site and those of its variables, and how many cells there are. Worked out from the tree alone, by sizes: what a site
    needs in the two groups comes up from its children, and where it starts comes down from its parent."""
    sizes, starts, cells, variables = {}, {}, {}, {}
    for i in definition.sites:
        node, below = nodes[i], [sizes[a] for a in nodes[i].args]
        if node.op in PARTING:
            taken, held = below[0] if first(node.op) else (0, 0)
            each = below[first(node.op):]
            taken += max((own + path[0] for own, path in zip(owned(node), each)), default=0)
            held = max([held, *(path[1] for path in each)])
        else:
            taken, held = sum(b for b, _ in below) + (node.op == "let"), sum(h for _, h in below)
        sizes[i] = taken, held + (not carried(nodes, i))
    formals = len(definition.parameters)
    starts[definition.root] = formals, formals + sizes[definition.root][0]
    for i in reversed(definition.sites):
        node, (taken, held) = nodes[i], starts[i]
        cells[i] = cells[node.parent] if carried(nodes, i) else held + sizes[i][1] - 1
        if node.op in PARTING:
            for subject in node.args[:first(node.op)]:
                starts[subject] = taken, held
                taken += sizes[subject][0]
            for own, path in zip(owned(node), paths(node)):
                starts[path] = taken + own, held
            variables[i] = tuple(taken + j for own in owned(node) for j in range(own))
            continue
        for k, a in enumerate(node.args):
            if node.op == "let" and k:
                variables[i] = taken,
                taken += 1
            starts[a] = taken, held
            taken, held = taken + sizes[a][0], held + sizes[a][1]
    return cells, variables, formals + sum(sizes[definition.root])


def check_cells(nodes, i):
    """Every path of analysis i, or of the rules, writes the join's cell. Of the rules, a cell belongs to a variable and to nothing else."""
    node = nodes[i]
    count = len(paths(node))
    if node.op == RULES:
        require(count == len(node.heads) > 0 and all(bool(place.cell) == (place.variable is not None) for head in node.heads for place in head), "Form rules")
    else:
        require(len(node.binders) <= count <= len(node.binders) + 1, "Form analysis paths")
    require(all(nodes[a].destination == node.destination for a in paths(node)), "Form join cell")


def scope(nodes, i):
    """The site in which the variable that i reads is in scope, or 0 if its binder and its cell don't fit."""
    node = nodes[nodes[i].binder_site]
    if node.op == "let":
        return node.args[1] if node.binding == nodes[i].binding else 0
    k = arm_read(nodes, i) if node.op in PARTING else None
    return 0 if k is None else paths(node)[k]


def last_step(nodes, i):
    """The last step of a site that gives a value: the operands of `add` and `sub` go from the last to the first."""
    node = nodes[i]
    if node.op == "let":
        return "release", node.binding
    if node.op in PARTING:
        return "join" if paths(node) else PARTING[node.op], i
    if node.op == "call":
        return "pass", i
    return ("release", nodes[node.args[0]].destination) if node.args else ("step", i)


def check_endings(nodes, again, silent, code, releases, finish, given=frozenset()):
    """Every path starts at its analysis or at the search of the rules and ends in its own way, and the common ending stands after the last join.

    A path with a self tail call releases the binders on its way and the formals, jumps, and is over. Any other path ends
    with the last step of its value, and then with the releases of its binders, if it has any. A call in `given` is handed over in place of a jump."""
    walked = []
    jumps = []
    for at, (action, i) in enumerate(code):
        if action in PARTING.values():
            require(PARTING.get(nodes[i].op) == action, "Form selection at another form")
            if paths(nodes[i]):
                walked.append([i, 0])
        elif action in ("arm", "join"):
            require(bool(walked), "Form path outside an analysis")
            analysis, k = walked[-1]  # and the number of its paths so far
            node = nodes[analysis]
            bodies = paths(node)
            require((action, i) == (("arm", k) if k < len(bodies) else ("join", analysis)), "Form order of the paths")
            walked[-1][1] += 1
            if not k:
                require(code[at - 1] == (PARTING[node.op], analysis), "Form path without its selection")
            elif bodies[k - 1] in silent:
                require(code[at - 1][0] in ("jump", "hand"), "Form path without its jump")
            else:
                ending = (last_step(nodes, bodies[k - 1]), *(("release", cell) for cell in reversed(bound(node, k - 1))))
                require(code[at - len(ending):at] == ending, "Form path without its ending")
            if action == "join":
                walked.pop()
        elif action == "tail":
            mark = after(nodes, i)
            ending = (*(("release", cell) for cell in leaving(nodes, i)), *releases, ("hand" if i in given else "jump", i),
                      *(finish if mark is None else (mark,)))
            require(code[at + 1:at + 1 + len(ending)] == ending, "Form jump and its releases")
            jumps.append(i)
    require(not walked, "Form analysis without its join")
    require(len(jumps) == len(again | given) and set(jumps) == again | given, "Form jumps")


def always(head):
    return all(place.variable is not None and not place.tags for place in head)


def live_sites(definition, nodes):
    """The sites that a run could reach. Of rules: those of each body up to the first head of variables only, which every call matches."""
    root = nodes[definition.root]
    if root.op != RULES:
        return definition.sites
    found, waiting = [], []
    for head, body in zip(root.heads, root.args):
        waiting.append(body)
        if always(head):
            break
    while waiting:
        i = waiting.pop()
        found.append(i)
        waiting.extend(nodes[i].args)
    return found


def screened(definitions, nodes):
    """An analysis that is an operand of a primitive, also at the end of lets, at a site that calls could reach from the entry, or None.
    The edition runs no such program, since the operand could be a none that no event paid for (S3 B14)."""
    reached, waiting = set(), [0]
    while waiting:
        f = waiting.pop()
        if f in reached:
            continue
        reached.add(f)
        for i in live_sites(definitions[f], nodes):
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
        "match": "b=a1_match(r,&f,{0}); if(b<0) goto stop;",
        "arm": "}} else if(b=={0}) {{", "join": "}}"}
FIRST_ARM = "if(b==0) {"
_DECIMAL = "(0|[1-9][0-9]*)"
_FORMS = {"enter": re.compile(rf"if\(!a1_enter\(r,&f,{_DECIMAL}\)\) goto stop;"),
          "select": re.compile(rf"b=a1_select\(r,&f,{_DECIMAL}\); if\(b<0\) goto stop;"),
          "match": re.compile(rf"b=a1_match\(r,&f,{_DECIMAL}\); if\(b<0\) goto stop;"),
          "arm": re.compile(rf"\}} else if\(b=={_DECIMAL}\) \{{")}


def opening(definition, nodes):
    return ("int b;",) if any(nodes[i].op in PARTING for i in definition.sites) else ()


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


_TAGS = re.compile(r"static const struct case_tag tags_(\d+)\[\]=\{((?:\{\d+,\d+u?\},)*)\{0,0\}\};")
_HEADS = re.compile(r"static const pattern heads_(\d+)\[\]=\{((?:\{[^{}]+\},)*)\{tags_\1\+(\d+),0,0,NULL\}\};")


def head_tables(i, node, names):
    """The heads of node i for the runtime: every tag in one array, and for each rule and parameter its part of it, the cell and the variable's
    name as C prints it. `names`: rule by rule, one for each parameter. Each array has one element more, so that none is empty."""
    tags, rows = [], []
    for head, own in zip(node.heads, names):
        for place, name in zip(head, own):
            rows.append("{tags_%d+%d,%d,%d,%s}," % (i, len(tags), len(place.tags), place.cell, name))
            tags += ["{%d,%d%s}," % (choice, j, "u" * (j >= 1 << 63)) for choice, j in place.tags]
    return ["static const struct case_tag tags_%d[]={%s{0,0}};" % (i, "".join(tags)), "static const pattern heads_%d[]={%s{tags_%d+%d,0,0,NULL}};" % (i, "".join(rows), i, len(tags))]


def read_tags(line):
    """The node of a printed array of tags and the tags, or None if the line is no such array."""
    found = _TAGS.fullmatch(line)
    return found and (int(found[1]), [tuple(int(x.removesuffix("u")) for x in pair.split(",")) for pair in re.findall(r"\{([^{}]+)\}", found[2])])


def read_heads(line, tags):
    """The node of a printed array of heads and its rows, each with its tags in place of the pointer, or None. `tags`: the arrays read before."""
    found = _HEADS.fullmatch(line)
    if not found:
        return None
    i, rows, end = int(found[1]), [], 0
    require(i in tags, "Print tags of the heads")
    for row in re.findall(r"\{([^{}]+)\}", found[2]):
        place = re.fullmatch(rf"tags_{i}\+(\d+),(\d+),(\d+),([^,]+)", row)
        require(place and int(place[1]) == end, "Print pattern")
        end += int(place[2])
        rows.append((tuple(tags[i][end - int(place[2]):end]), int(place[3]), place[4]))
    require(end == len(tags[i]) == int(found[3]), "Print tags of the heads")
    return i, rows


class Text:
    """Reads the lines of analyses and rules back. A closing brace is a join while such a form is open, and otherwise not ours."""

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
                elif action in PARTING.values():
                    self.selected = i
                return action, i
        return None
