"""One site at both positions of a prim of E3 (EDITION.md E3-a): the site is written once and evaluated twice, with visits 1 and 2.

`expand` writes the operand out twice before the resolution, so that everything after it sees a tree. The copies get names that no document
can have, and the binders inside a copy are its own. `fold` gives each copy its written name back, and in `same` the node of the first copy.
The image keeps the site's visit counter and its literal at that node. `check` reads the folded tree against the program as it was written.

n levels of sharing, one inside the other, give about 2^n copies, so there is a limit. It protects this tool, whose time and text grow with the
copies, and any number of this size would do. It does not bound the memory of a run: that is the check of the frame, which six levels pass and
seven don't. One node for both positions, with a cell that is chosen at run time, would need no limit."""
from collections import Counter
from dataclasses import replace

if __package__:
    from . import arms, choices
    from .a1_emit import require
else:
    import arms
    import choices
    from a1_emit import require

LIMIT = 100_000


def shares(item):
    return item[0] == "prim" and item[2][0] == item[2][1]


def below(item):
    """The children as choices.below gives them. The search of a definition by rules, which no document writes, has the bodies."""
    return item[1] if item[0] == arms.RULES else choices.below(item)


def copies(root, sites):
    """How many sites `expand` would add to this body."""
    size, waiting = {}, [(root, False)]
    while waiting:
        occ, done = waiting.pop()
        children = below(sites[occ])
        if done:
            size[occ] = min(1 + sum(size[c] for c in children), LIMIT + len(sites) + 1)  # beyond this the number doesn't matter
        else:
            waiting.append((occ, True))
            waiting += [(c, False) for c in dict.fromkeys(children)]
    return size[root] - len(sites)


def beyond(definitions):
    """Has the whole program more copies than the limit? The bodies by rules of one definition hang at its search, as in calls.read_e3."""
    whole = lambda d: (d["root"], d["sites"]) if "root" in d else (arms.SEARCH, {**d["sites"], arms.SEARCH: [arms.RULES, [body for body, _ in choices.rules_of(d)]]})
    return sum(copies(*whole(d)) for d in definitions) > LIMIT


def renamed(item, names):
    """The same form with these children, in the order of choices.below."""
    if item[0] == "case_of":
        names = iter(names)
        return ["case_of", next(names), item[2], [[j, next(names)] for j, _ in item[3]], None if item[4] is None else next(names)]
    if item[0] == "tuple":
        return ["tuple", names]
    if item[0] == arms.RULES:
        return [arms.RULES, names, item[2]]
    if item[0] in ("call", "prim"):
        return [item[0], item[1], names]
    return [*item[:3], *names] if item[0] == "case" else [item[0], *names]


def expand(definition):
    """The definition as a tree, and for each copy after the first its written name. A name of a document has no dot; a copy's name has one."""
    if not any(map(shares, definition.sites.values())):
        return definition, {}
    sites, written, count, binders = {}, {}, Counter(), {}
    waiting = [("enter", definition.root, definition.root)]
    while waiting:
        action, old, name = waiting.pop()
        if action == "open":  # a binder never stands inside itself
            binders[old] = name
        elif action == "close":  # after its scope, the variable of a head can have the same spelling: rule 0's b0 and the first arm's at a site r0
            del binders[old]
        else:
            item = definition.sites[old]
            if name != old:
                written[name] = old
            names, steps = [], []
            here, there = definition.name + "." + old, definition.name + "." + name
            for k, child in enumerate(below(item)):
                names.append(child if not count[child] else f"{child}.{count[child]}")
                count[child] += 1
                step = [("enter", child, names[-1])]
                if name != old and k and item[0] in ("let", "case_of"):
                    pair = ((here, there) if item[0] == "let" else
                            (arms.binder_name(here, k - 1), arms.binder_name(there, k - 1)) if k <= len(item[3]) else None)
                    if pair:
                        step = [("open", *pair), *step, ("close", *pair)]
                steps += step
            waiting += reversed(steps)
            sites[name] = (["local", binders.get(item[1], item[1])] if item[0] == "local" else item if item[0] == "literal" else renamed(item, names))
    tags = definition.tags and {**definition.tags, **{name: definition.tags[old] for name, old in written.items() if old in definition.tags}}
    return replace(definition, sites=sites, tags=tags), written


def fold(nodes, written):
    """`written` has one table for each definition."""
    at = {(node.definition, node.occ): i for i, node in enumerate(nodes)}
    return tuple(replace(node, occ=written[node.definition][node.occ], same=at[node.definition, written[node.definition][node.occ]])
                 if node.occ in written[node.definition] else node for node in nodes)


def check(written, definitions, nodes):
    """Walk the tree along the written program. Each node must be the site that is written there, and `same` its first node."""
    for source, definition in zip(written, definitions):
        first, met, waiting = {}, 0, [(source.root, definition.root)]
        while waiting:
            occ, i = waiting.pop()
            item, node = source.sites[occ], nodes[i]
            met += 1
            children = below(item)
            require(node.occ == occ and first.setdefault(occ, i) == (node.same or i) and len(children) == len(node.args), "Shared site")
            operation, _, names = arms.said(item)
            callee = None if node.callee is None else definitions[node.callee].name
            require(node.op == operation and (node.literal, callee, node.choice) == names and node.tag == (source.tags or {}).get(occ, ())
                    and node.alternatives == (tuple(j for j, _ in item[3]) if item[0] == "case_of" else ()), "Shared form")
            if item[0] == "local" and node.binder_site:
                require(arms.scope(nodes, i) and item[1] == arms.spelling(source.name, nodes, i), "Shared binder")
                up = node.parent
                while up and up != node.binder_site:
                    up = nodes[up].parent
                require(up, "Shared binder of another copy")
            waiting += reversed(list(zip(children, node.args)))
        require(met == len(definition.sites), "Shared tree")
