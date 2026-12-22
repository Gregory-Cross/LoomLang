"""Generate full E3 offers for the card's direct-pair coverage census.

Only build offers in memory until called by the post-freeze coverage runner.
The generator has no evaluator import and encodes no expected outcome from it.
"""

from copy import deepcopy


FORMS = (
    "literal", "local", "let", "call-plain", "call-ruled",
    "tuple", "case", "analysis", "add", "sub", "compare", "get", "length",
)
B_ONLY = ("call-ruled", "analysis")
A_SLOTS = (
    ("let", "init"), ("let", "body"),
    ("call-plain", "arg-first"), ("call-plain", "arg-later"),
    ("call-plain", "body"),
    ("tuple", "field-first"), ("tuple", "field-later"), ("case", "payload"),
    ("add", "left"), ("add", "right"), ("sub", "left"), ("sub", "right"),
    ("compare", "left"), ("compare", "right"),
    ("get", "tuple"), ("get", "index"), ("length", "subject"),
)
EXTRA_SLOTS = (
    ("call-ruled", "arg-first"), ("call-ruled", "arg-later"), ("rule", "body"),
    ("analysis", "subject"), ("analysis", "arm"), ("analysis", "else"),
)
B14_OUTERS = ("add", "sub", "compare", "get", "length")
STRUCTURAL = ("let", "analysis")
AFTERLESS = STRUCTURAL + ("rule",)
POOL = {
    "zero": 0, "one": 1,
    "empty": ["tuple", []],
    "none": ["case", "option", 2, 0, "empty"],
    "item": ["tuple", ["one"]],
    "yes": ["case", "a", 2, 0, "one"],
    "no": ["case", "a", 2, 1, "zero"],
}


def taxonomy(profile):
    """Return the predeclared finite set of required positive triples."""
    if profile == "a3a-pair":
        slots = A_SLOTS
        inners = tuple(form for form in FORMS if form not in B_ONLY)
    elif profile == "a3b-pair":
        slots = A_SLOTS + EXTRA_SLOTS
        inners = FORMS
    else:
        raise ValueError("unknown profile")
    return tuple(
        (outer, slot, inner)
        for outer, slot in slots
        for inner in inners
        if not (outer in B14_OUTERS and inner == "analysis")
    )


def candidate_groups(profile):
    """Complete singleton pool plus deterministic sibling bundles.

    Siblings get a fixed cyclic offset, not a search over permutations.
    Analysis subject/arm/else stay separate: two branches never both run,
    and an arbitrary subject form cannot be assumed to select either one.
    """
    universe = taxonomy(profile)
    yield from ((triple,) for triple in universe)
    clusters = (
        (("let", "init"), ("let", "body")),
        (("call-plain", "arg-first"), ("call-plain", "arg-later"), ("call-plain", "body")),
        (("call-ruled", "arg-first"), ("call-ruled", "arg-later"), ("rule", "body")),
        (("tuple", "field-first"), ("tuple", "field-later")),
        (("add", "left"), ("add", "right")),
        (("sub", "left"), ("sub", "right")),
        (("compare", "left"), ("compare", "right")),
        (("get", "tuple"), ("get", "index")),
    )
    for cluster in clusters:
        choices = [tuple(row for row in universe if row[:2] == position) for position in cluster]
        if not choices[0]:
            continue
        size = len(choices[0])
        assert all(len(column) == size for column in choices)
        for i in range(size):
            yield tuple(column[(i + j) % size] for j, column in enumerate(choices))


def outer_after_inner(outer, slot):
    """Whether this parent has its own priced event after this position."""
    return outer not in AFTERLESS and not (outer == "call-plain" and slot == "body")


def slot_index(slot):
    """0-based index used to witness a first/later family."""
    if slot in ("field-first", "arg-first", "arm"):
        return 0
    if slot in ("field-later", "arg-later"):
        return 1
    return None


class Program:
    def __init__(self):
        self.site_count = 0
        self.def_count = 0
        self.definitions = {"d": {"parameters": ["p"], "sites": {}}}

    def new_site(self, label):
        self.site_count += 1
        return "n%05d-%s" % (self.site_count, label)

    def put(self, definition, name, node):
        assert name not in self.definitions[definition]["sites"]
        self.definitions[definition]["sites"][name] = node
        return name

    def site(self, definition, node, label=None):
        if label is None:
            label = node[0]
            if node[0] in ("prim", "literal"):
                label = node[1] if node[0] == "prim" else label + "-" + node[1]
        return self.put(definition, self.new_site(label), node)

    def literal(self, definition, label="one"):
        return self.site(definition, ["literal", label])

    def local(self, definition, binder):
        return self.site(definition, ["local", binder])

    def function(self, kind, arity, body_form="local"):
        self.def_count += 1
        name = "f%04d-%s" % (self.def_count, kind)
        parameters = ["p%d" % j for j in range(arity)]
        self.definitions[name] = {"parameters": parameters, "sites": {}}
        if kind == "call-ruled":
            variables = ["x%d" % j for j in range(arity)]
            binder = name + ".r0." + variables[0]
            body = self.inner(name, binder, body_form)
            self.definitions[name]["rules"] = [
                {"patterns": [["var", var] for var in variables], "body": body}
            ]
        elif kind == "call-plain":
            binder = name + "." + parameters[0]
            body = self.inner(name, binder, body_form)
            self.definitions[name]["root"] = body
        else:
            raise ValueError("not a callable kind")
        return name, body

    def identity(self, outer, slot, form, parent, inner, definition="d", inner_def="d"):
        return {
            "outer": outer, "slot": slot, "inner": form,
            "outer_site": definition + "." + parent, "inner_site": inner_def + "." + inner,
            "outer_definition": definition, "outer_occurrence": parent,
            "inner_definition": inner_def, "inner_occurrence": inner,
            "outer_priced_after_inner": outer_after_inner(outer, slot),
            "inner_is_priced": form not in STRUCTURAL,
            "slot_index": slot_index(slot),
        }

    def inner(self, d, binder, form):
        if form == "literal":
            return self.literal(d)
        if form == "local":
            return self.local(d, binder)
        if form == "let":
            node = self.new_site("let")
            got = self.literal(d)
            body = self.local(d, d + "." + node)
            return self.put(d, node, ["let", got, body])
        if form in ("call-plain", "call-ruled"):
            name, _ = self.function(form, 1)
            return self.site(d, ["call", name, [self.literal(d)]])
        if form == "tuple":
            return self.site(d, ["tuple", [self.literal(d)]])
        if form == "case":
            return self.site(d, ["case", "a", 0, self.literal(d)])
        if form == "analysis":
            node = self.new_site("case-of-mapped")
            subject = self.literal(d, "yes")
            body = self.local(d, d + "." + node + ".b0")
            fallback = self.literal(d, "zero")
            return self.put(d, node, ["case_of", subject, "a", [[0, body]], fallback])
        if form in ("add", "sub", "compare"):
            return self.site(d, ["prim", form, [self.literal(d), self.literal(d, "zero")]])
        if form == "get":
            return self.site(d, ["get", self.literal(d, "item"), self.literal(d, "zero")])
        if form == "length":
            return self.site(d, ["length", self.literal(d, "item")])
        raise ValueError("unknown inner form")

    def component(self, outer, slot, form):
        """Build one subtree without using any reach/answer from an evaluator."""
        d = "d"
        binder = d + ".p"
        od = id_ = d
        parent_label = "cover-" + outer + "-" + slot
        if outer == "rule" or (outer == "call-plain" and slot == "body"):
            id_, inner = self.function(
                "call-ruled" if outer == "rule" else "call-plain", 1, form
            )
            parent = self.site(d, ["call", id_, [self.literal(d)]], parent_label)
        elif outer in ("call-plain", "call-ruled"):
            inner = self.inner(d, binder, form)
            count = 1 if slot == "arg-first" else 2
            target, _ = self.function(outer, count)
            args = [inner] if count == 1 else [self.literal(d), inner]
            parent = self.site(d, ["call", target, args], parent_label)
        elif outer == "tuple":
            inner = self.inner(d, binder, form)
            fields = [inner] if slot == "field-first" else [self.literal(d), inner]
            parent = self.site(d, ["tuple", fields], parent_label)
        elif outer == "case":
            inner = self.inner(d, binder, form)
            parent = self.site(d, ["case", "a", 0, inner], parent_label)
        elif outer == "let":
            parent = self.new_site(parent_label)
            local_binder = d + "." + parent
            if slot == "init":
                init = inner = self.inner(d, binder, form)
                body = self.local(d, local_binder)
            else:
                init = self.literal(d, "zero")
                body = inner = self.inner(d, local_binder, form)
            self.put(d, parent, ["let", init, body])
        elif outer == "analysis":
            parent = self.new_site(parent_label)
            if slot == "subject":
                subject = inner = self.inner(d, binder, form)
                arm = self.local(d, d + "." + parent + ".b0")
                fallback = self.literal(d, "zero")
            elif slot == "arm":
                subject = self.literal(d, "yes")
                arm = inner = self.inner(d, d + "." + parent + ".b0", form)
                fallback = self.literal(d, "zero")
            else:
                subject = self.literal(d, "no")
                arm = self.local(d, d + "." + parent + ".b0")
                fallback = inner = self.inner(d, binder, form)
            self.put(d, parent, ["case_of", subject, "a", [[0, arm]], fallback])
        elif outer in ("add", "sub", "compare"):
            inner = self.inner(d, binder, form)
            control = self.literal(d, "one")
            args = [inner, control] if slot == "left" else [control, inner]
            parent = self.site(d, ["prim", outer, args], parent_label)
        elif outer == "get":
            inner = self.inner(d, binder, form)
            if slot == "tuple":
                t, i = inner, self.literal(d, "zero")
            else:
                t, i = self.literal(d, "item"), inner
            parent = self.site(d, ["get", t, i], parent_label)
        elif outer == "length":
            inner = self.inner(d, binder, form)
            parent = self.site(d, ["length", inner], parent_label)
        else:
            raise ValueError("unknown outer form")
        return parent, self.identity(outer, slot, form, parent, inner, od, id_)

    def bundled_component(self, triples):
        """Build one parent, with separate producers at each reached slot."""
        if len(triples) == 1:
            parent, identity = self.component(*triples[0])
            return parent, (identity,)
        d = "d"
        binder = d + ".p"
        outer = triples[0][0]
        forms = [triple[2] for triple in triples]
        label = "cover-" + outer + "-bundled"
        inner_defs = [d] * len(triples)
        if outer in ("call-plain", "call-ruled"):
            first, later = [self.inner(d, binder, form) for form in forms[:2]]
            target, body = self.function(outer, 2, forms[2])
            children = [first, later, body]
            inner_defs[2] = target
            parent = self.site(d, ["call", target, [first, later]], label)
        elif outer == "let":
            parent = self.new_site(label)
            init = self.inner(d, binder, forms[0])
            body = self.inner(d, d + "." + parent, forms[1])
            children = [init, body]
            self.put(d, parent, ["let", init, body])
        else:
            children = [self.inner(d, binder, form) for form in forms]
            if outer == "tuple":
                node = ["tuple", children]
            elif outer in ("add", "sub", "compare"):
                node = ["prim", outer, children]
            elif outer == "get":
                node = ["get"] + children
            else:
                raise ValueError("unknown sibling bundle")
            parent = self.site(d, node, label)
        return parent, tuple(
            self.identity(out, slot, form, parent, child, d, inner_def)
            for (out, slot, form), child, inner_def in zip(triples, children, inner_defs)
        )


def make_packed_offer(profile, groups, *, start=None, wrap=False, grant=None):
    """Return (M2-offer-1 dict, tuple of identity dicts).

    A one-off offer uses the component as root unless wrap=True. No compound
    E3 site aliases a child. Standalone and packed starts share the generator,
    not native interpreter choices. The default funding is for sizing only.
    """
    groups = tuple(tuple(tuple(triple) for triple in group) for group in groups)
    permitted_groups = set(candidate_groups(profile))
    if not groups or any(group not in permitted_groups for group in groups):
        raise ValueError("empty or undeclared direct-pair component group")
    program = Program()
    roots = []
    identities = []
    for group in groups:
        root, group_identities = program.bundled_component(group)
        roots.append(root)
        identities.extend(group_identities)
    if len(roots) > 1 or wrap:
        root = program.site("d", ["tuple", roots], "deck-concatenation")
    else:
        root = roots[0]
    program.definitions["d"]["root"] = root
    if start is None:
        start = "Q0197-" + profile[:3] + "-" + "-".join(groups[0][0])
    selection = ["d", "entry", 1]
    for identity in identities:
        if identity["inner_is_priced"]:
            selection = [identity["inner_definition"], identity["inner_occurrence"], 1]
            break
        if identity["outer_priced_after_inner"]:
            selection = [identity["outer_definition"], identity["outer_occurrence"], 1]
            break
    offer = {
        "batch": "Q0197-cover", "start": start,
        "context": {
            "admission": "A0", "admission_map": "M-" + start, "build": "B0",
            "descriptors": {"canonical": "K0", "hash": "H0", "profile": profile},
            "export": "b", "program": "P-" + start,
            "schedule": "no-external-interruption", "scope": "serial-root",
        },
        "pool": deepcopy(POOL), "admissions": {"h": "one"}, "offered": ["h"],
        "builtin_pool": ["empty", "none"], "declarations": [["a", 2]],
        "grant": {"W": 10000000, "C": 10000000} if grant is None else deepcopy(grant),
        "program": {"entry": "d", "definitions": program.definitions},
        "selection": selection,
    }
    return offer, tuple(identities)


def make_offer(profile, triples, **options):
    """One individually targeted component per triple; useful for stop controls."""
    return make_packed_offer(profile, ((key,) for key in triples), **options)
