"""The subject record of a start: P2-1 for edition E2, as the page SUBJECT-RECORD.md of SPEC-P2 R3 writes it, and P2-2 for E3,
as the page SUBJECT-RECORD-E3.md writes it. P2-3 for E4 is P2-2 with seven more operations of a prim. PROPOSED: it has a number of its own, so that
a reader of P2-2 meets no word that it does not know.

The record binds the resolved program, the literals with all that they hold, and the build and admission identities. P2-2 binds
the declarations too, since they decide what a choice means. An offer carries its digest. This is the writer's own copy: the
build exports its record by itself, and a verifier compares the two before a purchase counts. Positions count from zero in
written order, so they are not the numbers of calls.py. The writer is given a start that the reader accepts. It refuses what
it can't resolve, and doesn't look for other faults of a document.
"""
# The edition of a start is that of its profile. Every profile that is not here is one of E1.
EDITIONS = {"a2-tuple-pair": "E2", "a2-pair": "E2", "a3a-pair": "E3", "a3b-pair": "E3", "a4-pair": "E4"}
LATER = ("E3", "E4")  # E4 has the document of E3, with more operations
IDENTITIES = {"canonical", "hash", "profile"}
KINDS = {"local", "literal", "call", "let", "tuple", "add", "sub", "get", "length", "case"}
E3_KINDS = KINDS - {"add", "sub"} | {"prim", "case_of"}
PRIMS = {"add", "sub", "compare"}
E4_PRIMS = PRIMS | {"mul", "divmod", "shl", "shr", "and", "or", "xor"}


def require(test, stage):
    if not test:
        raise ValueError("Subject " + stage)


def edition_name(profile):
    return EDITIONS.get(profile, "E1")


def encode(x):
    """A byte string or text is an atom, a number is the atom of its digits, a list holds its elements in order."""
    out, waiting = [], [x]
    while waiting:  # no recursion: a pattern may be deep
        x = waiting.pop()
        if isinstance(x, list):
            out.append(b"L%d:" % len(x))
            waiting.extend(reversed(x))
            continue
        require(type(x) in (bytes, str, int), "atom")
        raw = x if isinstance(x, bytes) else str(x).encode("utf-8")
        out += [b"A%d:" % len(raw), raw]
    return b"".join(out)


def children(item):
    """The child sites, in evaluation order. Those of an analysis are its subject, its arms' bodies as written, and its else."""
    kind = item[0]
    if kind in {"local", "literal"}:
        return []
    if kind in {"tuple", "call", "prim"}:
        at = 1 if kind == "tuple" else 2
        require(len(item) > at and isinstance(item[at], list), "list of child sites")
    if kind == "case_of":
        require(len(item) == 5 and isinstance(item[3], list) and all(isinstance(arm, list) and len(arm) == 2 for arm in item[3]), "analysis")
        return [item[1], *(body for _, body in item[3]), *([] if item[4] is None else [item[4]])]
    return item[1] if kind == "tuple" else item[2] if kind in {"call", "prim"} else item[3:] if kind == "case" else item[1:]


def variable(pattern):
    """The one variable of a pattern, or None. A constructor has at most one pattern below it."""
    while isinstance(pattern, list) and pattern and pattern[0] == "con":
        require(len(pattern) == 4 and isinstance(pattern[3], list) and len(pattern[3]) <= 1, "pattern")
        if not pattern[3]:
            return None
        pattern = pattern[3][0]
    require(isinstance(pattern, list) and len(pattern) == 2 and pattern[0] == "var" and isinstance(pattern[1], str), "pattern")
    return pattern[1]


def definition(name, d, targets, arity, e3, prims=PRIMS):
    """[name, parameters, root, sites], in E3 with a form in the root's place. One walk resolves each local to its binder.

    `scope` has the binders around the present site, by their names after the definition's: a parameter or a let by its name, an arm or
    a rule variable by its two parts. Joined strings would copy a long name once for each binder. A local must find exactly one."""
    parameters, sites = d["parameters"], d["sites"]
    at = {site: i for i, site in enumerate(sites)}
    rules = d["rules"] if e3 and "rules" in d else None
    require(rules is None or "root" not in d, "root and rules")
    require("root" in d if rules is None else isinstance(rules, list) and all(isinstance(rule, dict) and set(rule) == {"patterns", "body"}
            and isinstance(rule["patterns"], list) for rule in rules), "root or list of rules")
    require(all(isinstance(p, str) for p in parameters), "parameter name")
    prefix, scope, binders, seen, stack = name + ".", {}, {}, set(), []

    def visible(written):
        """The binders around the present site whose name after the definition's is `written`. It can be split in two ways."""
        head, _, variable = written.partition(".")  # the rule has no dot
        site, _, arm = written.rpartition(".")  # the arm has none
        keys = {written, (head, variable), (site, arm)} if "." in written else {written}
        return [binder for key in keys for binder in scope.get(key, ())]

    def under(binders, site):
        """Visit `site` with these binders [name's key, binder] in scope, and only it."""
        stack.extend([*(("close", key, None) for key, _ in binders), ("enter", site, None),
                      *(("open", key, binder) for key, binder in binders)])

    if rules is None:
        under([(p, ["param", i]) for i, p in enumerate(parameters)], d["root"])
    else:  # a ruled body sees its own rule's variables and no parameter
        for r, rule in enumerate(rules):
            first = {}
            for i, pattern in enumerate(rule["patterns"]):
                first.setdefault(variable(pattern), i)
            under([((f"r{r}", x), ["rule", r, i]) for x, i in first.items() if x is not None], rule["body"])
    while stack:
        action, what, binder = stack.pop()
        if action == "open":
            require(binder[0] != "let" or not visible(what), "binder")
            scope.setdefault(what, []).append(binder)
            continue
        if action == "close":
            scope[what].pop()
            continue
        require(isinstance(what, str) and what in at, "child")
        item = sites[what]
        require(isinstance(item, list) and item and isinstance(item[0], str) and item[0] in (E3_KINDS if e3 else KINDS), "site kind")
        kind = item[0]
        require(what not in seen, "repeated site")
        seen.add(what)
        if kind == "local":
            require(len(item) == 2 and isinstance(item[1], str) and item[1].startswith(prefix), "binder of a local")
            found = visible(item[1][len(prefix):])
            require(len(found) == 1, "binder of a local")
            binders[what] = found[0]
        elif kind == "let":  # the binder is in scope in the body alone
            require(len(item) == 3, "two children of a let")
            under([(what, ["let", at[what]])], item[2])
            under([], item[1])
        elif kind == "case_of":  # an arm's binder is in scope in its body alone
            children(item)  # its parts, before they are used here
            if item[4] is not None:
                under([], item[4])
            for k, (_, body) in reversed(list(enumerate(item[3]))):
                under([((what, f"b{k}"), ["arm", at[what], k])], body)
            under([], item[1])
        else:
            below = children(item)
            require(kind != "literal" or len(item) == 2 and isinstance(item[1], str), "label of a literal")
            require(kind != "case" or len(item) == 4, "case")
            if kind == "prim":
                require(len(item) == 3 and isinstance(item[1], str) and item[1] in prims and len(below) == 2, "primitive")
                require(all(isinstance(child, str) for child in below), "child")
                below = list(dict.fromkeys(below))  # its two places may name one child
            for child in reversed(below):
                under([], child)
    require(len(seen) == len(sites), "disconnected site")

    def node(site, item):
        kind, below = item[0], [at[child] for child in children(item)]
        if kind == "local":
            return [kind, *binders[site]]
        if kind == "literal":
            return [kind, item[1]]
        if kind == "call":
            require(isinstance(item[1], str) and item[1] in targets, "call target")
            require(len(below) == arity[item[1]] > 0, "call arity")
            return [kind, targets[item[1]], below]
        if kind == "case":
            return [kind, item[1], item[2], *below]
        if kind == "case_of":
            arms = [[j, at[body]] for j, body in item[3]]
            return [kind, below[0], item[2], arms, below[1 + len(arms):]]
        if kind == "prim":
            return [item[1], *below]
        return [kind, below] if kind == "tuple" else [kind, *below]

    if rules is not None:
        form = ["rules", [[rule["patterns"], at[rule["body"]]] for rule in rules]]
    else:
        form = ["root", at[d["root"]]] if e3 else at[d["root"]]
    return [name, list(parameters), form, [[site, node(site, item)] for site, item in sites.items()]]


def entry(value, e3):
    """What the table says of a pool entry, and the labels directly below it."""
    if type(value) is int:
        return ["natural", value], []
    require(isinstance(value, list) and value, "pool value")
    if value[0] == "tuple":
        require(len(value) == 2 and isinstance(value[1], list) and all(isinstance(label, str) for label in value[1]), "pool value")
        return ["tuple", list(value[1])], value[1]
    if e3 and value[0] == "natural":  # keep the spelling, lowest bit first
        require(len(value) == 3 and isinstance(value[2], str) and value[1] == len(value[2]) > 0 and not value[2].strip("01"), "pool value")
        return ["binary", value[2]], []
    require(e3 and value[0] == "case" and len(value) == 5 and isinstance(value[4], str), "pool value")
    return list(value), value[4:]


def closure(pool, labels, e3):
    """The entries that these labels reach through tuples and payloads, once each, in the pool's written order."""
    table = {label: entry(value, e3) for label, value in pool.items()}
    reached, waiting = set(labels), list(set(labels))
    while waiting:
        label = waiting.pop()
        require(label in table, "reference " + label)
        below = set(table[label][1]) - reached
        reached |= below
        waiting += below
    return [[label, value] for label, (value, _) in table.items() if label in reached]


def record(start):
    """The bytes of the record. The start still has its program."""
    context, program = start["context"], start["program"]
    require(all(k in context for k in ("program", "build", "admission", "admission_map")), "context")
    require(isinstance(start["pool"], dict) and isinstance(start["admissions"], dict), "pool and admissions")
    require(isinstance(program, dict) and isinstance(program.get("definitions"), dict) and isinstance(program.get("entry"), str), "program")
    definitions, descriptors = program["definitions"], context["descriptors"]
    require(all(isinstance(d, dict) and isinstance(d.get("parameters"), list) and isinstance(d.get("sites"), dict) for d in definitions.values()), "definition")
    targets = {name: i for i, name in enumerate(definitions)}
    arity = {name: len(d["parameters"]) for name, d in definitions.items()}
    require(program["entry"] in targets, "entry")
    require(set(descriptors) == IDENTITIES, "descriptors")
    # The one place that chooses the version.
    edition = edition_name(descriptors["profile"])
    e3 = edition in LATER
    prims = E4_PRIMS if edition == "E4" else PRIMS
    tree = [context["program"], targets[program["entry"]], [definition(name, d, targets, arity, e3, prims) for name, d in definitions.items()]]
    literals = [[f, s, item[1]] for f, d in enumerate(definitions.values())
                for s, item in enumerate(d["sites"].values()) if item[0] == "literal"]
    declared = start["declarations"]
    pairs = [[list(pair) for pair in (declared.items() if isinstance(declared, dict) else declared)]] if e3 else []
    return encode(["P2-3" if edition == "E4" else "P2-2" if e3 else "P2-1", encode(tree), *pairs, literals, closure(start["pool"], [label for _, _, label in literals], e3),
                   descriptors["profile"], context["build"], [list(pair) for pair in descriptors.items()],
                   [context["admission"], context["admission_map"]], [list(pair) for pair in start["admissions"].items()]])
