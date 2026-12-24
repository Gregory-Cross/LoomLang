"""The verifier's own reading of an original start: which site, definition or binder each written name means.

It reads the start's bytes and nothing that a compiler or a build made, and imports only the standard library. It serves
P2-1 (SUBJECT-RECORD.md of SPEC-P2 R3, edition E2), P2-2 (SUBJECT-RECORD-E3.md, edition E3) and P2-3, which PROPOSED is P2-2
with the seven more operations of a prim that edition E4 has. A start that it cannot read in one way is Invalid. It looks for no other document error: the receiver has done that. Work is bounded by a Budget.
"""

import json


class Invalid(ValueError):
    pass


class Capped(ValueError):
    pass


def require(condition):
    if not condition:
        raise Invalid()


class Budget:
    def __init__(self, items, text_bytes):
        self.items = items
        self.text_bytes = text_bytes

    def count(self, amount):
        if amount > self.items:
            raise Capped()
        self.items -= amount

    def sequence(self, values, size=None, kind=tuple):
        require(type(values) is kind and (size is None or len(values) == size))
        self.count(len(values))
        return values

    def text(self, text, name=False):
        require(type(text) is str)
        if len(text) > self.text_bytes:
            raise Capped()
        if name:
            require(text != "" and "." not in text)
        require(all(c >= " " and c not in '"\\' for c in text))
        size = len(text.encode("utf-8", "strict"))
        if size > self.text_bytes:
            raise Capped()
        self.text_bytes -= size
        return text


# A JSON value keeps all that its text says: members in order, and the digits of a number. The three kinds never compare
# equal to each other, and arrays are lists.
class Members(tuple):
    pass


class Number(tuple):
    pass


def _number(digits):
    require(digits.isascii() and digits.isdecimal())
    return Number((digits,))


def _refuse(_):
    raise Invalid()


def _object(pairs):
    require(len(dict(pairs)) == len(pairs))
    return Members(pairs)


def parse(raw):
    """Strict JSON in UTF-8: unique members, naturals only, no escape."""
    require(b"\\" not in raw)
    try:
        return json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=_object, parse_int=_number,
                          parse_float=_refuse, parse_constant=_refuse)
    except RecursionError:
        raise Capped() from None
    except ValueError:
        raise Invalid() from None


def fields(value, *names):
    """The named members of an object that has these and no others."""
    require(type(value) is Members)
    index = dict(value)
    require(index.keys() == set(names))
    return [index[name] for name in names]


# The edition of a purchase: its version. Each version after the first writes the forms of E3, and has its own operations of a prim.
VERSIONS = {"a2-tuple-pair": "P2-1", "a2-pair": "P2-1", "a3a-pair": "P2-2", "a3b-pair": "P2-2", "a4-pair": "P2-3"}
PRIMS = {"P2-2": ("add", "sub", "compare")}
PRIMS["P2-3"] = (*PRIMS["P2-2"], "mul", "divmod", "shl", "shr", "and", "or", "xor")


class _Definition:
    """One definition, with the positions of its sites and parameters in written order."""

    def __init__(self, name, value, budget, new):
        require(type(value) is Members)
        self.name = budget.text(name, name=True)
        self.ruled = "rules" in dict(value)
        require(new or not self.ruled)
        parameters, body, sites = fields(value, "parameters", "rules" if self.ruled else "root", "sites")
        self.parameters = tuple(budget.text(x, name=True) for x in budget.sequence(parameters, kind=list))
        self.body = body
        self.sites = budget.sequence(sites, kind=Members)
        self.at = {}
        for position, (site, _) in enumerate(self.sites):
            self.at[budget.text(site, name=True)] = position
        names = set(self.parameters)
        require(len(names) == len(self.parameters) and not names & self.at.keys())
        require("entry" not in names and "entry" not in self.at)

    def site(self, name):
        require(type(name) is str and name in self.at)
        return self.at[name]


class _Reader:
    """The rows of one program. It is resolved once, and each site is reached by one way."""

    def __init__(self, definitions, budget, new, prims=()):
        self.budget, self.new, self.prims = budget, new, prims
        self.definitions = [_Definition(name, value, budget, new) for name, value in budget.sequence(definitions, kind=Members)]
        self.targets = {d.name: position for position, d in enumerate(self.definitions)}

    def pattern(self, value):
        """The pattern's row, and its one variable or None. A pattern has at most one part, so this is a chain."""
        heads, variable = [], None
        while True:
            require(type(value) is list and value)
            self.budget.count(len(value))
            if value[0] == "var":
                require(len(value) == 2)
                variable = self.budget.text(value[1], name=True)
                row = ("var", variable)
                break
            require(value[0] == "con" and len(value) == 4 and type(value[2]) is Number and type(value[3]) is list)
            heads.append((self.budget.text(value[1]), self.budget.text(value[2][0])))
            if not value[3]:
                choice, number = heads.pop()
                row = ("con", choice, number, ())
                break
            require(len(value[3]) == 1)
            value = value[3][0]
        for choice, number in reversed(heads):
            row = ("con", choice, number, (row,))
        return row, variable

    def node(self, d, item):
        """What a site says, with its children as names: the row's maker, and the steps of the walk below the site.

        A step is a child's name, or (spelling, binder, child's name) where the child is in the scope of a new binder.
        """
        self.budget.count(len(item) if type(item) is list else 1)
        require(type(item) is list and item and type(item[0]) is str)
        word, rest = item[0], item[1:]

        def children(values):
            return self.budget.sequence(values, kind=list)

        if word in ("local", "literal"):
            require(len(rest) == 1)
            self.budget.text(rest[0])
            return None, ()
        if word == "let":
            require(len(rest) == 2)
            return (word, *map(d.site, rest)), (rest[0], ("", ("let",), rest[1]))
        if word == "call":
            require(len(rest) == 2 and type(rest[0]) is str and rest[0] in self.targets)
            target = self.targets[rest[0]]
            arguments = children(rest[1])
            require(len(arguments) == len(self.definitions[target].parameters) > 0)
            return (word, target, tuple(map(d.site, arguments))), arguments
        if word == "tuple":
            require(len(rest) == 1)
            return (word, tuple(map(d.site, children(rest[0])))), rest[0]
        if word == "case":
            require(len(rest) == 3 and type(rest[1]) is Number)
            return (word, self.budget.text(rest[0]), self.budget.text(rest[1][0]), d.site(rest[2])), rest[2:]
        if word in ("get", "length") or word in ("add", "sub") and not self.new:
            require(len(rest) == (1 if word == "length" else 2))
            return (word, *map(d.site, rest)), rest
        if word == "prim" and self.new:
            require(len(rest) == 2 and type(rest[0]) is str and rest[0] in self.prims)
            sides = self.budget.sequence(rest[1], 2, kind=list)
            # Both sides may name one site. It is one subtree, in one scope.
            return (rest[0], *map(d.site, sides)), sides[:1] if sides[0] == sides[1] else sides
        require(word == "case_of" and self.new and len(rest) == 4)
        subject, choice, arms, otherwise = rest
        rows, steps = [], [subject]
        for position, arm in enumerate(children(arms)):
            number, body = self.budget.sequence(arm, 2, kind=list)
            require(type(number) is Number)
            rows.append((self.budget.text(number[0]), d.site(body)))
            steps.append((f"b{position}", ("arm", position), body))
        if otherwise is not None:
            steps.append(otherwise)
        return (word, d.site(subject), self.budget.text(choice), tuple(rows),
                () if otherwise is None else (d.site(otherwise),)), steps

    def walk(self, d, root, scope, rows):
        """Visit the tree below root. scope maps the parts of a written name, after the definition's,
        to the binders in scope that have it. The joined spellings of one long name would not be bounded by the start."""
        work = [("visit", root, None)]
        while work:
            action, name, binder = work.pop()
            if action == "open":
                scope.setdefault(name, []).append(binder)
                continue
            if action == "close":
                scope[name].pop()
                continue
            position = d.site(name)
            require(rows[position] is None)
            item = d.sites[position][1]
            row, steps = self.node(d, item)
            if row is None:
                if item[0] == "local":
                    owner, *key = item[1].split(".")  # no name holds a dot
                    require(owner == d.name)
                    binders = scope.get(tuple(key), ())
                    require(len(binders) == 1)  # two binders in scope can have one written name
                    row = ("local", *binders[0])
                else:
                    row = ("literal", item[1])
            rows[position] = row
            for step in reversed(steps):
                if type(step) is tuple:
                    suffix, (kind, *part), child = step
                    spelling = (name, suffix) if suffix else (name,)
                    work += [("close", spelling, None), ("visit", child, None), ("open", spelling, (kind, position, *part))]
                else:
                    work.append(("visit", step, None))

    def row(self, d):
        rows = [None] * len(d.sites)
        if d.ruled:
            form = []
            for number, rule in enumerate(self.budget.sequence(d.body, kind=list)):
                patterns, body = fields(rule, "patterns", "body")
                head, scope = [], {}
                for place, value in enumerate(self.budget.sequence(patterns, kind=list)):
                    pattern, variable = self.pattern(value)
                    head.append(pattern)
                    if variable is not None:  # a repeated variable is reported by E3; its first place stands for it
                        scope.setdefault((f"r{number}", variable), [("rule", number, place)])
                self.walk(d, body, scope, rows)
                form.append((tuple(head), d.site(body)))
            form = ("rules", tuple(form))
        else:
            self.walk(d, d.body, {(x,): [("param", place)] for place, x in enumerate(d.parameters)}, rows)
            form = ("root", d.site(d.body)) if self.new else d.site(d.body)
        require(None not in rows)
        return d.name, d.parameters, form, tuple((name, row) for (name, _), row in zip(d.sites, rows))


class Resolution:
    """The version of the purchase, its program resolved, and the members that its offer has to keep, in order."""

    def __init__(self, version, entry, definitions, retained):
        self.version, self.entry, self.definitions, self.retained = version, entry, definitions, retained
        self.occurrences = tuple((f, s, node[1]) for f, d in enumerate(definitions) for s, (_, node) in enumerate(d[3])
                                 if node[0] == "literal")


def resolve(raw, profile, budget):
    """Resolve the original start of a purchase for this profile."""
    require(type(profile) is str and profile in VERSIONS)
    version = VERSIONS[profile]
    start = parse(raw)
    require(type(start) is Members)
    index = dict(start)
    require({"context", "program"} <= index.keys() and not {"format", "subject", "observer"} & index.keys())
    context = index["context"]
    require(type(context) is Members and type(dict(context).get("descriptors")) is Members)
    require(dict(dict(context)["descriptors"]).get("profile") == profile)
    entry, definitions = fields(index["program"], "entry", "definitions")
    reader = _Reader(definitions, budget, version in PRIMS, PRIMS.get(version, ()))
    require(type(entry) is str and entry in reader.targets)
    position = reader.targets[entry]
    require(len(reader.definitions[position].parameters) == 1 and not reader.definitions[position].ruled)
    return Resolution(version, position, tuple(map(reader.row, reader.definitions)),
                      tuple(pair for pair in start if pair[0] != "program"))


def keeps(frame, retained):
    """Is this frame the offer of that start: the same members in the same order, then the three of the transport?"""
    offer = parse(frame)
    return (type(offer) is Members and tuple(offer[:-3]) == retained
            and {name for name, _ in offer[-3:]} == {"format", "subject", "observer"})
