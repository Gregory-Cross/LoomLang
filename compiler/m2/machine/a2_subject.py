"""The subject record P2-1 of a start of edition E2, as the page SUBJECT-RECORD.md of SPEC-P2 R3 writes it.

The record binds the resolved program, the literals with all that their tuples hold, and the build and admission identities.
An offer carries its digest. This is the writer's own copy: the build exports its record by itself, and a verifier compares
the two before a purchase counts. Positions count from zero in written order, so they are not the numbers of calls.py.
"""
# The edition of a start is that of its profile. Every profile that is not here is one of E1.
EDITIONS = {"a2-tuple-pair": "E2", "a3a-pair": "E3", "a3b-pair": "E3"}
IDENTITIES = {"canonical", "hash", "profile"}
KINDS = {"local", "literal", "call", "let", "tuple", "add", "sub", "get", "length", "case"}


def require(test, stage):
    if not test:
        raise ValueError("Subject " + stage)


def edition_name(profile):
    return EDITIONS.get(profile, "E1")


def encode(x):
    """A byte string or text is an atom, a number is the atom of its digits, a list holds its elements in order."""
    if isinstance(x, list):
        return b"L%d:" % len(x) + b"".join(map(encode, x))
    require(type(x) in (bytes, str, int), "atom")
    raw = x if isinstance(x, bytes) else str(x).encode("utf-8")
    return b"A%d:" % len(raw) + raw


def children(item):
    """The child sites, in evaluation order."""
    kind = item[0]
    if kind in {"local", "literal"}:
        return []
    return item[1] if kind == "tuple" else item[2] if kind == "call" else item[3:] if kind == "case" else item[1:]


def definition(name, d, targets, arity):
    """[name, parameters, root, sites]. One walk from the root resolves each local to the binder in whose scope it stands."""
    parameters, sites = d["parameters"], d["sites"]
    at = {site: i for i, site in enumerate(sites)}
    scope = {name + "." + p: ["param", i] for i, p in enumerate(parameters)}
    binders, seen, stack = {}, set(), [(d["root"], "enter")]
    while stack:
        site, action = stack.pop()
        require(site in at, "child")
        item = sites[site]
        require(item[0] in KINDS, "site kind")
        if action == "open":
            require(name + "." + site not in scope, "binder")
            scope[name + "." + site] = ["let", at[site]]
        elif action == "close":
            del scope[name + "." + site]
        else:
            require(site not in seen, "repeated site")
            seen.add(site)
            if item[0] == "local":
                require(item[1] in scope, "binder of a local")
                binders[site] = scope[item[1]]
            elif item[0] == "let":  # the binder is in scope in the body alone
                stack += [(site, "close"), (item[2], "enter"), (site, "open"), (item[1], "enter")]
            else:
                stack += [(child, "enter") for child in reversed(children(item))]
    require(len(seen) == len(sites), "disconnected site")

    def node(site, item):
        kind, below = item[0], [at[child] for child in children(item)]
        if kind == "local":
            return [kind, *binders[site]]
        if kind == "literal":
            return [kind, item[1]]
        if kind == "call":
            require(item[1] in targets, "call target")
            require(len(below) == arity[item[1]] > 0, "call arity")
            return [kind, targets[item[1]], below]
        if kind == "case":
            return [kind, item[1], item[2], *below]
        return [kind, below] if kind == "tuple" else [kind, *below]

    return [name, list(parameters), at[d["root"]], [[site, node(site, item)] for site, item in sites.items()]]


def closure(pool, labels):
    """The entries that these labels reach through the slots of tuples, once each, in the pool's written order."""
    for value in pool.values():
        require(type(value) is int or isinstance(value, list) and len(value) == 2 and value[0] == "tuple"
                and isinstance(value[1], list) and all(isinstance(label, str) for label in value[1]), "pool value")
    reached, waiting = set(labels), list(set(labels))
    while waiting:
        label = waiting.pop()
        require(label in pool, "reference " + label)
        below = set(pool[label][1]) - reached if isinstance(pool[label], list) else set()
        reached |= below
        waiting += below
    return [[label, ["tuple", list(value[1])] if isinstance(value, list) else ["natural", value]]
            for label, value in pool.items() if label in reached]


def record(start):
    """The bytes of the record. The start still has its program."""
    context, program = start["context"], start["program"]
    definitions, descriptors = program["definitions"], context["descriptors"]
    targets = {name: i for i, name in enumerate(definitions)}
    arity = {name: len(d["parameters"]) for name, d in definitions.items()}
    require(program["entry"] in targets, "entry")
    require(set(descriptors) == IDENTITIES, "descriptors")
    # The one place that chooses the version. E3 needs P2-2, which isn't written yet. It must never get P2-1, whose digest leaves out
    # the declarations. The page writes P2-1 for `a2-pair` too, which goes the route of A-1 until A-2b.
    require(edition_name(descriptors["profile"]) != "E3", "version for edition E3")
    tree = [context["program"], targets[program["entry"]], [definition(name, d, targets, arity) for name, d in definitions.items()]]
    literals = [[f, s, item[1]] for f, d in enumerate(definitions.values())
                for s, item in enumerate(d["sites"].values()) if item[0] == "literal"]
    return encode(["P2-1", encode(tree), literals, closure(start["pool"], [label for _, _, label in literals]), descriptors["profile"],
                   context["build"], [list(pair) for pair in descriptors.items()], [context["admission"], context["admission_map"]],
                   [list(pair) for pair in start["admissions"].items()]])
