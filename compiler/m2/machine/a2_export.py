"""The build's own record of the program that it compiles, made from the lowered `definitions` and `nodes`.

It has the form of SUBJECT-RECORD.md (P2-1) and SUBJECT-RECORD-E3.md (P2-2). a2_subject.py makes the same record from the start,
and a verifier makes it a third time. So nothing here comes from a2_subject.py, and the program of the start is never read. What the
lowered tree can't hold comes in beside it: the places, which are names only, and what the start says outside its program.

The binder of a local is found through the cell that the printed code reads. A lowering that reads a wrong variable shows here.
"""
import hashlib

if __package__:
    from .a1_emit import E2_PROFILES
    from . import arms
else:
    from a1_emit import E2_PROFILES
    import arms

VERSIONS = {"a2-pair": "P2-1", "a2-tuple-pair": "P2-1", "a3a-pair": "P2-2", "a3b-pair": "P2-2", "a4-pair": "P2-3"}
ROWS = ("mul", "divmod", "shl", "shr", "and", "or", "xor")  # of E4
# In the manifest's place of a digest. No text that begins like this can be taken for one.
NONE = "none: "


class Refused(ValueError):
    """A program that the export doesn't cover. That is no fault of the lowering."""


def require(test, stage):
    if not test:
        raise ValueError("Export " + stage)


def cover(test, reason):
    if not test:
        raise Refused(reason)


def encode(x):
    if type(x) is list:
        return b"L%d:" % len(x) + b"".join(map(encode, x))
    require(type(x) in (bytes, str, int), "atom")
    raw = x if type(x) is bytes else str(x).encode("utf-8")
    return b"A%d:" % len(raw) + raw


def places(program):
    """The names of the definitions and of their sites, as written. The lowered tree has its own order."""
    return [(name, list(definition["sites"])) for name, definition in program["definitions"].items()]


def pattern(place):
    """A pattern as it is written: the constructors from outside to inside, and the variable or nothing at the end."""
    made = [] if place.variable is None else [["var", place.variable]]
    for name, (_, j) in reversed(list(zip(place.choices, place.tags))):
        made = [["con", name, j, made]]
    return made[0]


def tree(definitions, nodes, places):
    """The entry's place, the definitions and the literals. The names must be the tree's, each once. The node that stands for the search of a
    definition by rules is no site: it gives the form of the definition, which is in the place of the root."""
    number = {definition.name: f for f, definition in enumerate(definitions)}
    require(len(number) == len(definitions) == len(places) and number.keys() == {name for name, _ in places}, "definition names")
    at = {number[name]: place for place, (name, _) in enumerate(places)}
    rows, literals = [], []
    for place, (name, written) in enumerate(places):
        definition, prefix = definitions[number[name]], name + "."
        root = nodes[definition.root]
        rules = root.op == arms.RULES
        own = [i for i in definition.sites if not rules or i != definition.root]
        sites = {nodes[i].occ: i for i in own if not nodes[i].same}
        copies = [i for i in own if nodes[i].same]  # of shared operands. The record has each site once
        require(len(sites) + len(copies) == len(own) and len(sites) == len(written) and sites.keys() == set(written), "site names")
        require(not rules or len(root.heads) == len(root.args), "rules")
        spot = {sites[site]: k for k, site in enumerate(written)}
        require(all(nodes[i].same == sites.get(nodes[i].occ) for i in copies), "copy of a site")
        spot.update({i: spot[nodes[i].same] for i in copies})
        require(all(p.startswith(prefix) for p in definition.parameters), "parameter names")
        out = {}
        for i in [*sorted(sites.values(), key=spot.get), *copies]:
            node, k = nodes[i], spot[i]
            require(all(i in spot for i in node.args), "child")
            below = [spot[i] for i in node.args]
            if node.op == "local":
                if rules and node.binder_site == definition.root:  # the cell tells which parameter's pattern has the variable
                    require(arms.scope(nodes, i), "binder site")
                    r = arms.arm_read(nodes, i)
                    form = ["local", "rule", r, next(j for j, place in enumerate(root.heads[r]) if place.cell == node.binding)]
                elif node.binder_site:
                    require(node.binder_site in spot and arms.scope(nodes, i), "binder site")
                    binder = nodes[node.binder_site].op == arms.OP
                    form = ["local", "arm" if binder else "let", spot[node.binder_site], *([arms.arm_read(nodes, i)] if binder else [])]
                else:
                    require(not rules and 0 <= node.binding < len(definition.parameters), "binder")
                    form = ["local", "param", node.binding]
            elif node.op == "literal":
                form = ["literal", node.literal]
                if not node.same:
                    literals.append([place, k, node.literal])
            elif node.op == "call":
                require(node.callee in at, "callee")
                form = ["call", at[node.callee], below]
            elif node.op == "tuple":
                form = ["tuple", below]
            elif node.op == arms.OP:  # the subject, the choice, each arm with its number, and a list with the else or without one
                count = len(node.alternatives)
                require(len(node.choice) == 1 and len(node.binders) == count and len(below) - 1 - count in (0, 1), "analysis")
                form = [arms.WRITTEN, below[0], *node.choice, [[j, body] for j, body in zip(node.alternatives, below[1:])], below[1 + count:]]
            else:
                require(node.op in ("let", "add", "sub", "compare", "get", "length", "case", *ROWS) and (node.op == "case") == (len(node.choice) == 2), "form")
                form = [node.op, *node.choice, *below]
            require(out.setdefault(k, form) == form, "copies that differ")
        if rules:
            require(all(i in spot for i in root.args), "rules")
            form = ["rules", [[[pattern(place) for place in head], spot[body]] for head, body in zip(root.heads, root.args)]]
        else:
            require(definition.root in spot, "root")
            form = ["root", spot[definition.root]]
        rows.append([name, [p[len(prefix):] for p in definition.parameters], form, [[site, out[k]] for k, site in enumerate(written)]])
    return at[0], rows, literals


def table(pool, labels):
    """The entries that these labels reach, in the pool's order."""
    reached, waiting = set(), list(labels)
    while waiting:
        label = waiting.pop()
        if label not in reached:
            require(label in pool, "reference")
            reached.add(label)
            value = pool[label]
            if type(value) is list:
                waiting += {"tuple": value[1], "case": value[4:]}.get(value[0], [])
    rows = []
    for label, value in pool.items():
        if label in reached:
            if type(value) is list and value[0] == "natural":
                value = ["binary", value[2]]
            rows.append([label, ["natural", value] if type(value) is int else value])
    return rows


def record(start, places, definitions, nodes):
    """`start` may lack its program."""
    context, descriptors = start["context"], start["context"]["descriptors"]
    profile = descriptors["profile"]
    cover(profile in VERSIONS, "no P2 record for profile " + str(profile))
    later = VERSIONS[profile] != "P2-1"
    # P2-1 has no prim. The reader takes one under a profile of E2 that still goes the way of E1.
    cover(later or profile in E2_PROFILES or not any(node.op in ("add", "sub") for node in nodes), "a prim under profile " + profile)
    entry, rows, literals = tree(definitions, nodes, places)
    declared = start["declarations"]
    pairs = [list(pair) for pair in (declared.items() if type(declared) is dict else declared)]
    if not later:  # there the form is always one root, and only its place is written
        rows = [[name, parameters, place, sites] for name, parameters, (_, place), sites in rows]
    return encode([VERSIONS[profile], encode([context["program"], entry, rows]), *([pairs] if later else []), literals,
                   table(start["pool"], [label for _, _, label in literals]), profile, context["build"],
                   [list(pair) for pair in descriptors.items()], [context["admission"], context["admission_map"]],
                   [list(pair) for pair in start["admissions"].items()]])


def export(start, definitions, nodes):
    """The record and the manifest's text for it. A program that isn't covered has no record, and the text says why."""
    outside = {name: value for name, value in start.items() if name != "program"}
    try:
        made = record(outside, places(start["program"]), definitions, nodes)
    except Refused as reason:
        return None, NONE + str(reason)
    return made, hashlib.sha256(made).hexdigest()