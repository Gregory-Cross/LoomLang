"""Random start documents of edition 3, built from a seed.

The generator writes programs that mean something: it asks for an expression of a wanted kind (a
natural, a tuple, a case of some choice) and mostly gets one, so that operands usually fit. It
departs from the wanted kind now and then, so that every wrong-kind row is reached as well. In
profile a3b-pair it also writes analyses, rules, and recursions that count down or take data
apart. It does not decide what a program means. Only the two evaluators do.
"""

import json
import random

NATURAL, EMPTY, TUPLE, ANY = "natural", "empty", "tuple", "any"
BUILT_IN = {"option": 2, "order": 3, "truth": 2}


class Generator:
    # The ways to make an expression that are left out, by the names of their methods.
    without = ()
    # Whether a definition may lead back to itself.
    recursive = True

    def __init__(self, seed, profile):
        self.r = random.Random(f"{profile}/{seed}")
        self.profile = profile
        self.branching = profile == "a3b-pair"
        self.pool = {}
        self.labels = {}
        self.choices = dict(BUILT_IN)
        self.definitions = {}
        self.signatures = {}
        names = ["a", "b", "list", "é⊕ ", "", "x-y"]
        self.declared = {n: self.r.choice([0, 1, 2, 2, 3, 4]) for n in names if self.chance(0.4)}
        self.choices |= self.declared
        # What the payload of each case usually is, so that patterns find something to match.
        kinds = [NATURAL, EMPTY, TUPLE, ANY]
        self.payloads = {
            (name, j): self.r.choice([*kinds, self.r.choice([*map(self.case, self.usable())])])
            for name, count in self.choices.items()
            for j in range(count)
        }
        self.payloads |= {("order", j): EMPTY for j in range(3)}

    def chance(self, probability):
        return self.r.random() < probability

    def some_kind(self):
        r = self.r
        kinds = [NATURAL] * 4 + [TUPLE] * 2 + [self.case("order"), ANY]
        return r.choice([*kinds, *[self.case(r.choice(self.usable()))] * (3 if self.branching else 1)])

    @staticmethod
    def case(name):
        return ("case", name)

    def usable(self):
        return [name for name, count in self.choices.items() if count > 0]

    def number(self):
        r = self.r
        kind = r.random()
        if kind < 0.5:
            return r.randrange(9)
        if kind < 0.7:
            return max(0, 2 ** r.choice([3, 8, 31, 32, 53, 62, 63, 64, 65, 127, 128, 129, 192])
                       + r.choice([-1, 0, 1]))
        return r.getrandbits(r.choice([5, 12, 60, 64, 90, 130, 130, 500]))

    # The pool holds each content once.

    def entry(self, key, content):
        if key not in self.labels:
            label = f"v{len(self.pool)}" if self.chance(0.97) else f"{len(self.pool)}.é "
            self.labels[key] = label
            self.pool[label] = content
        return self.labels[key]

    def natural(self, x):
        digits = bin(x)[:1:-1]
        spelled = ["natural", len(digits), digits] if self.chance(0.3) else x
        return self.entry(("natural", x), spelled)

    def tuple(self, labels):
        return self.entry(("tuple", *labels), ["tuple", list(labels)])

    def case_value(self, name, count, j, payload):
        return self.entry((name, count, j, payload), ["case", name, count, j, payload])

    def value(self, kind, depth=3):
        """The label of a random value that usually has this kind."""
        if self.chance(0.05):
            kind = ANY
        if kind == ANY:
            kind = self.some_kind()
        if kind == NATURAL or kind == ANY or depth == 0 and kind != EMPTY:
            return self.natural(self.number())
        if kind == EMPTY:
            return self.tuple([])
        if kind == TUPLE:
            size = self.r.choice([0, 1, 2, 2, 3, 5])
            return self.tuple([self.value(ANY, depth - 1) for _ in range(size)])
        name = kind[1]
        j = self.r.randrange(self.choices[name])
        payload = self.value(self.payloads[name, j], depth - 1)
        return self.case_value(name, self.choices[name], j, payload)

    # Expressions. `scope` lists the binders in scope with the usual kind of their values.

    def site(self, form):
        name = f"n{len(self.sites)}"
        if self.chance(0.04):
            odd = self.r.choice(["r0", "r1", "b0", "é x", "⟨"])
            name = name if odd in self.sites else odd
        self.sites[name] = form
        return name

    def reserve(self):
        """The name of a site whose form comes later, because its binder is needed first."""
        return self.site(None)

    def literal(self, kind):
        return self.site(["literal", self.value(kind)])

    def small(self, x):
        return self.site(["literal", self.natural(x)])

    def local(self, binder):
        return self.site(["local", binder])

    def expression(self, kind, scope, depth, operand=False):
        """An expression that usually has this kind. An operand of a primitive is no analysis."""
        r = self.r
        if self.chance(0.06):
            kind = ANY
        fitting = [binder for binder, held in scope if held == kind or ANY in (held, kind)]
        if depth <= 0 or self.chance(0.12):
            if fitting and self.chance(0.75):
                return self.local(r.choice(fitting))
            if scope and self.chance(0.1):
                return self.local(r.choice(scope)[0])
            return self.literal(kind)
        ways = [self.let, self.let]
        if any(kind in (held, ANY) for _, held in self.signatures.values()):
            ways += [self.call] * (6 if self.branching else 3)
        if self.branching and not operand:
            ways += [self.analysis] * 4
        if kind in (NATURAL, ANY):
            ways += [self.arithmetic] * 5 + [self.length, self.get]
        if kind in (EMPTY, TUPLE, ANY):
            ways += [self.build_tuple] * 3
        if kind == ANY:
            ways += [self.get]
        if kind[0] == "case":
            ways += [self.construct] * 3
        if kind == self.case("order"):
            ways += [self.compare] * 6
        ways = [way for way in ways if way.__name__ not in self.without]
        if not ways:
            return self.literal(kind)
        return r.choice(ways)(kind, scope, depth - 1, operand)

    def let(self, kind, scope, depth, operand):
        name = self.reserve()
        held = self.some_kind()
        first = self.expression(held, scope, depth)
        inner = [*scope, (f"{self.name}.{name}", held)]
        self.sites[name] = ["let", first, self.expression(kind, inner, depth, operand)]
        return name

    def call(self, kind, scope, depth, operand):
        fitting = [name for name, (_, held) in self.signatures.items() if kind in (held, ANY)]
        name = self.r.choice(fitting)
        parameters = self.signatures[name][0]
        return self.site(["call", name, [self.expression(k, scope, depth) for k in parameters]])

    def arithmetic(self, kind, scope, depth, operand):
        return self.primitive(self.r.choice(["add", "add", "sub"]), scope, depth)

    def compare(self, kind, scope, depth, operand):
        return self.primitive("compare", scope, depth)

    def primitive(self, operation, scope, depth):
        left = self.expression(NATURAL, scope, depth, operand=True)
        if self.chance(0.1):
            return self.site(["prim", operation, [left, left]])
        right = self.expression(NATURAL, scope, depth, operand=True)
        return self.site(["prim", operation, [left, right]])

    def length(self, kind, scope, depth, operand):
        return self.site(["length", self.expression(TUPLE, scope, depth, operand=True)])

    def get(self, kind, scope, depth, operand):
        subject = self.expression(TUPLE, scope, depth, operand=True)
        if self.chance(0.8):
            return self.site(["get", subject, self.small(self.r.choice([0, 0, 0, 1, 1, 2, 3]))])
        return self.site(["get", subject, self.expression(NATURAL, scope, depth, operand=True)])

    def build_tuple(self, kind, scope, depth, operand):
        size = 0 if kind == EMPTY else self.r.choice([0, 1, 2, 2, 3])
        return self.site(["tuple", [self.expression(ANY, scope, depth) for _ in range(size)]])

    def construct(self, kind, scope, depth, operand):
        name = kind[1]
        j = self.r.randrange(self.choices[name])
        payload = self.expression(self.payloads[name, j], scope, depth)
        return self.site(["case", name, j, payload])

    def analysis(self, kind, scope, depth, operand):
        r = self.r
        choice = r.choice(["order", "option", *self.choices])
        count = self.choices[choice]
        subject = self.expression(self.case(choice) if count else ANY, scope, depth)
        name = self.reserve()
        numbers = r.sample(range(count), r.randrange(count + 1))
        branches = []
        for position, j in enumerate(numbers):
            binder = (f"{self.name}.{name}.b{position}", self.payloads[choice, j])
            branches.append([j, self.expression(kind, [*scope, binder], depth)])
        needs_else = len(numbers) < count or self.chance(0.2)
        otherwise = self.expression(kind, scope, depth) if needs_else else None
        self.sites[name] = ["case_of", subject, choice, branches, otherwise]
        return name

    # Definitions.

    def define(self, name, kinds, result):
        """A definition with a random body."""
        self.start(name, kinds)
        if self.branching and name != self.top and self.chance(0.7):
            rules = [self.rule(i, kinds, result) for i in range(self.r.choice([1, 2, 2, 3, 4]))]
            if self.chance(0.3):
                rules.append(self.rule(len(rules), kinds, result, certain=True))
                if self.chance(0.2):
                    rules.append(self.rule(len(rules), kinds, result))
            self.finish(rules=rules)
        else:
            depth = self.r.choice([1, 2, 3, 4] if self.branching else [2, 3, 4, 5])
            self.finish(root=self.expression(result, self.parameters(kinds), depth))

    def start(self, name, kinds):
        self.name, self.sites = name, {}
        self.parameter_names = self.r.sample(["p", "q", "x", "ñ", "r9"], len(kinds))

    def parameters(self, kinds):
        return [(f"{self.name}.{p}", kind) for p, kind in zip(self.parameter_names, kinds)]

    def finish(self, **body):
        sites = self.shuffled(self.sites)
        self.definitions[self.name] = {"parameters": self.parameter_names, "sites": sites, **body}

    def rule(self, i, kinds, result, certain=False):
        names = ["x", "y", "z", "b0", "entry", "w", "k"]
        self.r.shuffle(names)
        scope = []

        def pattern(kind, depth):
            if certain or depth == 0 or kind[0] != "case" and self.chance(0.9) or self.chance(0.3):
                variable = names.pop()
                scope.append((f"{self.name}.r{i}.{variable}", kind))
                return ["var", variable]
            choice = kind[1] if kind[0] == "case" else self.r.choice(self.usable())
            j = self.r.randrange(self.choices[choice])
            payload = self.payloads[choice, j]
            if payload == EMPTY and self.chance(0.6) or self.chance(0.1):
                return ["con", choice, j, []]
            return ["con", choice, j, [pattern(payload, depth - 1)]]

        head = [pattern(kind, 3) for kind in kinds]
        return {"patterns": head, "body": self.expression(result, scope, self.r.choice([1, 2, 3]))}

    def countdown(self, name):
        """A recursion on a natural that falls by one or more, with some accumulated value."""
        r = self.r
        tail = self.chance(0.6)
        choice, j = r.choice(list(self.payloads))
        held = r.choice([NATURAL, NATURAL, TUPLE, self.case(choice)])
        kinds = [NATURAL, held]
        self.start(name, kinds)
        self.signatures[name] = (kinds, held if tail else NATURAL)
        n, x = (binder for binder, _ in self.parameters(kinds))
        less = ["prim", "sub", [self.local(n), self.small(r.choice([1, 1, 1, 2]))]]
        if tail:
            step = r.choice([
                lambda: self.site(["prim", "add", [self.local(x), self.local(n)]]),
                lambda: self.site(["prim", "add", [same := self.local(x), same]]),
                lambda: self.site(["tuple", [self.local(n), self.local(x)]]),
                lambda: self.site(["case", choice, j, self.local(x)]),
                lambda: self.expression(held, self.parameters(kinds), 2),
            ])
            again = self.site(["call", name, [self.site(less), step()]])
            if self.chance(0.3):
                again = self.site(["let", self.expression(ANY, self.parameters(kinds), 1), again])
            done = self.local(x)
        else:
            inner = self.site(["call", name, [self.site(less), self.local(x)]])
            again = self.site(["prim", r.choice(["add", "sub"]), [self.local(n), inner]])
            done = self.expression(NATURAL, self.parameters(kinds), 1)
        test = self.site(["prim", "compare", [self.local(n), self.small(0)]])
        cases = [[1, done]] if self.chance(0.7) else [[2, again], [1, done]]
        otherwise = again if len(cases) == 1 else self.literal(held)
        self.finish(root=self.site(["case_of", test, "order", cases, otherwise]))

    def fold(self, name):
        """A recursion that takes a list apart by rules: an end case, or a case with a pair of an
        item and the rest."""
        r = self.r
        choice = r.choice([name for name, count in self.choices.items() if count > 1])
        end, more = r.sample(range(self.choices[choice]), 2)
        self.start(name, [ANY, NATURAL])
        binder = f"{name}.r1"
        part = lambda i: self.site(["get", self.local(f"{binder}.x"), self.small(i)])
        item = self.site(["prim", r.choice(["add", "sub", "add"]), [self.local(f"{binder}.a"), part(0)]])
        if self.chance(0.7):
            body = self.site(["call", name, [part(1), item]])
        else:
            rest = self.site(["call", name, [part(1), self.local(f"{binder}.a")]])
            body = self.site(["tuple", [item, rest]])
        rules = [
            {"patterns": [["con", choice, end, []], ["var", "a"]], "body": self.local(f"{name}.r0.a")},
            {"patterns": [["con", choice, more, [["var", "x"]]], ["var", "a"]], "body": body},
        ]
        self.finish(rules=rules)
        self.signatures[name] = ([ANY, NATURAL], ANY)
        value = self.case_value(choice, self.choices[choice], end, self.tuple([]))
        if self.chance(0.2):
            value = self.value(ANY)
        for _ in range(r.randrange(7)):
            pair = self.tuple([self.natural(self.number()), value])
            value = self.case_value(choice, self.choices[choice], more, pair)
        return value

    def document(self, start):
        r = self.r
        names = r.sample(["d", "f", "g", "h", "é d", "r0"], r.choice([1, 2, 2, 3, 4]))
        self.top = names[0]
        kind = self.some_kind()
        signatures = {
            name: ([self.some_kind() for _ in range(r.choice([1, 1, 2, 3]))], self.some_kind())
            for name in names
        }
        signatures[self.top] = ([kind], self.some_kind())
        # A definition calls those before it in this list. Now and then it can call itself or
        # those after it, and then it often runs until the grant ends.
        loops = []
        for name in reversed(names):
            if self.branching and name != self.top and self.chance(0.4):
                if self.chance(0.6):
                    self.countdown(name)
                    # A small count, so that the loop ends within the grant.
                    loops.append((name, self.natural(r.randrange(12))))
                else:
                    loops.append((name, self.fold(name)))
                continue
            if self.chance(0.1) and self.recursive:
                self.signatures = {**signatures, **self.signatures}
            elif self.chance(0.1) and self.recursive:
                self.signatures[name] = signatures[name]
            if name == self.top and loops and self.chance(0.7):
                loop, first = r.choice(loops)
                self.start(name, [kind])
                held = self.signatures[loop][0][1]
                second = self.expression(held, self.parameters([kind]), 1)
                self.finish(root=self.site(["call", loop, [self.site(["literal", first]), second]]))
            else:
                self.define(name, *signatures[name])
            self.signatures[name] = signatures[name]
        offered = self.value(kind)
        reserved = []
        if self.chance(0.8):
            reserved = [self.tuple([]), self.case_value("option", 2, 0, self.tuple([]))]
        if self.chance(0.1):
            reserved += [r.choice(list(self.pool))] * r.choice([1, 2])
        if self.chance(0.1):
            # No root reaches this one, so its choice does not matter.
            self.case_value("ghost", 1, 7, self.natural(3))
        declarations = list(map(list, self.declared.items()))
        r.shuffle(declarations)
        context = {
            "admission": "A0", "admission_map": "M", "build": "B0",
            "descriptors": {"canonical": "K0", "hash": "H0", "profile": self.profile},
            "export": "b", "program": "P", "scope": "serial-root", "schedule": self.schedule(),
        }
        return {
            "admissions": {"h0": offered, **({"h1": offered} if self.chance(0.1) else {})},
            "batch": "random", "builtin_pool": reserved, "context": context,
            "declarations": dict(declarations) if self.chance(0.3) else declarations,
            "grant": {"W": 0, "C": 0}, "offered": ["h0"], "pool": self.pool,
            "program": {"entry": self.top, "definitions": self.shuffled(self.definitions)},
            "selection": self.event() if self.chance(0.96) else ["d", "nowhere", 1], "start": start,
        }

    def shuffled(self, members):
        members = list(members.items())
        self.r.shuffle(members)
        return dict(members)

    def event(self):
        """A priced event of the program, and a visit that a run often reaches."""
        events = [(self.top, "entry")]
        for name, definition in self.definitions.items():
            sites = definition["sites"].items()
            events += [(name, site) for site, form in sites if form[0] not in ("let", "case_of")]
        # Most runs stay near the entry, so give its own sites more weight.
        events += [event for event in events if event[0] == self.top] * 2
        return [*self.r.choice(events), self.r.choice([1, 1, 1, 1, 2, 2, 3, 5, 10**25])]

    def schedule(self):
        if self.chance(0.75):
            return "no-external-interruption"
        after = self.r.choice(["before-quote", "hold", "commit"])
        cause = self.r.choice(["timer", "", "host said é"])
        return {"selection": self.event(), "after": after, "cause": cause}


def spell(value, r):
    """JSON text, sometimes with white space between the tokens."""
    if r.random() < 0.8:
        return json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode()
    space = r.choice(["\n", "\t", "\r\n", "  "])
    return json.dumps(value, ensure_ascii=False, indent=space, separators=(" , ", " : ")).encode()
