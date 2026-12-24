"""A-1b calls and lets, A-1c recursion, A-2a tuples. Number the written sites once and emit one function per definition."""

from dataclasses import dataclass, replace
import json
import re

if __package__:
    from .a1_emit import (DEPTH, E2_PROFILES, E3_PROFILES, E4_PROFILES, MODES, SELECTOR, check_names, decode, digest, edition, encode,
                          identifier, require, start)
    from . import a2_export, a2_subject, arms, choices, shared
else:
    from a1_emit import (DEPTH, E2_PROFILES, E3_PROFILES, E4_PROFILES, MODES, SELECTOR, check_names, decode, digest, edition, encode,
                         identifier, require, start)
    import a2_export, a2_subject, arms, choices, shared


UNARY_PROFILES = {"b13-pair", "a1-add-pair"}
P2_GRAPH_PROFILES = {"a2-tuple-pair", "a2-pair"}
OPS = {"local", "literal", "add", "sub", "call", "let"}
# Edition E2. These sites have their children in an array, in order, as a call has its arguments.
VECTORS = {"tuple": None, "get": 2, "length": 1, "case": 1, "compare": 2,  # E3 adds the last one, written as a prim
           **dict.fromkeys(choices.E4_PRIMS, 2)}  # and E4 these
CHOICES = {"option": 2, "truth": 2, "order": 3}
# The existing frame guard bounds the byte size of each array by signed 64-bit size.
ARRAY_LIMIT = (1 << 63) // 64 - 1


@dataclass(frozen=True)
class WrittenDefinition:
    name: str
    parameters: tuple
    root: str
    sites: dict
    free: bool = False  # in E3 a name can be any text without a dot, and a label any text
    # In E3, for each site of a case: the number of its choice in the image's table, and the alternative. Of an analysis: the number of the
    # choice, and how many arms there are.
    tags: dict | None = None
    # Of a definition by rules, as the document has them. Its `sites` then has one more, arms.SEARCH, which is the root: the bodies and the
    # heads with the choices' numbers. No other site has a name with a dot.
    rules: list | None = None


@dataclass(frozen=True)
class Definition:
    name: str
    parameters: tuple
    root: int
    sites: tuple
    # Cells beyond one for each site, or fewer. Each let and arm has a variable, the form that ends a let's body or a path has the cell of the
    # let or analysis, and the paths of an analysis share theirs.
    surplus: int = 0

    @property
    def cells(self):
        return len(self.parameters) + len(self.sites) + self.surplus


@dataclass(frozen=True)
class Node:
    definition: int
    occ: str
    op: str
    destination: int
    args: tuple = ()
    parent: int = 0
    position: int = 0
    binding: int = 0
    literal: str | None = None
    callee: int | None = None
    binder_site: int = 0
    binders: tuple = ()  # of the arms of an analysis
    alternatives: tuple = ()  # their numbers j, in written order
    choice: tuple = ()  # of a case: the choice's name and the number. Of an analysis: the choice's name alone
    tag: tuple = ()  # in E3, the two numbers of WrittenDefinition.tags. Only records use the name again. Of rules: parameters and rules
    heads: tuple = ()  # of rules: for each its head, one arms.Position for each parameter
    same: int = 0  # a later copy of a shared operand: the first copy's node


def written_children(item):
    if item[0] == "let":
        return item[1:]
    if item[0] == "tuple":
        return item[1]
    if item[0] in {"add", "sub", "get", "length"}:  # E2 writes the operation first
        return item[1:]
    if item[0] == "case":
        return item[3:]
    if item[0] in (arms.WRITTEN, arms.RULES):
        return arms.written_children(item)
    return item[2] if item[0] in {"prim", "call"} else ()


def e2_form(item):
    """The shape of a site that only edition E2 has. A case site is read for the report on it, never to run."""
    operation = item[0]
    if operation == "tuple":
        return len(item) == 2 and isinstance(item[1], list)
    if operation in {"add", "sub", "get"}:
        return len(item) == 3
    if operation == "length":
        return len(item) == 2
    return (operation == "case" and len(item) == 4 and isinstance(item[1], str)
            and type(item[2]) is int and item[2] >= 0)


def read(data, *, p2_graph=False):
    """Read an A-1 or E2 program, or the two P2 graph-only extensions for A-2."""
    return _read(data, p2_graph, None)


def read_e3(data, p2_graph=False, trace=None):
    choices.document(data)
    definitions, entry = data["program"]["definitions"], data["program"]["entry"]
    tags = {name: {} for name in definitions}
    tables = choices.tables(data)
    for (name, occ), tag in tables.tags.items():
        tags[name][occ] = tag
    for (name, occ), analysis in tables.analyses.items():
        tags[name][occ] = analysis.choice, len(analysis.alternatives)
    held = lambda sites: sites
    if p2_graph:
        # The capture's record has no form for a definition by rules, and the gate sends no such start.
        require(not tables.heads, "capture of a definition by rules")
        from resolution_capture import freeze_sites
        held = lambda sites: freeze_sites(sites, trace)

    def written(name, d):
        root, sites = d.get("root"), held(d["sites"])
        if name in tables.heads:
            rules = tables.heads[name]
            heads = [[arms.Position(p.tags, tuple(tables.choices[choice].name for choice, _ in p.tags), p.variable) for p in rule.patterns] for rule in rules]
            root, sites = arms.SEARCH, {**sites, arms.SEARCH: [arms.RULES, [rule.body for rule in rules], heads]}
            tags[name][arms.SEARCH] = len(d["parameters"]), len(rules)
        return WrittenDefinition(name, tuple(d["parameters"]), root, sites, True, tags[name], d.get("rules"))

    return tuple(written(name, definitions[name]) for name in (entry, *sorted(set(definitions) - {entry})))


def _read(data, p2_graph, trace):
    if data["context"]["descriptors"]["profile"] in E3_PROFILES:
        return read_e3(data, p2_graph, trace)
    program = data["program"]
    entry = identifier(program["entry"])
    definitions = program["definitions"]
    require(isinstance(definitions, dict) and entry in definitions, "Read entry definition")
    profile = data["context"]["descriptors"]["profile"]
    # A member that nothing reads would be in no record, so a start with one could pass for the start without it.
    require(set(program) <= {"entry", "definitions"}, "Read program members")
    if p2_graph:
        require(profile in P2_GRAPH_PROFILES, "Read P2 graph profile")
    e2 = not p2_graph and profile in E2_PROFILES
    result = []
    site_count = 0
    for name in (entry, *sorted(set(definitions) - {entry})):
        identifier(name)
        definition = definitions[name]
        require(set(definition) <= {"parameters", "root", "sites"}, "Read definition members")
        parameters = definition["parameters"]
        require(isinstance(parameters, list) and (p2_graph or e2 or bool(parameters)),
                "Read zero arity outside A-1")
        if name == entry or profile in UNARY_PROFILES:
            require(len(parameters) == 1, "Read unary definition")
        for parameter in parameters:
            identifier(parameter)
        sites = definition["sites"]
        require(isinstance(sites, dict) and bool(sites), "Read sites")
        check_names(parameters, sites)
        site_count += len(sites)
        require(site_count <= 8000000, "Read CAPPED site count")
        for site, item in sites.items():
            identifier(site)
            require(isinstance(item, list) and len(item) >= 2, "Read form")
            operation = item[0]
            require(isinstance(operation, str), "Read form")
            if operation == "let":
                require(len(item) == 3 and all(isinstance(child, str) for child in item[1:]),
                        "Read let children")
            elif operation in {"local", "literal"}:
                require(len(item) == 2 and isinstance(item[1], str), "Read leaf")
            elif operation == "prim" and not e2:
                require(len(item) == 3 and item[1] in ("add", "sub")
                        and isinstance(item[2], list) and len(item[2]) == 2, "Read primitive arity")
            elif operation == "call":
                require(len(item) == 3 and isinstance(item[2], list) and bool(item[2]),
                        "Read zero call arity outside A-1")
                identifier(item[1])
                if profile in UNARY_PROFILES:
                    require(len(item[2]) == 1, "Read unary call")
            elif p2_graph and operation == "tuple":
                require(len(item) == 2 and item[1] == [], "Read P2 empty tuple")
            elif e2 and operation != "prim":
                require(e2_form(item), "Read E2 form")
            else:
                raise ValueError("Read form")
        pending = [definition.get("root")]
        reached = set()
        while pending:
            site = pending.pop()
            require(isinstance(site, str) and site in sites and site not in reached, "Read child")
            reached.add(site)
            pending.extend(reversed(written_children(sites[site])))
        require(len(reached) == len(sites), "Read disconnected site")
        if p2_graph:
            from resolution_capture import freeze_sites
            sites = freeze_sites(sites, trace)
        result.append(WrittenDefinition(name, tuple(parameters), definition["root"], sites))
    return tuple(result)


def dependencies(definitions, nodes):
    """Callee before caller where calls allow it, including unused definitions.

    On a cycle the last definition that is left goes next. Every body follows
    the declarations, so the order fixes only the text, not the meaning.
    """
    targets = [set(nodes[i].callee for i in definition.sites if nodes[i].op == "call")
               for definition in definitions]
    callers = [[] for _ in definitions]
    for caller, callees in enumerate(targets):
        for callee in callees:
            callers[callee].append(caller)
    ready = [f for f, callees in enumerate(targets) if not callees]
    order = []
    done = [False] * len(definitions)
    last = len(definitions) - 1
    while len(order) < len(definitions):
        if not ready:
            while done[last]:
                last -= 1
            ready.append(last)
        callee = ready.pop()
        done[callee] = True
        order.append(callee)
        for caller in callers[callee]:
            targets[caller].remove(callee)
            if not targets[caller] and not done[caller]:
                ready.append(caller)
    return tuple(order)


def resolve(written):
    tree, names = zip(*(shared.expand(d) if d.free else (d, {}) for d in written))
    definitions, nodes, order = _resolve(tree, None)
    arms.check_source(tree, definitions, nodes)
    if any(names):
        nodes = shared.fold(nodes, names)
        shared.check(written, definitions, nodes)
    return definitions, nodes, order


def _resolve(written, trace):
    targets = {definition.name: i for i, definition in enumerate(written)}
    definitions = []
    nodes = [Node(0, "entry", "entry", 0)]
    for owner, definition in enumerate(written):
        formals = tuple(definition.name + "." + formal for formal in definition.parameters)
        parameters = {formal: j for j, formal in enumerate(formals)}
        require(len(parameters) == len(formals), "Name duplicate parameter")
        sequence = []
        ids = {}
        seen = set()
        scope = {}  # for each name, the binders around this point of the walk: site and cell. Two of them can have one spelling
        made = {}  # for each site that binds, the cells of its variables, one path after another
        holders = {}  # the site for whose value each site's cell is made
        slots = {}  # its number among the temporaries
        variables = temporaries = 0  # how many cells of each group come before this point of the walk
        parted = []  # for each open analysis and for rules: where the paths start, and the most that the subject or a path has reached
        stack = [(definition.root, None, 0, "enter")]
        while stack:
            occ, parent, position, action = stack.pop()
            require(isinstance(occ, str) and occ in definition.sites, "Name child")
            item = definition.sites[occ]
            children = written_children(item)
            name = definition.name + "." + occ
            if action in ("bind", "arm"):
                for bound in [name] if action == "bind" else arms.path_names(definition.name, occ, item, position):
                    require(bound not in parameters, "Name binder equals parameter")
                    made.setdefault(occ, []).append(len(formals) + variables)
                    scope.setdefault(bound, []).append((occ, made[occ][-1]))
                    variables += 1
            elif action == "end arm":
                for bound in arms.path_names(definition.name, occ, item, position):
                    scope[bound].pop()
            elif action == "leave":
                around = scope.get(item[1], []) if item[0] == "local" else []
                require(len(around) < 2, "Name of two binders")
                binder = around[0] if around else None
                ids[occ] = len(nodes) + len(sequence)
                if trace is not None:
                    trace.assign(owner, ids[occ], item)
                sequence.append((occ, parent, position, binder))
                if item[0] == "let":
                    scope[name].pop()
                elif item[0] in (arms.WRITTEN, arms.RULES):
                    variables, temporaries = parted.pop()[2:]
                if holders[occ] == occ:
                    slots[occ] = temporaries
                    temporaries += 1
                if parent is not None and definition.sites[parent][0] in (arms.WRITTEN, arms.RULES):
                    spot = parted[-1]
                    if position == 1 and definition.sites[parent][0] == arms.WRITTEN:
                        spot[0] = variables
                    spot[2:] = max(spot[2], variables), max(spot[3], temporaries)
                    variables, temporaries = spot[:2]
            else:
                require(occ not in seen, "Name repeated or cyclic occurrence")
                seen.add(occ)
                on = parent is not None and (definition.sites[parent][0] == arms.RULES or position >= 2 and definition.sites[parent][0] in ("let", arms.WRITTEN))
                holders[occ] = holders[parent] if on else occ
                stack.append((occ, parent, position, "leave"))
                if item[0] in (arms.WRITTEN, arms.RULES):
                    parted.append([variables, temporaries, 0, 0])
                    stack.extend(reversed(tuple(arms.visits(occ, item))))
                elif item[0] == "let":
                    require(len(children) == 2, "Name let children")
                    value, body = children
                    stack.extend(((body, occ, 2, "enter"), (occ, parent, position, "bind"),
                                  (value, occ, 1, "enter")))
                else:
                    stack.extend((child, occ, j, "enter")
                                 for j, child in reversed(tuple(enumerate(children, 1))))
        require(len(sequence) == len(definition.sites), "Name disconnected site")
        for occ, parent, position, binder in sequence:
            item = definition.sites[occ]
            operation, value = item[:2]
            binding = 0
            binder_site = 0
            callee = None
            child_ids = tuple(ids[c] for c in written_children(item))
            slot = len(formals) + variables + slots[holders[occ]]
            binders = alternatives = heads = ()
            if operation == "let":
                binding, = made[occ]
            elif operation == arms.WRITTEN:
                binders = tuple(made.get(occ, ()))
                alternatives = tuple(j for j, _ in item[3])
                operation = arms.OP
            elif operation == arms.RULES:
                cells = iter(made.get(occ, ()))
                heads = tuple(tuple(place if place.variable is None else replace(place, cell=next(cells)) for place in head) for head in item[2])
            if operation == "local":
                if binder is not None:
                    binding = binder[1]
                    binder_site = ids[binder[0]]
                else:
                    require(value in parameters and definition.rules is None, "Name foreign binder")
                    binding = parameters[value]
            elif operation == "literal":
                require(isinstance(value, str) and (definition.free or re.fullmatch(r"[A-Za-z_][A-Za-z_0-9-]*", value)),
                        "Name literal")
            elif operation == "call":
                require(value in targets, "Name unknown callee")
                callee = targets[value]
                require(len(item[2]) == len(written[callee].parameters) > 0, "Name call arity")
            elif operation == "tuple":
                # The P2 route gives frozen sites, and in E2 only the empty tuple.
                require(len(item) == 2 and (isinstance(value, list) if type(item) is list else value == () or definition.free), "Name tuple")
            elif operation in {"add", "sub", "get", "length", "case"}:
                require(e2_form(item), "Name E2 form")
            elif operation not in arms.CARRIERS:
                require(operation == "prim" and value in choices.PRIMS + choices.E4_PRIMS and len(item[2]) == 2,
                        "Name primitive arity")
                operation = value
            nodes.append(Node(owner, occ, operation, slot, child_ids,
                              ids.get(parent, 0), position, binding,
                              value if operation == "literal" else None, callee, binder_site, binders, alternatives,
                              tuple(item[1:3]) if operation == "case" else (item[2],) if operation == arms.OP else (),
                              definition.tags[occ] if operation in ("case", *arms.PARTING) and definition.tags is not None else (), heads))
        definitions.append(Definition(definition.name, formals, ids[definition.root], tuple(ids.values()),
                                      variables + temporaries - len(ids)))
    return tuple(definitions), tuple(nodes), dependencies(definitions, nodes)


# program.ml rows restricted to written A-1 operations. Entry is implicit.
LEAVES = frozenset({"local", "literal"})
CALLS_AND_LETS = LEAVES | {"call", "let"}
E3_FORMS = CALLS_AND_LETS | {"tuple", "add", "sub", "get", "length", "case", "compare"}
REFERENCE_ROWS = {
    "b2-pair": LEAVES,
    "b3-pair": CALLS_AND_LETS,
    "b4-pair": CALLS_AND_LETS,
    "b8-pair": LEAVES | {"let"},
    "b13-pair": CALLS_AND_LETS | {"sub"},
    "a1-add-pair": CALLS_AND_LETS | {"sub", "add"},
    "a2-tuple-pair": CALLS_AND_LETS | {"tuple"},
    "a2-pair": CALLS_AND_LETS | {"tuple", "add", "sub", "get", "length"},
    "a3a-pair": E3_FORMS,
    "a3b-pair": E3_FORMS | {"case_of", "rules"},
    "a4-pair": E3_FORMS | {"case_of", "rules", *choices.E4_PRIMS},
}
A1_ROWS = {
    "b2-pair": LEAVES,
    "b3-pair": CALLS_AND_LETS,
    "b4-pair": LEAVES,
    "b8-pair": LEAVES,
    "b13-pair": CALLS_AND_LETS | {"sub"},
    "a1-add-pair": CALLS_AND_LETS | {"sub", "add"},
    "a2-tuple-pair": CALLS_AND_LETS | {"tuple"},
    "a2-pair": CALLS_AND_LETS | {"tuple", "add", "sub", "get", "length"},
    "a3a-pair": E3_FORMS,
    "a3b-pair": E3_FORMS | {"case_of", "rules"},
    "a4-pair": E3_FORMS | {"case_of", "rules", *choices.E4_PRIMS},
}


def prices(profile):
    return A1_ROWS.get(profile, frozenset())


def program_grounds(data):
    """The grounds that a program of E3 has by itself, whatever is offered. One with a ground never runs, so its image only reports."""
    return choices.grounds(data) if data["context"]["descriptors"]["profile"] in E3_PROFILES else ()


def check_profile(data):
    """Every way to an image comes through here first.

    In E3 a fault of the document comes first. A ground comes next, since a program that is only reported needs no lowering. What is
    left would run, and a form that no patch lowers yet is refused by its name. That refusal is the tool's and no report."""
    profile = data["context"]["descriptors"]["profile"]
    if profile in E3_PROFILES:
        choices.document(data)
        if program_grounds(data):
            return
    # Only an image of E3 has a1_enter and a1_select. No report: what a row of another profile says about this program is not known.
    require(profile in E3_PROFILES or not arms.written(data["program"]), "analysis not supported yet")
    if profile in E3_PROFILES:
        for form in choices.waiting(data):
            raise ValueError(form + " not supported yet")
    reading = data.get("reading")
    require(reading in (None, "metered"), "reading")
    if reading is not None:
        require(all(isinstance(d["parameters"], list) and len(d["parameters"]) == 1 for d in data["program"]["definitions"].values()), "Read unary definition")
        return  # The runtime reports unresolvable profiles first.
    require(profile not in UNARY_PROFILES, f"reading required for {profile}")
    outside = REFERENCE_ROWS.get(profile, frozenset()) - prices(profile)
    if outside:
        for definition in data["program"]["definitions"].values():
            for item in definition["sites"].values():
                if isinstance(item, list) and len(item) >= 2:
                    op = item[1] if item[0] == "prim" else item[0]
                    require(isinstance(op, str) and op not in outside, f"outside A-1: {profile} {op}")


def price(definitions, nodes, profile):
    rows = prices(profile)
    e2 = profile in E2_PROFILES | E3_PROFILES
    missing = []
    for f, definition in enumerate(definitions):
        require(bool(definition.parameters) or e2 and f > 0, "Price zero arity outside A-1")
        children = set()
        for i in definition.sites:
            node = nodes[i]
            require(node.definition == f and (node.op in OPS or e2 and node.op in VECTORS or profile in E3_PROFILES and node.op in arms.PARTING),
                    "Price definition and operation")
            if node.op == "call":
                require(node.callee is not None and 0 <= node.callee < len(definitions), "Price callee")
                arity = len(definitions[node.callee].parameters)
            elif node.op in VECTORS:
                arity = len(node.args) if node.op == "tuple" else VECTORS[node.op]
            elif node.op == arms.OP:  # the subject, the arms, and perhaps an else
                arity = 1 + len(node.binders) + (len(node.args) > 1 + len(node.binders))
            elif node.op == arms.RULES:
                require(i == definition.root and f > 0 and all(len(head) == len(definition.parameters) for head in node.heads), "Price rules")
                arity = len(node.heads)
            else:
                arity = 2 if node.op in {"add", "sub", "let"} else 0
            require(len(node.args) == arity, "Price arity")
            for position, child in enumerate(node.args, 1):
                require(0 < child < i and child not in children and nodes[child].definition == f
                        and (nodes[child].parent, nodes[child].position) == (i, position), "Price child")
                children.add(child)
            if (arms.WRITTEN if node.op == arms.OP else node.op) not in rows:
                missing.append(i)
        require(children == set(definition.sites) - {definition.root}, "Price tree")
    return missing


def check_arities(definitions, nodes, stage, e2=False):
    # Each stage admits its own input, including independently supplied graphs.
    require(all(d.parameters for d in definitions[:1 if e2 else None]), stage + " zero arity outside A-1")
    for node in nodes:
        require(e2 or node.op not in VECTORS, stage + " tuple outside A-1")
        if node.op == "call":
            target = node.callee
            require(type(target) is int and 0 <= target < len(definitions)
                    and len(node.args) == len(definitions[target].parameters) > 0,
                    stage + " call arity")


def self_tail(nodes, i):
    """Is site i one of arms.tail_calls? This looks from the site up to the root."""
    return nodes[i].callee == nodes[i].definition and last_place(nodes, i)


def last_place(nodes, i):
    """Is site i a call whose value is that of its definition?"""
    if nodes[i].op != "call":
        return False
    while nodes[i].parent:
        if not arms.carried(nodes, i):
            return False
        i = nodes[i].parent
    return True


def path_tail(definition, top, jumps=False):
    """What follows the root's value. If every path jumps there is no such value, so no projection and no normal end."""
    normal = (("project", 0), ("release_projection", 0)) if top else ()
    cleanup = (("cleanup_projection", 0), ("stopped_project", 0)) if top else (("stopped_return", 0),)
    return (*(() if jumps else (*normal, ("finish", 0))), ("stop", 0), ("fault", 0),
            ("sweep", definition.cells), ("abandon", 0), *cleanup, ("end", 0))


def handed_over(f, definition, nodes, top, last):
    """The calls that definition f hands over in place of making them. `last`: does the edition's code do that? E4 does."""
    return arms.last_calls(f, definition, nodes) if last and not top else frozenset()


def lower_body(f, definition, nodes, top, last=False):
    parameters = len(definition.parameters)
    if top:
        code = [("step", 0)]
    else:
        code = [("receive", j) for j in range(parameters)]
        code.append(("close", 0))
    again = arms.tail_calls(f, definition, nodes)
    given = handed_over(f, definition, nodes, top, last)
    silent = arms.gone(nodes, again | given)
    if again:
        code.append(("body", 0))
    pending = [("visit", definition.root)]
    while pending:
        action, i = pending.pop()
        if action != "visit":
            code.append((action, i))
            continue
        node = nodes[i]
        if node.op == "call":
            code.append(("open", i))
            if i in again or i in given:
                # O8: what is left after the paid call is the live binders, inner first, and the formals.
                pending.append(("jump" if i in again else "hand", i))
                pending.extend(("release", j) for j in range(parameters))
                pending.extend(("release", cell) for cell in reversed(arms.leaving(nodes, i)))
            else:
                pending.append(("pass", i))
        elif node.op == "let":
            value, body = node.args
            if body not in silent:
                pending.append(("release", node.binding))
            pending.extend((("visit", body), ("bind", i), ("visit", value)))
            continue
        elif node.op in arms.PARTING:
            pending.extend(reversed(arms.steps(nodes, i, silent)))
            continue
        else:
            pending.extend(("release", nodes[a].destination) for a in node.args)
        pending.append(("tail" if i in again or i in given else "step", i))
        pending.extend(("visit", a) for a in reversed(node.args))
    if definition.root not in silent:
        code.append(("move" if top else "return", nodes[definition.root].destination))
        code.extend(("release", j) for j in reversed(range(parameters)))
    code.extend(path_tail(definition, top, jumps=definition.root in silent))
    return tuple(code)


def lower(definitions, nodes, e2=False, last=False):
    check_arities(definitions, nodes, "Lower", e2)
    return tuple(lower_body(f, definition, nodes, f == 0, last) for f, definition in enumerate(definitions))


def verify_order(definitions, nodes, instructions, e2=False, last=False):
    check_arities(definitions, nodes, "Lower", e2)
    require(len(instructions) == len(definitions), "Lower definition count")
    for f, (definition, code) in enumerate(zip(definitions, instructions)):
        verify_definition(f, definition, nodes, code, f == 0, last)


def verify_definition(f, definition, nodes, code, top, last=False):
    """Walk the paths of one body. Two paths that meet must be in one state, so what follows is walked once for both."""
    parameters = len(definition.parameters)
    again = arms.tail_calls(f, definition, nodes)
    given = handed_over(f, definition, nodes, top, last)
    paths = arms.Paths(nodes)
    live = set()
    open_calls = []  # and the open subjects among them
    completed = []
    received = []
    returned = False
    jumping = 0  # the self tail call, or the call to hand over, that this path has paid
    closing = False
    heads = 0
    scope = set(definition.sites)
    enclosing = {definition.root: 0}
    for i in reversed(definition.sites):
        for child in nodes[i].args:
            opens = nodes[i].op == "call" or nodes[i].op == arms.OP and nodes[child].position == 1
            enclosing[child] = i if opens else enclosing[i]
    required = []
    first = min(nodes[i].destination for i in definition.sites)  # of the temporaries

    def rises(cell, full):
        """A stop empties each group from the last cell to the first, so a cell is filled only above every full cell of its group."""
        require(all(x < cell for x in full if (x >= first) == (cell >= first)), "Lower order of filling")

    def complete(i):
        parent = nodes[i].parent
        if parent and nodes[parent].op == "let":
            if nodes[i].position == 1:
                required.append(("bind", parent))
            else:
                required.append(("release", nodes[parent].binding))
        elif parent and nodes[parent].op in arms.PARTING:
            required.extend(arms.owed(nodes, i))

    tail = path_tail(definition, top, jumps=definition.root in arms.gone(nodes, again | given))
    require(code[-len(tail):] == tail, "Lower projection and cleanup")
    for action, operand in code[:-len(tail)]:
        if required:
            require((action, operand) == required.pop(), "Lower lexical or release order")
        else:
            require(action != "release", "Lower misplaced release")
            require(action != "bind", "Lower misplaced bind")
        if action == "receive":
            require(not top and not closing and operand == len(received) < parameters,
                    "Lower receive order")
            received.append(operand)
            live.add(operand)
        elif action == "close":
            require(not top and not closing and len(received) == parameters, "Lower close after receive")
            closing = True
        elif action == "body":
            # The state here is the one that every jump must restore.
            require(again and closing and not heads and not completed and not open_calls
                    and live == set(range(parameters)), "Lower jump head")
            heads = 1
        elif action == "step" and operand == 0:
            require(top and not closing, "Lower entry")
            live.add(0)
            closing = True
        elif action == "release":
            require(operand in live and (returned or jumping or operand >= parameters), "Lower misplaced release")
            live.remove(operand)
            let = paths.names.get(operand, (0, 0))[0]
            if nodes[let].op == "let" and not (jumping and paths.outside(operand)):
                require(jumping or nodes[let].destination in live, "Lower let body")
                completed.append(let)
                if not jumping:
                    complete(let)
        elif action == "bind":
            let = nodes[operand]
            value = nodes[let.args[0]].destination
            require(let.op == "let" and value in live and let.binding not in live
                    and (open_calls or [0])[-1] == enclosing[operand], "Lower O7")
            live.remove(value)
            rises(let.binding, live)
            live.add(let.binding)
            paths.names[let.binding] = operand, 0
        elif action in {"move", "return"}:
            require(action == ("move" if top else "return") and not returned and not jumping
                    and operand in live and operand == nodes[definition.root].destination
                    and not open_calls and live == {*range(parameters), operand}, "Lower result")
            live.remove(operand)
            returned = True
            required.extend(("release", j) for j in range(parameters))
        elif action == "jump":
            cells = [nodes[a].destination for a in nodes[operand].args]
            require(jumping == operand and operand in again and open_calls == [operand] and len(cells) == parameters
                    and live == set(cells), "Lower jump")
            open_calls.pop()
            live = set(range(parameters))
        elif action == "hand":
            # Nothing of this definition is left, and the arguments are the driver's.
            require(jumping == operand and operand in given and open_calls == [operand]
                    and live == {nodes[a].destination for a in nodes[operand].args}, "Lower hand over")
            open_calls.pop()
            live = set()
        elif action in {"arm", "join"}:
            live = paths.meet(action, operand, live, open_calls, jumping)
            jumping = 0
            if action == "join":
                completed.append(operand)
                if nodes[operand].destination in live:
                    complete(operand)
                else:  # every body of the rules has jumped, so nothing comes after them
                    require(operand == definition.root, "Lower join without a value")
                    jumping = operand
            else:
                cells = arms.bound(nodes[paths.open[-1][0]], operand)
                for k, cell in enumerate(cells):  # the variables of a head are filled one after another
                    rises(cell, live.difference(cells[k:]))
        else:
            require(closing and not returned and not jumping and operand in scope
                    and heads == bool(again), "Lower operation scope")
            node = nodes[operand]
            argument_cells = tuple(nodes[a].destination for a in node.args)
            require(node.destination not in live, "Lower occupied destination")
            if action == "open":
                require(node.op == "call" and (open_calls or [0])[-1] == enclosing[operand],
                        "Lower open call")
                open_calls.append(operand)
            elif action == "enter":
                require(node.op == arms.OP and (open_calls or [0])[-1] == enclosing[operand], "Lower enter")
                open_calls.append(operand)
            elif action == "match":
                # Every turn of a jump comes here again, so the search starts with the first rule each time.
                require(node.op == arms.RULES and operand == definition.root and not completed and not open_calls
                        and live == set(range(parameters)), "Lower search of the rules")
                paths.part(operand, live, open_calls)
                required.append(("arm", 0))
            elif action == "select":
                require(node.op == arms.OP and open_calls[-1:] == [operand] and argument_cells[0] in live, "Lower selection")
                # The variable of an arm is there before the subject goes.
                require(argument_cells[0] not in node.binders, "Lower variable in the subject's cell")
                open_calls.pop()
                rises(node.destination, live)  # the selection itself can give none, and the subject is still there then
                live.remove(argument_cells[0])
                joined = paths.part(operand, live, open_calls)
                if joined is None:
                    required.append(("arm", 0))
                else:
                    live = joined
                    completed.append(operand)
                    complete(operand)
            else:
                require(all(cell in live for cell in argument_cells), "Lower operands")
                # Walk up here. The lowering walked down from the root.
                require(action == "pass" or (action == "tail") == (self_tail(nodes, operand) or last and not top and node.callee != f and last_place(nodes, operand)), "Lower kind of edge")
                expected = operand if node.op == "call" else enclosing[operand]
                require((open_calls or [0])[-1] == expected, "Lower call set")
                if action == "tail":
                    completed.append(operand)
                    jumping = operand
                    mark = arms.after(nodes, operand)
                    # Those of an inner site go first. The variables of one head go from the last cell to the first.
                    binders_left = sorted(live & paths.names.keys(), key=lambda cell: (-paths.names[cell][0], cell))
                    required.extend(() if mark is None else (mark,))
                    required.append(("jump" if node.callee == f else "hand", operand))
                    required.extend(("release", j) for j in range(parameters))
                    required.extend(("release", cell) for cell in binders_left)
                elif action == "step":
                    require(node.op not in arms.CARRIERS, "Lower let has no event")
                    if node.op == "local":
                        require(node.binding in live, "Lower read binding")
                        # Another variable can have been in this cell before, and one of another path comes after it.
                        require(not node.binder_site or paths.names.get(node.binding) == (node.binder_site, arms.arm_read(nodes, operand)),
                                "Lower read of another variable")
                    completed.append(operand)
                    if node.op != "call":
                        rises(node.destination, live)
                        live.add(node.destination)
                        complete(operand)
                        required.extend(("release", cell) for cell in argument_cells)
                else:
                    require(action == "pass" and node.op == "call" and completed[-1:] == [operand],
                            "Lower O5 after call send")
                    open_calls.pop()
                    live.difference_update(argument_cells)
                    rises(node.destination, live)
                    live.add(node.destination)
                    complete(operand)
    ended = not live if jumping in given else live == set(range(parameters)) if jumping else returned and not live
    require(ended and not paths.open and not open_calls and not required and tuple(completed) == definition.sites,
            "Lower complete definition")


def form(definitions, nodes, instructions, cell_counts, e2=False, last=False):
    check_arities(definitions, nodes, "Form", e2)
    require(len(cell_counts) == len(instructions) == len(definitions), "Form definition count")
    for f, (definition, code, count) in enumerate(zip(definitions, instructions, cell_counts)):
        parameters = len(definition.parameters)
        require(count == definition.cells and 0 < count <= ARRAY_LIMIT, "Form cells")
        again = arms.tail_calls(f, definition, nodes)
        given = handed_over(f, definition, nodes, f == 0, last)
        silent = arms.gone(nodes, again | given)
        releases = tuple(("release", j) for j in reversed(range(parameters)))
        finish = path_tail(definition, top=f == 0, jumps=definition.root in silent)
        if definition.root not in silent:
            finish = (("move" if f == 0 else "return", nodes[definition.root].destination), *releases, *finish)
        require(code[-len(finish):] == finish, "Form result and parameter releases")
        arms.check_endings(nodes, again, silent, code, releases, finish, given)
        stack = []
        starts = {}
        reads = []
        for i in definition.sites:
            node = nodes[i]
            require(node.definition == f, "Form definition")
            if node.op == "let":
                require(len(node.args) == 2 and node.destination == nodes[node.args[1]].destination,
                        "Form let destination")
            elif node.op in arms.PARTING:
                arms.check_cells(nodes, i)
            if node.op == "local":
                if node.binder_site:
                    require(0 < node.binder_site < len(nodes), "Form binder site")
                    reads.append(i)
                else:
                    require(0 <= node.binding < parameters, "Form binding")
            arity = len(node.args)
            if arity:
                require(tuple(stack[-arity:]) == node.args, "Form operands")
                del stack[-arity:]
            starts[i] = starts[node.args[0]] if arity else i
            stack.append(i)
        require(stack == [definition.root], "Form stack")
        cells, variables, planned = arms.places(definition, nodes)
        for i in definition.sites:
            node = nodes[i]
            require(node.destination == cells[i], "Form destination")
            require(arms.variables_of(node) == variables.get(i, ()), "Form binder slots")
        require(planned == count, "Form cells")
        for i in reads:
            body = arms.scope(nodes, i)
            require(nodes[nodes[i].binder_site].definition == f and body, "Form binder site")
            require(starts[body] <= i <= body, "Form binder scope")


def checked_sum(left, right):
    require(0 <= left <= ARRAY_LIMIT - right, "Form storage bound overflow")
    return left + right


def longest(weights, edges, after=None, depth=DEPTH):
    """For each definition, the largest sum of each weight over a chain of at most `depth` live frames that starts there.

    `after`: for each definition, those that can have its place in the chain, itself among them, since a call that is handed over adds no frame."""
    after = after or [(f,) for f in range(len(weights))]

    def settled(chain):
        return [tuple(max(chain[g][j] for g in turns) for j in range(len(weights[f]))) for f, turns in enumerate(after)]
    chain = settled(weights)  # one live frame
    for _ in range(depth - 1):
        longer = settled([tuple(checked_sum(own, max((chain[g][j] for g in callees), default=0))
                                for j, own in enumerate(weight)) for weight, callees in zip(weights, edges)])
        if longer == chain:
            break
        chain = longer
    return chain


def frames(definitions, nodes, last):
    """For each definition the callees that get a frame while its own waits, and the definitions that its frame can go on to. If the edition's code
    hands calls over, one more row at the end is the entry as an ordinary definition: `root` keeps its frame, so its last calls count as calls."""
    edges = []
    for f, definition in enumerate(definitions):
        again = arms.tail_calls(f, definition, nodes)
        edges.append({nodes[i].callee for i in definition.sites if nodes[i].op == "call" and i not in again})
    if not last:
        return edges, None
    called = lambda f: f or len(definitions)
    rows = [*range(len(definitions)), 0]
    given = [frozenset() if k == 0 else arms.last_calls(f, definitions[f], nodes) for k, f in enumerate(rows)]
    waits = []
    for k, f in enumerate(rows):
        ends = arms.tail_calls(f, definitions[f], nodes) | given[k]
        waits.append({called(nodes[i].callee) for i in definitions[f].sites if nodes[i].op == "call" and i not in ends})
    after = []
    for k in range(len(rows)):
        met, new = {k}, [k]
        while new:
            more = {called(nodes[i].callee) for i in given[new.pop()]} - met
            met |= more
            new.extend(more)
        after.append(tuple(sorted(met)))
    return waits, after


def subjects(definitions, nodes, last=False, depth=DEPTH):
    """How many subjects of analyses can run at once. One is open from its analysis's start to the selection, so not while a path runs."""
    nesting = [0] * len(nodes)
    for definition in definitions:
        for i in definition.sites:
            node = nodes[i]
            nesting[i] = max((nesting[child] + (node.op == arms.OP and nodes[child].position == 1) for child in node.args), default=0)
    weights = [(nesting[definition.root],) for definition in definitions]
    return longest(weights + weights[:1] * last, *frames(definitions, nodes, last), depth)[0][0]


def storage(definitions, nodes, last=False, depth=DEPTH):
    """Local needs, then the largest sum of them over at most `depth` live frames.

    A self tail call keeps its frame, so it is no edge here. Every other call is
    one, also in tail position and also to the same definition. In E4 a call in
    tail position is an edge of the entry alone (frames).
    """
    nesting = [(0, 0)] * len(nodes)
    weights = []
    for definition in definitions:
        for i in definition.sites:
            node = nodes[i]
            sets = max((nesting[child][0] for child in node.args), default=0)
            positions = max((nesting[child][1] for child in node.args), default=0)
            if node.op == "call":
                sets = checked_sum(sets, 1)
                positions = checked_sum(positions, len(node.args))
            nesting[i] = (sets, positions)
        weights.append((definition.cells, *nesting[definition.root]))
    chain = longest(weights + weights[:1] * last, *frames(definitions, nodes, last), depth)
    terms = [dict(cells=own[0], sets=own[1], positions=own[2], ticket_chain=total[0], set_chain=total[1],
                  position_chain=total[2]) for own, total in zip(weights, chain)]
    entry = terms[0]
    return dict(T=checked_sum(entry["ticket_chain"], 1), entry_cells=entry["cells"], nonframe=1,
                arguments=entry["position_chain"], set_bound=entry["set_chain"],
                position_bound=entry["position_chain"], override=None, set_override=None,
                position_override=None, bounds={d.name: t for d, t in zip(definitions, terms)})


def c_string(value):
    """A name of E1 or E2 stands as it is. E3 also has others, and what could end the text, the row or the array is written in octal."""
    if value is None:
        return "NULL"
    return '"' + re.sub(r"[^A-Za-z0-9_. -]", lambda x: "".join("\\%03o" % b for b in x[0].encode("utf-8")), value) + '"'


def listed(node, e2):
    """Does the row name an array of children? In E2 it is the only place that names them."""
    return node.op == "call" or e2 and bool(node.args)


def row(definitions, i, node, e2=False, e3=False):
    definition = definitions[node.definition].name
    callee = definitions[node.callee].name if node.callee is not None else None
    children = node.args if not e2 and node.op in {"add", "sub", "let"} else (0, 0)
    args = f"args_{i}" if listed(node, e2) else "NULL"
    formals = f"formals_{node.callee}" if node.op == "call" else "NULL"
    columns = (c_string(node.occ), c_string(definition + "." + node.occ), c_string(node.literal),
               node.op.upper(), *children, node.parent, node.position, c_string(definition),
               c_string(callee), len(node.args), node.binding, node.destination, args, formals, node.binder_site,
               *((*("%d" % n if n < 1 << 63 else "%du" % n for n in node.tag or (0, 0)),  # C reads a plain number as signed
                  f"arms_{i}" if node.binders else "NULL", f"heads_{i}" if node.heads else "NULL") if e3 else ()))
    return "{" + ",".join(str(column) for column in columns) + "},"


def verify_wrapper_order(entry, nodes, code, last=False):
    """Check the ordinary entry path directly against resolved positions.

    A-1c: when the definition calls itself in tail position, its body head follows the close, that call is paid
    with tail and no pass, and the jump follows the formals' releases. That path returns no value. If no other path does,
    no normal end follows. With `last` the same holds for a call of another definition there, which is handed over."""
    actual = iter(code)
    end = object()
    again = arms.tail_calls(nodes[entry.root].definition, entry, nodes)
    ends = {i: "jump" for i in again}
    if last:
        ends.update((i, "hand") for i in entry.sites if nodes[i].callee != nodes[i].definition and last_place(nodes, i))

    def expect(action, cell=0):
        require(next(actual, None) == (action, cell), "Print entry wrapper order")

    parameters = range(len(entry.parameters))
    for j in parameters:
        expect("receive", j)
    expect("close")
    if again:
        expect("body")

    # A cursor per active site. Open before children, transfer after the send,
    # and bind only between a let's value and body. The cursors that are left
    # when a path jumps name what it must release. No value comes back from it
    # up to the arm or the root.
    stack = [(entry.root, 0)]
    remaining = len(entry.sites)
    valued = True
    while stack:
        i, position = stack[-1]
        node = nodes[i]
        if position == 0:
            require(remaining > 0, "Print entry wrapper sites")
            remaining -= 1
        if node.op == "call" and position == 0:
            expect("open", i)
        if position < len(node.args):
            if node.op == "let" and position == 1:
                expect("bind", i)
            elif node.op == arms.OP:
                if position == 0:
                    expect("enter", i)
                elif position == 1:
                    expect("select", i)
                elif valued and position - 2 < len(node.binders):
                    expect("release", node.binders[position - 2])
                valued = True
                if position:
                    expect("arm", position - 1)
            stack[-1] = (i, position + 1)
            stack.append((node.args[position], 0))
            continue
        stack.pop()
        if node.op == "let":
            if valued:
                expect("release", node.binding)
        elif node.op == arms.OP:
            if position == 1:
                expect("select", i)
            else:
                if valued and position - 2 < len(node.binders):
                    expect("release", node.binders[position - 2])
                expect("join", i)
            valued = True
        else:
            expect("tail" if i in ends else "step", i)
            if node.op == "call":
                if i not in ends:
                    expect("pass", i)
                    continue
                valued = False
                for outer, reached in reversed(stack):
                    if nodes[outer].op == "let":
                        expect("release", nodes[outer].binding)
                    elif reached - 2 < len(nodes[outer].binders):
                        expect("release", nodes[outer].binders[reached - 2])
                for j in reversed(parameters):
                    expect("release", j)
                expect(ends[i], i)
            else:
                for child in reversed(node.args):
                    expect("release", nodes[child].destination)

    require(remaining == 0, "Print entry wrapper sites")
    if valued:
        expect("return", nodes[entry.root].destination)
        for j in reversed(parameters):
            expect("release", j)
        expect("finish")
    for action in ("stop", "fault"):
        expect(action)
    expect("sweep", entry.cells)
    for action in ("abandon", "stopped_return", "end"):
        expect(action)
    require(next(actual, end) is end, "Print entry wrapper order")


def print_check(definitions, nodes, instructions, metadata, rows, bodies, entry_wrapper=None, e2=False, e3=False, drivers=None):
    check_arities(definitions, nodes, "Print", e2)
    require(len(nodes) == len(rows) and len(bodies) == len(instructions) == len(definitions), "Print count")
    arrays = {}
    branches = {}
    tags = {}
    heads = {}
    for line in metadata:
        if found := arms.read_tags(line):
            require(found[0] not in tags, "Print tags twice")
            tags[found[0]] = found[1]
            continue
        if found := arms.read_heads(line, tags):
            require(found[0] not in heads, "Print heads twice")
            heads[found[0]] = found[1]
            continue
        if table := arms.read_table(line):
            require(table[0] not in branches, "Print arms twice")
            branches[table[0]] = table[1]
            continue
        declaration = re.fullmatch(r"static const (?:size_t |char \*const )(\w+)\[\]=\{([^{}]+)\};", line)
        require(declaration and declaration[1] not in arrays, "Print array declaration")
        arrays[declaration[1]] = declaration[2].split(",")
    identities = set()
    widths = {}
    for i, (node, line) in enumerate(zip(nodes, rows)):
        require(line.startswith("{") and line.endswith("},"), "Print initializer")
        columns = line[1:-2].split(",")
        require(len(columns) == (20 if e3 else 16), "Print fields")
        definition = definitions[node.definition]
        if e3:
            wanted = [(place.tags, place.cell, "NULL" if place.variable is None else c_string(arms.variable_name(definition.name, r, place.variable)))
                      for r, head in enumerate(node.heads) for place in head]
            require((node.op == arms.RULES) == bool(node.heads) and columns[19] == (f"heads_{i}" if node.heads else "NULL")
                    and heads.pop(i, []) == wanted and (not node.heads or node.tag == (len(definition.parameters), len(node.args))), "Print heads")
            require((node.op in ("case", *arms.PARTING)) == (len(node.tag) == 2)
                    and tuple(int(x.removesuffix("u")) for x in columns[16:18]) == (node.tag or (0, 0)), "Print tag")
            site = definition.name + "." + node.occ
            wanted = [(j, cell, c_string(arms.binder_name(site, k))) for k, (j, cell) in enumerate(zip(node.alternatives, node.binders))]
            require(columns[18] == (f"arms_{i}" if wanted else "NULL") and branches.pop(i, []) == wanted
                    and (node.op != arms.OP or node.tag[1] == len(node.binders) == len(node.alternatives)), "Print arms")
        require(columns[:4] == [c_string(node.occ), c_string(definition.name + "." + node.occ),
                               c_string(node.literal), node.op.upper()], "Print identity")
        identity = (columns[8], columns[0])
        require((identity in identities) == bool(node.same) and (node.occ == "entry") == (i == 0)
                and (node.op == "entry") == (i == 0)
                and definition.name + "." + node.occ not in definition.parameters,
                "Print site identity")
        identities.add(identity)
        children = node.args if not e2 and node.op in {"add", "sub", "let"} else (0, 0)
        require(columns[4:9] == [*map(str, (*children, node.parent, node.position)), c_string(definition.name)]
                and columns[10:13] == list(map(str, (len(node.args), node.binding, node.destination)))
                and columns[15] == str(node.binder_site),
                "Print roles")
        if node.op == "call":
            callee = definitions[node.callee]
            require(columns[9] == c_string(callee.name)
                    and arrays.get(columns[13]) == list(map(str, node.args))
                    and arrays.get(columns[14]) == [c_string(p) for p in callee.parameters], "Print call roles")
            widths[i] = (len(arrays[columns[13]]), len(arrays[columns[14]]))
        elif listed(node, e2):
            require([columns[9], columns[14]] == ["NULL"] * 2
                    and arrays.get(columns[13]) == list(map(str, node.args)), "Print ordered children")
        else:
            require([columns[9], *columns[13:15]] == ["NULL"] * 3, "Print noncall roles")
    require(not branches, "Print arms of no analysis")
    require(not heads, "Print heads of no rules")
    receives = {}
    passes = {}
    plan = arms.groups(definitions, nodes, entry_wrapper is not None) if drivers is not None else NO_GROUPS
    for f, (code, body) in enumerate(zip(instructions, bodies)):
        receives[f], sent = verify_body(f, definitions[f], nodes, code, body, f == 0, plan)
        passes.update(sent)
    # A definition, also the entry, can call the entry as an ordinary function.
    # Its wrapper is checked separately when printed, unlike the top-level root.
    jumps = frozenset().union(*(arms.tail_calls(f, definition, nodes) for f, definition in enumerate(definitions)))
    if any(nodes[i].callee == 0 for i in widths if i not in jumps):
        require(entry_wrapper is not None, "Print entry wrapper")
        verify_wrapper_order(definitions[0], nodes, entry_wrapper[0], drivers is not None)
        receives[0], _ = verify_body(0, definitions[0], nodes, *entry_wrapper, False, plan)
    verify_drivers(nodes, plan, drivers or {}, entry_wrapper is not None)
    for i, (positions, formals) in widths.items():
        callee = nodes[i].callee
        taken = len(definitions[callee].parameters) if i in jumps else receives[callee]
        require(positions == formals == passes.get(i) == taken, "Print transfer arity")


def verify_drivers(nodes, plan, drivers, called):
    """Read each driver back. It calls the definition that the site names, with this site's number, for every site that can hand over to a member
    of its group and for every call of a member that can hand over. The sites are looked up in the nodes here, not taken from the plan."""
    groups, handing = plan
    require(drivers.keys() == {g.number for g in groups.values()}, "Print drivers")
    for number, lines in drivers.items():
        members = {f for f, g in groups.items() if g.number == number}
        closing = DRIVER[2:]
        room = max(len(node.args) for i, node in enumerate(nodes) if node.op == "call" and node.callee in members and not self_tail(nodes, i)
                   and (node.callee in handing or last_place(nodes, i) and (node.definition or called)))
        require(lines[:4] == [*driver_opening(number, room), DRIVER[1]] and tuple(lines[-len(closing):]) == closing, "Print driver")
        ways = {}
        for n, line in enumerate(lines[4:-len(closing)]):
            way = _WAY.fullmatch(line)
            require(way and bool(way[1]) == bool(n) and way[2] == way[4] and int(way[2]) not in ways, "Print way of a driver")
            ways[int(way[2])] = int(way[3])
        due = {}
        for i, node in enumerate(nodes):
            if node.op != "call" or node.callee not in members or self_tail(nodes, i):
                continue
            if node.callee in handing or node.callee != node.definition and last_place(nodes, i) and (node.definition or called):
                due[i] = node.callee
        require(ways == due, "Print ways of a driver")


def literal_roots(program, definitions, nodes):
    """The literal sites in the written order of definitions and sites, also in definitions that nothing calls.

    The numbers of the sites follow the tree and the sorted names. The pool follows this order instead."""
    number = {(definitions[node.definition].name, node.occ): i for i, node in enumerate(nodes) if not node.same}
    return [number[name, occ] for name, definition in program["definitions"].items()
            for occ, item in definition["sites"].items() if item[0] == "literal"]


def print_roots(line, program, definitions, nodes):
    """Read the printed array back against the written program."""
    declaration = re.fullmatch(r"static const size_t written\[\]=\{([0-9,]*)\};", line)
    require(declaration, "Print written literals")
    left = iter(declaration[1].split(","))
    for name, definition in program["definitions"].items():
        for occ, item in definition["sites"].items():
            if item[0] != "literal":
                continue
            i = int(next(left, "") or 0)
            node = nodes[i]
            require(i and not node.same and (definitions[node.definition].name, node.occ, node.op, node.literal)
                    == (name, occ, "literal", item[1]), "Print written literals order")
    require(list(left) == ["0"], "Print written literals count")


def print_first(line, nodes):
    """Read the printed array of the first copies back. Each node of one site names the same one, the first."""
    declaration = re.fullmatch(r"static const size_t first\[\]=\{([0-9,]+)\};", line)
    require(declaration, "Print first copies")
    numbers, known = [int(x) for x in declaration[1].split(",") if x], {}
    require(numbers == [known.setdefault((node.definition, node.occ), i) for i, node in enumerate(nodes)], "Print first copies of each site")


def choice_faults(nodes):
    """How many case sites name no built-in choice, or an alternative that it lacks. Each is a ground of its own.

    In E3 program_grounds has counted them all before the lowering, and a site with a tag has none."""
    return sum(node.choice[1] >= CHOICES.get(node.choice[0], 0) for node in nodes if node.op == "case" and not node.tag)


# The emitted C subset has one spelling for each unsigned decimal operand.
# In particular, a leading zero would select C's octal grammar.
DECIMAL = r"(0|[1-9][0-9]*)"
# The driver of a group (arms.Group). A member hands a call over by leaving its site in `handed`, its arguments in `pass`, and nothing in its own
# frame. The number that a definition gets is the one of the site, and it refuses another site's call (a1_receive).
DRIVER = ("static __attribute__((noinline,unused)) bool group_{0}(run *r,activation *caller,size_t call,cell *given) {{\ncell pass[{1}];\na1_carry(r,call,given,pass,{1});", "do {",
          "else return a1_lost(r);", "} while((call=r->handed));", "return true; }")
_WAY = re.compile(rf"(else )?if\(call=={DECIMAL}\) \{{ if\(!definition_{DECIMAL}\(r,caller,{DECIMAL},pass\)\) return false; \}}")
NO_GROUPS = {}, frozenset()


def driver_opening(number, room):
    """The array for the arguments lies here, with room for the widest call, so the caller that waits has only its own. a1_carry fills all of it.
    An initializer here would be all zeros, and GCC 16.2 writes those in a loop from 7 places on and by a call of memset from 11 on. The check of the
    image refuses both."""
    return DRIVER[0].format(number, room).split("\n")


def print_driver(group):
    ways = (f"if(call=={i}) {{ if(!definition_{f}(r,caller,{i},pass)) return false; }}" for i, f in group.ways)
    return [*driver_opening(group.number, group.room), DRIVER[1], *("else " * bool(n) + way for n, way in enumerate(ways)), *DRIVER[2:]]


def called_through(node, plan):
    """The function that a waiting call calls."""
    groups, handing = plan
    return f"group_{groups[node.callee].number}" if node.callee in handing else f"definition_{node.callee}"


# Only E2 has a definition without parameters. Nothing can call it.
UNUSED = "(void)pass;"


def body_forms(f, cells, top, parameters):
    """The checker's complete grammar for one printed body."""
    bad = "M1_INVALID" if top else "false"
    opening = (("static __attribute__((noinline)) m1_status root(run *r) {",
                f"cell frame[{cells}]={{0}}; activation f={{.cells=frame}};") if top else
               (f"static __attribute__((noinline,unused)) bool definition_{f}(run *r,activation *caller,size_t call,cell *pass) {{",
                f"cell frame[{cells}]={{0}};",
                "activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};"))
    patterns = {
        "helper": rf"if\(!a1_(open|step|return|move|bind|tail|jump)\(r,&f,{DECIMAL}\)\) goto stop;",
        "receive": rf"if\(!a1_receive\(r,&f,{DECIMAL},pass\+{DECIMAL}\)\) return false;",
        "copies": r"\{ cell pass\[" + DECIMAL + r"\]=\{([^{}]+)\};",
        "clear": r"frame\[" + DECIMAL + r"\]=\(cell\)\{0\};",
        "copies with the spare": r"\{ cell pass\[" + DECIMAL + r"\]=\{([^{}]+)((?:,\{NULL,0,0\})+)\};",
        "hand": rf"if\(!a1_hand\(r,&f,{DECIMAL},pass\)\) goto stop;",
        "clear by the spare": r"frame\[" + DECIMAL + r"\]=pass\[" + DECIMAL + r"\];",
        "fill": r"A1_GUARD\(stack_call,fill\(\);\)",
        "invoke": rf"if\(!((?:definition|group)_{DECIMAL})\(r,&f,{DECIMAL},pass\)\) goto stop; \}}",
        "release": rf"if\(!a1_release\(r,&f,{DECIMAL},false\)\) return {bad};",
        "sweep": rf"for\(size_t i={DECIMAL};i-->0;\) if\(!a1_release\(r,&f,i,true\)\) return {bad};",
    }
    if not top and not parameters:
        opening += (UNUSED,)
    boundaries = {"body:": "body", "stop:": "stop", f"if(r->fault) return {bad};": "fault",
                  "a1_abandon(r,&f);": "abandon", "}": "end"}
    if top:
        boundaries.update({
            "if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }": "project",
            "if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;": "release_projection",
            "return M1_DONE;": "finish",
            "if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }": "cleanup_projection",
            "return a1_project(r)?M1_DONE:M1_INCOMPLETE;": "stopped_project",
        })
    else:
        boundaries.update({"return true;": "finish", "return false;": "stopped_return",
                           "a1_close(r,&f);": "close"})
    return opening, boundaries, {name: re.compile(pattern) for name, pattern in patterns.items()}


def verify_body(f, definition, nodes, code, body, top, plan=NO_GROUPS):
    opening, boundaries, forms = body_forms(f, definition.cells, top, len(definition.parameters))
    lines = iter(body)
    branch = arms.opening(definition, nodes)
    paths = arms.Text() if branch else None
    require(all(next(lines, None) == line for line in (*opening, *branch)), "Print opening")
    require(("sweep", definition.cells) in code, "Print frame dimension")
    decoded = []
    received = 0
    sent = {}
    for line in lines:
        if paths and (step := paths.read(line)):
            decoded.append(step)
        elif item := forms["receive"].fullmatch(line):
            require(int(item[1]) == int(item[2]) == received, "Print receive slot")
            decoded.append(("receive", received))
            received += 1
        elif item := forms["release"].fullmatch(line):
            decoded.append(("release", int(item[1])))
        elif item := forms["sweep"].fullmatch(line):
            decoded.append(("sweep", int(item[1])))
        elif line in boundaries:
            decoded.append((boundaries[line], 0))
        elif item := forms["hand"].fullmatch(line):
            decoded.append(("hand", int(item[1])))
            require(not top and next(lines, None) == "return true;", "Print end after a call is handed over")
        elif item := forms["helper"].fullmatch(line):
            action, i = item[1], int(item[2])
            decoded.append((action, i))
            if action == "jump":
                # The transfer and its one target. No pass array is in scope.
                require(next(lines, None) == "goto body;", "Print jump target")
                continue
            if action not in ("step", "tail"):
                continue
            require(i < len(nodes) and nodes[i].definition == f, "Print step")
            node = nodes[i]
            if action == "tail":
                require(node.op == "call" and (node.callee == f or not top and f in plan[1] and last_place(nodes, i)), "Print tail callee")
                sent[i] = len(node.args)
                continue
            if node.op != "call":
                continue
            # Consume O5 as a contiguous sequence immediately after the send.
            through, spare = called_through(node, plan), len(branch)
            array = forms["copies with the spare" if spare else "copies"].fullmatch(next(lines, ""))
            require(array and (not spare or array[3] == ",{NULL,0,0}" * spare), "Print O5 copy")
            cells = array[2].split(",")
            expected = [nodes[a].destination for a in node.args]
            require(int(array[1]) == len(cells) + spare and cells == [f"frame[{j}]" for j in expected],
                    "Print O5 positions")
            for j in expected:
                empty = forms["clear by the spare" if spare else "clear"].fullmatch(next(lines, ""))
                require(empty and [int(x) for x in empty.groups()] == [j, len(cells)][:1 + bool(spare)], "Print O5 clear")
            require(forms["fill"].fullmatch(next(lines, "")), "Print stack fill")
            call = forms["invoke"].fullmatch(next(lines, ""))
            require(call and call[1] == through and int(call[3]) == i, "Print O5 callee")
            sent[i] = len(cells)
            decoded.append(("pass", i))
        else:
            raise ValueError("Print instructions outside sequence")
    require(decoded == list(code), "Print instructions")
    return received, sent


def print_body(f, definition, nodes, code, top, plan=NO_GROUPS):
    if top:
        lines = ["static __attribute__((noinline)) m1_status root(run *r) {",
                 f"cell frame[{definition.cells}]={{0}}; activation f={{.cells=frame}};"]
        bad = "M1_INVALID"
    else:
        lines = [f"static __attribute__((noinline,unused)) bool definition_{f}(run *r,activation *caller,size_t call,cell *pass) {{",
                 f"cell frame[{definition.cells}]={{0}};",
                 "activation f={.cells=frame,.number=r->activation,.origin={call,r->im->visits[call],r->prefix},.caller=caller,.call=call,.bound=r->prefix,.level=caller->level+1};"]
        if not definition.parameters:
            lines.append(UNUSED)
        bad = "false"
    tail = {
        "project": "if(!a1_project(r)) { if(r->transport_stop || r->resource) goto stop; return M1_INVALID; }",
        "release_projection": "if(!a1_release(r,&f,SIZE_MAX,false)) return M1_INVALID;",
        "finish": "return M1_DONE;" if top else "return true;",
        "body": "body:",
        "stop": "stop:",
        "fault": f"if(r->fault) return {bad};",
        "abandon": "a1_abandon(r,&f);",
        "cleanup_projection": "if(r->transport_stop || r->resource) { if(!a1_release(r,&f,SIZE_MAX,true)) return M1_INVALID; return M1_INCOMPLETE; }",
        "stopped_project": "return a1_project(r)?M1_DONE:M1_INCOMPLETE;",
        "stopped_return": "return false;",
        "end": "}",
    }
    lines.extend(arms.opening(definition, nodes))
    for action, i in code:
        if action in arms.TEXT:
            lines.append(arms.text(action, i))
        elif action in {"open", "step", "return", "move", "bind", "tail", "jump"}:
            lines.append(f"if(!a1_{action}(r,&f,{i})) goto stop;")
            if action == "jump":
                lines.append("goto body;")
        elif action == "hand":
            lines.extend((f"if(!a1_hand(r,&f,{i},pass)) goto stop;", "return true;"))
        elif action == "receive":
            lines.append(f"if(!a1_receive(r,&f,{i},pass+{i})) return false;")
        elif action == "close":
            lines.append("a1_close(r,&f);")
        elif action == "release":
            lines.append(f"if(!a1_release(r,&f,{i},false)) return {bad};")
        elif action == "sweep":
            lines.append(f"for(size_t i={i};i-->0;) if(!a1_release(r,&f,i,true)) return {bad};")
        elif action == "pass":
            node = nodes[i]
            cells = [f"frame[{nodes[a].destination}]" for a in node.args]
            # In a body with a choice the array has a last cell that stays empty, and it empties the others. GCC -O0 would keep 32 bytes of the
            # frame for each `(cell){0}`, also in paths that exclude each other. It keeps one array for all calls, if each has two cells or more.
            # The last cell is written in full. With a cell left out or `{0}` GCC clears the whole array first: from 7 cells on in a loop,
            # from 11 on by a call of memset, and the check of the image refuses both.
            through, spare = called_through(node, plan), len(arms.opening(definition, nodes))
            lines.append(f"{{ cell pass[{len(cells) + spare}]={{{','.join(cells)}{',{NULL,0,0}' * spare}}};")
            lines.extend(cell + (f"=pass[{len(cells)}];" if spare else "=(cell){0};") for cell in cells)
            lines.append("A1_GUARD(stack_call,fill();)")
            lines.append(f"if(!{through}(r,&f,{i},pass)) goto stop; }}")
        else:
            lines.append(tail[action])
    return lines


def cell_names(definition, nodes, top):
    """What a fault calls each cell. A temporary has its number in its group. The cell of a variable has the variable's name. Paths that exclude
    each other can have several variables in one cell. Such a cell is called d.cell.N, by its number in the frame. That is no variable: one of a
    let has a single dot in its name, one of an arm ends in b and a number, and one of a rule has r and a number in the middle."""
    names = [[] for _ in range(definition.cells)]
    names[:len(definition.parameters)] = [[name] for name in (("root",) if top else definition.parameters)]
    prefix = "" if top else definition.name + "."
    for i in definition.sites:
        node = nodes[i]
        if node.op == "let":
            names[node.binding].append(definition.name + "." + node.occ)
        for k, cell in enumerate(node.binders):
            names[cell].append(arms.binder_name(definition.name + "." + node.occ, k))
        for r, head in enumerate(node.heads):
            for place in head:
                if place.variable is not None:
                    names[place.cell].append(arms.variable_name(definition.name, r, place.variable))
    first = min(nodes[i].destination for i in definition.sites)
    names[first:] = [[f"{prefix}t{j}"] for j in range(1, definition.cells - first + 1)]
    return [name[0] if len(name) == 1 else f"{definition.name}.cell.{cell}" for cell, name in enumerate(names)]


def print_diagnostics(definitions, nodes):
    entry = cell_names(definitions[0], nodes, top=True)
    lines = ["const char *a1_empty(size_t i,bool read) {"]
    for j, name in enumerate(entry):
        lines.append(f'if(i=={j}) return read?{c_string("empty read source " + name)}:{c_string("empty " + name)};')
    lines.extend(['return read?"empty read source projection":"empty projection"; }',
                  "const char *a1_full(size_t i) {"])
    for j, name in enumerate(entry):
        lines.append(f'if(i=={j}) return {c_string("full destination " + name)};')
    lines.append('return "full destination projection"; }')
    calls = {}
    for i, node in enumerate(nodes):
        if node.op == "call":
            calls.setdefault(node.callee, []).append(i)
    lines.append("const char *a1_cell_name(size_t call,size_t i,bool read) {\nif(i==SIZE_MAX) return a1_empty(i,read);\nswitch(call) {")
    names = {f: cell_names(definitions[f], nodes, top=False) for f in calls}
    for f, sites in calls.items():
        lines.extend(f"case {i}:" for i in sites)
        for j, name in enumerate(names[f]):
            lines.append(f'if(i=={j}) return read?{c_string("empty read source " + name)}:{c_string("empty " + name)};')
        lines.append("break;")
    lines.extend(["} return a1_empty(i,read); }", "const char *a1_cell_full(size_t call,size_t i) {",
                  "if(i==SIZE_MAX) return a1_full(i);", "switch(call) {"])
    for f, sites in calls.items():
        lines.extend(f"case {i}:" for i in sites)
        for j, name in enumerate(names[f]):
            lines.append(f'if(i=={j}) return {c_string("full destination " + name)};')
        lines.append("break;")
    lines.append("} return a1_full(i); }")
    return lines


def _capture(raw, data):
    from resolution_capture import Trace
    require(not program_grounds(data), "capture of a program that its image only reports")
    trace = Trace(raw, data)
    written = _read(data, True, trace)
    definitions, nodes, order = _resolve(written, trace)
    arms.check_source(written, definitions, nodes)
    return trace.freeze(written, definitions, nodes, order)


def capture_graph(raw):
    """Resolution only. No pricing, lowering, emission or validation claim."""
    data = decode(raw)
    check_profile(data)
    return _capture(raw, data)


def emit(raw, mode, plant=None, keep=None, depth=DEPTH):
    """`keep` gets the bytes of the build's own record, if this program has one. The manifest has its digest, or why there is none."""
    return _emit(raw, mode, plant, None, keep, depth)


def emit_with_capture(raw, mode, sink):
    """Publish the resolved input only after successful rendering."""
    require(callable(sink), "capture sink")
    return _emit(raw, mode, None, sink)


def lowered(raw):
    """What `resolve` gives for this start, or None if its image can only report."""
    data = decode(raw)
    return None if program_grounds(data) else resolve(read(data))


def choice_columns(data, grounds):
    """What an E3 image knows of the choices: the arrays, and their columns in `image`."""
    pairs = choices.declarations(data)
    names = choices.Names(pairs)
    pair = lambda name, count: f'{{{c_string(name)},"{count}"}},'
    spoiled = sorted(names.spoiled, key=lambda name: name.encode("utf-8"))
    # One more element in each array, so that none is empty.
    arrays = ["static const m1_choice declared[]={" + "".join(pair(*p) for p in pairs) + "{NULL,NULL}};",
              "static const m1_choice choices[]={" + "".join(pair(c.name, c.count) for c in names.choices) + "{NULL,NULL}};",
              "static const char *const spoiled[]={" + "".join(c_string(name) + "," for name in spoiled) + "NULL};"]
    report = "{NULL,NULL}"
    if len(grounds) == 1:
        ground, = grounds
        # The offer gives the program's name. No name in a start has a control character, so this one is found once.
        body = dict(ground.extras, category=ground.category, cause=ground.cause, detail=ground.cause, locus=ground.locus,
                    phase="pre-entry", subject=dict(kind="program", program="\0"))
        halves = json.dumps(body, sort_keys=True, ensure_ascii=False, separators=(",", ":")).split('"\\u0000"')
        require(len(halves) == 2, "Print report")
        report = "{" + ",".join(map(c_string, halves)) + "}"
    return arrays, ["declared", str(len(pairs)), "choices", str(len(names.choices)), "spoiled", str(len(spoiled)), report, "NULL"]  # no site has two nodes


def report_only(raw, data, mode, grounds):
    """The image of an E3 program with a ground. It checks its offer and counts the offer's grounds as every image does. It has no
    body: its nodes are the written sites in order, for a selection, a stop's target and the roots of the literals."""
    profile, program = data["context"]["descriptors"]["profile"], data["program"]
    require(profile in E3_PROFILES and bool(grounds), "Report without a ground")
    entry = program["entry"]
    sites = [(name, occ, item) for name, d in program["definitions"].items() for occ, item in d["sites"].items()]
    line = lambda name, occ, op, literal=None: "{%s,%s,%s,%s,0,0,0,0,%s,NULL,0,0,0,NULL,NULL,0,0,0,NULL,NULL}," % (
        c_string(occ), c_string(name + "." + occ), c_string(literal), op, c_string(name))
    rows = [line(entry, "entry", "ENTRY")]
    for name, occ, item in sites:
        op = arms.OP if item[0] == arms.WRITTEN else item[1] if item[0] == "prim" else item[0]
        rows.append(line(name, occ, op.upper(), item[1] if op == "literal" else None))
    roots = [i for i, (_, _, item) in enumerate(sites, 1) if item[0] == "literal"]
    arrays, columns = choice_columns(data, grounds)
    subject = digest(a2_subject.record(data))
    image = [c_string(subject), c_string(profile), c_string(entry), c_string(program["definitions"][entry]["parameters"][0]),
             "nodes", str(len(rows)), "1", "loom_a1_tickets", "loom_a1_visits", "&loom_a1_projection", "NULL", "NULL", "0", "0",
             "written", str(len(roots)), str(len(grounds)), a2_subject.edition_name(profile)[1:], *columns, "NULL", "0", "NULL", "NULL", "0"]
    source = ("\n".join([
        '#include "a1.h"', "ticket loom_a1_tickets[1]={0};", f"uint64_t loom_a1_visits[{len(rows)}]={{0}};", "cell loom_a1_projection={0};",
        "static const size_t written[]={" + "".join(f"{i}," for i in roots) + "0};", *arrays, "static const node nodes[]={", *rows, "};",
        "static const image program={" + ",".join(image) + "};", "const image *a1_image(void) { return &program; }",
        "A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {",
        "volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })",
        "static __attribute__((noinline)) m1_status root(run *r) { (void)r; return M1_INVALID; }",
        "m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }",
        'const char *a1_empty(size_t i,bool read) { (void)i; return read?"empty read source projection":"empty projection"; }',
        'const char *a1_full(size_t i) { (void)i; return "full destination projection"; }',
        "const char *a1_cell_name(size_t call,size_t i,bool read) { (void)call; return a1_empty(i,read); }",
        "const char *a1_cell_full(size_t call,size_t i) { (void)call; return a1_full(i); }"]) + "\n").encode()
    return source, dict(actions=[], mode=mode, plant=None, flags=flags(mode, profile), descriptor=edition(profile), subject=subject,
                        profile=profile, source=digest(raw), generated=digest(source),
                        export=a2_export.NONE + "the program has a ground, so its image only reports", missing=[], guard="A1_GUARD",
                        limit=2**62 - 1, widths=dict(commit=64, visit=64, activation=64, formed=64, generation=32), T=1, entry_cells=1,
                        nonframe=1, arguments=0, set_bound=0, position_bound=0, override=None, set_override=None,
                        position_override=None, bounds={}, subject_bound=0)


def flags(mode, profile):
    later = ["-DLOOM_A2"] if profile in E2_PROFILES else ["-DLOOM_A2", "-DLOOM_A3", *(["-DLOOM_A4"] if profile in E4_PROFILES else [])] if profile in E3_PROFILES else []
    return ["-DLOOM_A1", f"-D{SELECTOR}={int(mode == 'development')}", *later]


def entry_called(definitions, nodes):
    """Does a call open a frame for the entry? Then it is printed as definition_0 too."""
    again = arms.tail_calls(0, definitions[0], nodes)
    return any(node.callee == 0 and i not in again for i, node in enumerate(nodes))


def check_choices(data, nodes):
    """The image goes by a choice's number, and the record of the program has its name. Both must be the same choice, also in the heads."""
    known = choices.Names(choices.declarations(data)).choices
    for node in nodes:
        pairs = [*zip(node.choice[:1], node.tag[:1]), *((name, number) for head in node.heads for place in head for name, (number, _) in zip(place.choices, place.tags))]
        require(all(0 <= number < len(known) and known[number].name == name for name, number in pairs) and (node.op != "case" or node.tag[1:] == node.choice[1:]), "Print choice by another name")


def _emit(raw, mode, plant, sink, keep=None, depth=DEPTH):
    require(mode in MODES and plant is None, "mode or part 1 plant")
    data = start(raw)
    profile = data["context"]["descriptors"]["profile"]
    e2 = profile in E2_PROFILES | E3_PROFILES
    check_profile(data)
    if sink is None and (grounds := program_grounds(data)):
        return report_only(raw, data, mode, grounds)
    identity = lambda: digest(encode(data["program"]) if a2_subject.edition_name(profile) == "E1" else a2_subject.record(data))
    if sink is None:
        definitions, nodes, order = resolve(read(data))
    else:
        subject = identity()
        frozen = _capture(raw, data)
        definitions, nodes, order = frozen.definitions, frozen.nodes, frozen.dependency_order
    missing = price(definitions, nodes, profile)
    e3, last = profile in E3_PROFILES, profile in E4_PROFILES  # E4 hands a call in last place over. The images of E1, E2 and E3 stay as they are
    code = lower(definitions, nodes, e2, last)
    verify_order(definitions, nodes, code, e2, last)
    form(definitions, nodes, code, tuple(d.cells for d in definitions), e2, last)
    bounds = storage(definitions, nodes, last, depth)
    if sink is None:
        subject = identity()
    entry = definitions[0]
    spelling = "".join("\\%03o" % b for b in profile.encode("utf8"))
    lines = ['#include "a1.h"', f'ticket loom_a1_tickets[{bounds["T"]}]={{0}};',
             f"uint64_t loom_a1_visits[{len(nodes)}]={{0}};", "cell loom_a1_projection={0};"]
    sets, positions = "NULL", "NULL"
    if bounds["set_bound"]:
        sets, positions = "loom_a1_sets", "loom_a1_positions"
        lines.extend([f'argument_set loom_a1_sets[{bounds["set_bound"]}]={{0}};',
                      f'producer loom_a1_positions[{bounds["position_bound"]}]={{0}};'])
    metadata = []
    for f in sorted({node.callee for node in nodes if node.op == "call"}):
        formals = ",".join(map(c_string, definitions[f].parameters))
        metadata.append(f"static const char *const formals_{f}[]={{{formals}}};")
    for i, node in enumerate(nodes):
        if listed(node, e2):
            args = ",".join(map(str, node.args))
            metadata.append(f"static const size_t args_{i}[]={{{args}}};")
        if node.binders:
            site = definitions[node.definition].name + "." + node.occ
            metadata.append(arms.table(i, node, [c_string(arms.binder_name(site, k)) for k in range(len(node.binders))]))
        if node.heads:
            owner = definitions[node.definition].name
            metadata.extend(arms.head_tables(i, node, [["NULL" if place.variable is None else c_string(arms.variable_name(owner, r, place.variable)) for place in head]
                                                       for r, head in enumerate(node.heads)]))
    rows = [row(definitions, i, node, e2, e3) for i, node in enumerate(nodes)]
    called = entry_called(definitions, nodes)
    plan = arms.groups(definitions, nodes, called) if last else NO_GROUPS
    bodies = [print_body(f, definition, nodes, code[f], f == 0, plan)
              for f, definition in enumerate(definitions)]
    drivers = {group.number: print_driver(group) for group in plan[0].values()} if last else None
    wrapper = None
    if called:
        ordinary = lower_body(0, entry, nodes, False, last)
        verify_definition(0, entry, nodes, ordinary, False, last)
        wrapper = ordinary, print_body(0, entry, nodes, ordinary, False, plan)
    print_check(definitions, nodes, code, metadata, rows, bodies, wrapper, e2, e3, drivers)
    columns = [c_string(subject), f'"{spelling}"', c_string(entry.name), c_string(entry.parameters[0]),
               "nodes", str(len(nodes)), str(bounds["T"]), "loom_a1_tickets", "loom_a1_visits",
               "&loom_a1_projection", sets, positions, str(bounds["set_bound"]), str(bounds["position_bound"])]
    if e2:
        # One more element, so that the array is never empty.
        roots = literal_roots(data["program"], definitions, nodes)
        metadata.append("static const size_t written[]={" + "".join(f"{i}," for i in roots) + "0};")
        print_roots(metadata[-1], data["program"], definitions, nodes)
        columns.extend(["written", str(len(roots)), str(choice_faults(nodes)), a2_subject.edition_name(profile)[1:]])
    if profile in E3_PROFILES:
        check_choices(data, nodes)
        arrays, more = choice_columns(data, ())
        metadata.extend(arrays)
        if any(node.same for node in nodes):
            metadata.append("static const size_t first[]={" + ",".join(str(node.same or i) for i, node in enumerate(nodes)) + "};")
            print_first(metadata[-1], nodes)
            more[-1] = "first"
        bounds["subject_bound"] = subjects(definitions, nodes, last, depth)
        operand = arms.screened(definitions, nodes)
        ruled = [d.root for d in definitions if nodes[d.root].op == arms.RULES]
        columns.extend([*more, "loom_a1_subjects" if bounds["subject_bound"] else "NULL", str(bounds["subject_bound"]), "NULL" if operand is None else
                        c_string("analysis as a live primitive operand at " + definitions[nodes[operand].definition].name + "." + nodes[operand].occ),
                        "ruled" if ruled else "NULL", str(len(ruled))])
        if ruled:
            metadata.append("static const size_t ruled[]={" + ",".join(map(str, ruled)) + "};")
        if bounds["subject_bound"]:
            lines.append(f'open_subject loom_a1_subjects[{bounds["subject_bound"]}]={{0}};')
    lines.extend([*metadata, "static const node nodes[]={", *rows, "};",
                  "static const image program={" + ",".join(columns) + "};",
                  "const image *a1_image(void) { return &program; }",
                  "A1_GUARD(stack_helper,static __attribute__((noinline)) void fill(void) {",
                  "volatile unsigned char p[A1_FILL]; for(size_t i=0;i<sizeof p;++i) p[i]=0xa5; })"])
    for f in range(len(definitions)):
        if f or called:
            lines.append(f"static bool definition_{f}(run *,activation *,size_t,cell *);")
    lines.extend(line for number in sorted(drivers or ()) for line in drivers[number])
    for f in order:
        if f == 0 and wrapper:
            lines.extend(wrapper[1])
        lines.extend(bodies[f])
    lines.append("m1_status a1_root(run *r) { A1_GUARD(stack_entry,fill();) return root(r); }")
    lines.extend(print_diagnostics(definitions, nodes))
    source = ("\n".join(lines) + "\n").encode()
    # The very tree that the text above was printed from.
    record, export = a2_export.export(data, definitions, nodes)
    product = source, dict(actions=[], mode=mode, plant=plant,
                        flags=flags(mode, profile),
                        descriptor=edition(profile), subject=subject, profile=profile, source=digest(raw),
                        generated=digest(source), export=export, missing=missing, guard="A1_GUARD", limit=2**62 - 1,
                        widths=dict(commit=64, visit=64, activation=64, formed=64, generation=32), **bounds)
    if sink is not None:
        sink(frozen)
    if keep is not None and record is not None:
        keep(record)
    return product
