"""Evaluator for profile a4-live, written from TEXT.md and IFACE.md alone."""
import sys
import threading

BUILTIN_CHOICES = {"option": 2, "order": 3, "truth": 2}


class Value:
    """A natural, tuple or case. name is None for a value of the document."""
    __slots__ = ("kind", "num", "parts", "choice", "count", "index", "name", "cost")

    def __init__(self, kind, num=0, parts=(), choice=None, count=0, index=0):
        self.kind, self.num, self.parts = kind, num, tuple(parts)
        self.choice, self.count, self.index = choice, count, index
        self.name, self.cost = None, 0


def natural(n):
    return Value("natural", num=n)


def tuple_of(parts):
    return Value("tuple", parts=parts)


def case_of_choice(choice, count, index, payload):
    return Value("case", parts=(payload,), choice=choice, count=count, index=index)


# Values of the document that events answer with: they count nothing (L-c, Values).
EMPTY = tuple_of(())
NONE = case_of_choice("option", 2, 0, EMPTY)


class RunEnds(Exception):
    """The run ends before a value is returned; end is the interface's end member."""
    def __init__(self, end):
        self.end = end


def bits(x):
    """Binary length, bits(0) = 1."""
    return max(1, x.bit_length())


def h(v):
    """Width of a natural, 1 for a tuple or a case."""
    return bits(v.num) if v.kind == "natural" else 1


def show(v):
    """The printed value."""
    if v.kind == "natural":
        return str(v.num)
    if v.kind == "tuple":
        return "⟨" + ",".join(show(p) for p in v.parts) + "⟩"
    return f"{v.choice}.{v.index}({show(v.parts[0])})"


def numeral(x):
    """A JSON numeral, or ["natural",w,s] with the lowest binary digit first."""
    if isinstance(x, int):
        return x
    return sum(int(digit) << place for place, digit in enumerate(x[2]))


class Definition:
    """What L-b and L-c read off the text of one definition: its jumps and its room."""

    def __init__(self, name, body):
        self.name, self.sites = name, body["sites"]
        self.parameters = body["parameters"]
        self.root, self.rules = body.get("root"), body.get("rules")
        self.by_rules = "rules" in body
        self.jumps = set()
        starts = [rule["body"] for rule in self.rules] if self.by_rules else [self.root]
        for site in starts:
            self.find_jumps(site)
        # room(D) = 1 + k + r(root), or 1 + k + the largest v + r(body) of the rules.
        if self.by_rules:
            need = max((sum(map(count_variables, rule["patterns"])) + self.r(rule["body"])
                        for rule in self.rules), default=0)
        else:
            need = self.r(self.root)
        self.room = 1 + len(self.parameters) + need

    def find_jumps(self, site):
        """Whole-result position: through let bodies, branches and elses only."""
        form = self.sites[site]
        if form[0] == "let":
            self.find_jumps(form[2])
        elif form[0] == "case_of":
            for _, body in form[3]:
                self.find_jumps(body)
            if form[4] is not None:
                self.find_jumps(form[4])
        elif form[0] == "call" and form[1] == self.name:
            self.jumps.add(site)

    def r(self, site):
        """The table r(e)."""
        form = self.sites[site]
        if form[0] == "let":
            return max(self.r(form[1]), 1 + self.r(form[2]))
        if form[0] == "case_of":
            needs = [self.r(form[1])] + [1 + self.r(body) for _, body in form[3]]
            if form[4] is not None:
                needs.append(self.r(form[4]))
            return max(needs)
        return max([1] + [i + self.r(e) for i, e in enumerate(children(form))])


def children(form):
    """Children of a priced form in written order."""
    kind = form[0]
    if kind in ("local", "literal"):
        return []
    if kind == "tuple":
        return form[1]
    if kind in ("call", "prim"):
        return form[2]
    if kind == "case":
        return [form[3]]
    return form[1:]  # length, get


def count_variables(pattern):
    """Variables in a rule's head, read or not."""
    if pattern[0] == "var":
        return 1
    return sum(map(count_variables, pattern[3]))


class Run:
    def __init__(self, document):
        grant = document["grant"]
        self.W, self.C, self.L = (numeral(grant[m]) for m in "WCL")
        self.choices = dict(BUILTIN_CHOICES)
        self.choices.update((name, numeral(n)) for name, n in document.get("declarations", []))
        self.pool_text = {**as_map(document.get("builtin_pool")), **document["pool"]}
        self.pool = {}
        program = document["program"]
        self.entry = program["entry"]
        self.definitions = {n: Definition(n, d) for n, d in program["definitions"].items()}
        offered = document["offered"]
        handle = offered if isinstance(offered, str) else list(offered)[0]
        self.input = self.pooled(document["admissions"][handle])
        schedule = (document.get("context") or {}).get("schedule")
        self.schedule = schedule if isinstance(schedule, dict) else None
        self.holders = []      # every current holder (L-b), innermost last
        self.activations = []  # [definition, number of holders below its parameters]
        self.visits = {}       # site -> visits so far, over the whole run
        self.formed = 0        # values formed so far
        self.events, self.largest = [], 0

    def pooled(self, label):
        """A value of the document."""
        if label not in self.pool:
            text = self.pool_text[label]
            if isinstance(text, int) or text[0] == "natural":
                value = natural(numeral(text))
            elif text[0] == "tuple":
                value = tuple_of([self.pooled(x) for x in text[1]])
            else:
                _, choice, count, index, payload = text
                value = case_of_choice(choice, numeral(count), numeral(index),
                                       self.pooled(payload))
            self.pool[label] = value
        return self.pool[label]

    # ---- the amount alive ----

    def values_alive(self):
        """V: costs of all formed values that a holder reaches, each counted once."""
        seen, todo, total = set(), list(self.holders), 0
        while todo:
            v = todo.pop()
            # A value of the document counts nothing and has only document values in it.
            if v.name is None or v.name in seen:
                continue
            seen.add(v.name)
            total += v.cost
            todo.extend(v.parts)
        return total

    def rooms_open(self):
        """R: rooms of all open activations."""
        return sum(definition.room for definition, _ in self.activations)

    # ---- one event ----

    def event(self, definition, occurrence, kind, w, c, room=0, forms=None):
        """Visit, checks, payment. forms is the value that the event makes, if any."""
        site = f"{definition}.{occurrence}"
        visit = self.visits[site] = self.visits.get(site, 0) + 1
        # "before-quote" comes before every check.
        self.stop("before-quote", definition, occurrence, visit, None)
        # W refuses first, then C.
        if w > self.W:
            raise RunEnds(["refused", "work", site, visit, None])
        if c > self.C:
            raise RunEnds(["refused", "construction", site, visit, None])
        # Growth is the construction, or the room of the activation opened.
        # Only an event with growth is checked against L, last, operands still held.
        growth, check = c + room, None
        if growth:
            V, R = self.values_alive(), self.rooms_open()
            need = V + R + growth
            check = [V, R, growth, self.L, max(0, need - self.L), need <= self.L]
            if need > self.L:
                raise RunEnds(["refused", "live", site, visit, check])
        # "hold" is after the full hold: checks passed, nothing paid.
        self.stop("hold", definition, occurrence, visit, check)
        # Commit: pay; the k-th value formed in the run has the name ["formed",k].
        self.W -= w
        self.C -= c
        name = None
        if forms is not None:
            self.formed += 1
            forms.name, forms.cost = self.formed, c
            name = ["formed", self.formed]
        if check:
            self.largest = max(self.largest, need)
        self.events.append([site, visit, kind, [w, c], name, check])
        # "commit" is after the payment, before a jump ends any binding.
        self.stop("commit", definition, occurrence, visit, None)

    def stop(self, after, definition, occurrence, visit, check):
        """The scheduled interruption, at its site, visit and place."""
        s = self.schedule
        if s and s["after"] == after and list(s["selection"]) == [definition, occurrence, visit]:
            raise RunEnds(["interrupted", after, s["cause"],
                           f"{definition}.{occurrence}", visit, check])

    # ---- activations ----

    def start(self, definition, arguments):
        """Arguments become parameters; choose a rule. Returns the body and its names."""
        d = definition.name
        self.holders.extend(arguments)
        if not definition.by_rules:
            return definition.root, {f"{d}.{p}": a
                                     for p, a in zip(definition.parameters, arguments)}
        for n, rule in enumerate(definition.rules):
            found = []
            if all(self.match(p, a, found) for p, a in zip(rule["patterns"], arguments)):
                # A selected rule's variables are held; one that fails holds nothing.
                self.holders.extend(v for _, v in found)
                return rule["body"], {f"{d}.r{n}.{x}": v for x, v in found}
        # No rule matches: failure, and the call stays paid.
        raise RunEnds(["failure", d, [show(a) for a in arguments]])

    def match(self, pattern, value, found):
        if pattern[0] == "var":
            found.append((pattern[1], value))
            return True
        _, choice, index, below = pattern
        if not (self.is_case(value, choice) and value.index == index):
            return False
        payload = value.parts[0]
        if below:
            return self.match(below[0], payload, found)
        return payload.kind == "tuple" and not payload.parts

    def is_case(self, value, choice):
        """A case of this choice: same name and count."""
        return (value.kind == "case" and value.choice == choice
                and value.count == self.choices[choice])

    def invoke(self, definition, arguments):
        """After an ordinary call's Commit (or the entry's): open, evaluate, return."""
        base = len(self.holders)
        self.activations.append([definition, base])
        site, names = self.start(definition, arguments)
        result = self.evaluate_site(definition, site, names)
        # The activation returned: its parameters and its room end.
        del self.holders[base:]
        self.activations.pop()
        return result

    # ---- sites ----

    def evaluate_site(self, definition, site, names):
        """Value of a site. Let bodies, branches and jumps go round the loop."""
        mark, d = len(self.holders), definition.name
        while True:
            form = definition.sites[site]
            if form[0] == "let":
                # The binder holds from the initializer's return.
                value = self.evaluate_site(definition, form[1], names)
                self.holders.append(value)
                names[f"{d}.{site}"] = value
                site = form[2]
                continue
            if form[0] == "case_of":
                # An analysis is counted when it starts; it has no price.
                key = f"{d}.{site}"
                self.visits[key] = self.visits.get(key, 0) + 1
                _, subject_site, choice, branches, otherwise = form
                # The subject's holder ends at the selection. Nothing is checked in
                # between, so it need not be entered in the list of holders.
                subject = self.evaluate_site(definition, subject_site, names)
                if not self.is_case(subject, choice):
                    result = NONE  # any other subject, also where there is an else
                    break
                for n, (index, body) in enumerate(branches):
                    if index == subject.index:
                        payload = subject.parts[0]
                        self.holders.append(payload)
                        names[f"{key}.b{n}"] = payload
                        site = body
                        break
                else:
                    site = otherwise
                continue
            # A priced form: children in written order, each held as an operand.
            first = len(self.holders)
            for child in children(form):
                self.holders.append(self.evaluate_site(definition, child, names))
            operands = self.holders[first:]
            if form[0] == "call":
                called = self.definitions[form[1]]
                if site in definition.jumps:
                    # A jump: growth 0; all old bindings end; the room is taken over.
                    self.event(d, site, "call", 1, 0)
                    mark = self.activations[-1][1]
                    del self.holders[mark:]
                    site, names = self.start(definition, operands)
                    continue
                self.event(d, site, "call", 1, 0, room=called.room)
                del self.holders[first:]  # the arguments become the parameters
                result = self.invoke(called, operands)
            else:
                result = self.operate(d, site, form, operands, names)
            break
        # Bindings and operands go once the result has its holder (the caller takes it).
        del self.holders[mark:]
        return result

    def operate(self, d, site, form, operands, names):
        """Prices and results of every priced form but the call."""
        kind = form[1] if form[0] == "prim" else form[0]
        if kind == "local":
            self.event(d, site, kind, 1, 0)
            return names[form[1]]
        if kind == "literal":
            self.event(d, site, kind, 1, 0)
            return self.pooled(form[1])
        widths = sum(map(h, operands))
        if kind == "tuple":
            j, result = len(operands), tuple_of(operands)
            self.event(d, site, kind, 1 + j + widths, 1 + j, forms=result)
            return result
        if kind == "case":
            result = case_of_choice(form[1], self.choices[form[1]], form[2], operands[0])
            self.event(d, site, kind, widths + 2, 2, forms=result)
            return result
        kinds = [v.kind for v in operands]
        if kind == "length" and kinds == ["tuple"]:
            j = len(operands[0].parts)
            result = natural(j)
            self.event(d, site, kind, 1 + bits(j), bits(j), forms=result)
            return result
        if kind == "get" and kinds == ["tuple", "natural"]:
            fields, i = operands[0].parts, operands[1].num
            self.event(d, site, kind, 1 + 1 + bits(i), 0)
            return fields[i] if i < len(fields) else NONE
        if kind in ("add", "sub", "compare") and kinds == ["natural", "natural"]:
            x, y = (v.num for v in operands)
            a, b = bits(x), bits(y)
            m, p = max(a, b), bits(2 * (a + b + 2))
            if kind == "add":
                result = natural(x + y)
                w, c = a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(x + y)
            elif kind == "sub":
                result = natural(max(0, x - y))
                w, c = a + b + a + 4 * p + 2 * (m + 1), bits(result.num)
            else:
                order = 0 if x < y else 1 if x == y else 2
                result = case_of_choice("order", 3, order, EMPTY)
                w, c = a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2
            self.event(d, site, kind, w, c, forms=result)
            return result
        # Operands of other kinds: none, nothing formed.
        self.event(d, site, kind, 1 + widths, 0)
        return NONE

    def whole(self):
        """The entry is the first event; the input becomes its parameter."""
        try:
            entry = self.definitions[self.entry]
            self.event(self.entry, "entry", "entry", 1, 0, room=entry.room)
            end = ["return", show(self.invoke(entry, [self.input]))]
        except RunEnds as stop:
            end = stop.end
        return {"end": end, "events": self.events, "largest": self.largest}


def as_map(x):
    return x if isinstance(x, dict) else {}


def evaluate(document):
    # One or more absent grants are one ground of refusal; zero is present.
    if any(member not in document["grant"] for member in "WCL"):
        return {"end": ["report"], "events": [], "largest": None}
    box = {}

    def work():
        try:
            box["answer"] = Run(document).whole()
        except BaseException as error:  # handed to the caller below
            box["error"] = error

    # Deep (non-jump) recursion of the program is recursion here: a large stack.
    old = sys.getrecursionlimit(), threading.stack_size(512 * 1024 * 1024)
    old_digits = sys.get_int_max_str_digits()
    sys.setrecursionlimit(1_000_000)
    sys.set_int_max_str_digits(0)
    try:
        thread = threading.Thread(target=work)
        thread.start()
        thread.join()
    finally:
        sys.setrecursionlimit(old[0])
        threading.stack_size(old[1])
        sys.set_int_max_str_digits(old_digits)
    if "error" in box:
        raise box["error"]
    return box["answer"]
