"""Own random programs of edition 3: contrib/evaluator-rust against reference/ocaml, the whole record byte for byte.

python3 -B draw.py RUST REFERENCE FIRST COUNT [--quiet]

Written for this review, without code of the pull request. Each number draws one program: pool, choices, one to four definitions, some by rules, calls
in every direction (the grant ends a recursion), lets, analyses, tuples, cases, primitives, length and get, wrong kinds included. It runs three times
under both observers: with a large grant; with a grant that ends it at a drawn event, exactly enough or one short in work or construction; and with a
stop that the schedule orders at a drawn event, before the quote, under the hold or after the Commit, sometimes with too small a grant as well.
Exit 0 only if every exit and every byte is the same, no kind of ending is missing, and both evaluators ran at least one of each kind of event."""
import collections, json, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

RUST, REF, FIRST, COUNT = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
dump = lambda d: json.dumps(d, separators=(",", ":"), ensure_ascii=False).encode()
ODD = ["", "x/y", "é⊕", "𝄞", " ", "～\u2028"]


class Draw:
    def __init__(self, r):
        self.r, self.a3b = r, r.random() < 0.85
        self.choices = {"option": 2, "order": 3, "truth": 2}
        self.declared = [[n, r.choice([0, 1, 2, 3, 5])] for n in r.sample(["a", "bee", "c c", "é", "zz"], r.randrange(3))]
        self.choices.update(self.declared)
        self.pool, self.seen = {}, set()
        self.pool["n0"] = first = r.randrange(300)
        self.seen.add(("n", first))
        for _ in range(r.randint(2, 9)):
            self.entry()
        names = ["d"] + r.sample(["f", "g", "h", "e", "é"], r.randint(0, 3))
        self.shape = {n: 1 if n == "d" else r.choice([1, 1, 2, 3]) for n in names}
        self.definitions = {}
        for n in names:
            self.define(n)

    def entry(self):
        r, labels = self.r, list(self.pool)
        kind = r.random()
        if kind < 0.5 or not labels:
            n = r.choice([0, 1, 2, 3, 7, 8, 255, r.getrandbits(r.choice([4, 16, 63, 64, 65, 130]))])
            value, same = n, ("n", n)
            if r.random() < 0.3:
                value = ["natural", max(1, n.bit_length()), bin(n)[2:][::-1]]
        elif kind < 0.75:
            fields = [r.choice(labels) for _ in range(r.choice([0, 0, 1, 2, 3, 9]))]
            value, same = ["tuple", fields], ("t", *fields)
        else:
            choice = r.choice([c for c in self.choices if self.choices[c]])
            count = self.choices[choice]
            empties = [l for l in labels if self.pool[l] == ["tuple", []]]
            j, payload = r.randrange(count), r.choice(empties if empties and r.random() < 0.5 else labels)
            value, same = ["case", choice, count, j, payload], ("c", choice, count, j, payload)
        if same not in self.seen:
            self.seen.add(same)
            self.pool[r.choice(["v", "w", "é", "natural-zero"]) + str(len(self.pool))] = value

    def define(self, name):
        r = self.r
        self.name, self.sites = name, {}
        parameters = [f"p{i}" for i in range(self.shape[name])]
        if name != "d" and self.a3b and r.random() < 0.6:
            rules = []
            for i in range(r.randint(1, 4)):
                scope, patterns = [], []
                for k in range(len(parameters)):
                    patterns.append(self.pattern(r.choice([0, 0, 1, 1, 2, 3]), f"x{k}", scope, i))
                rules.append({"patterns": patterns, "body": self.site(r.randint(0, 3), scope)})
            if r.random() < 0.6:
                scope = [f"{name}.r{len(rules)}.x{k}" for k in range(len(parameters))]
                rules.append({"patterns": [["var", f"x{k}"] for k in range(len(parameters))], "body": self.site(r.randint(0, 3), scope)})
            self.definitions[name] = {"parameters": parameters, "rules": rules, "sites": self.sites}
        else:
            root = self.site(r.randint(2, 6), [f"{name}.{p}" for p in parameters])
            self.definitions[name] = {"parameters": parameters, "root": root, "sites": self.sites}

    def pattern(self, depth, variable, scope, rule):
        r = self.r
        if depth == 0:
            scope.append(f"{self.name}.r{rule}.{variable}")
            return ["var", variable]
        choice = r.choice([c for c in self.choices if self.choices[c]] + ["option"] * 3)
        inner = [] if depth == 1 and r.random() < 0.4 else [self.pattern(depth - 1, variable, scope, rule)]
        return ["con", choice, r.randrange(self.choices[choice]), inner]

    def site(self, depth, scope):
        r = self.r
        me = f"s{len(self.sites)}"
        self.sites[me] = None
        kinds = ["local"] * 3 * bool(scope) + ["literal"] * 2
        if depth:
            kinds = ["tuple", "tuple", "case", "case", "add", "sub", "compare", "compare", "get", "get", "length", "let", "let", "call", "call", "call", "local", "literal"] + ["analysis"] * 4 * self.a3b
            if not scope:
                kinds.remove("local")
        kind = r.choice(kinds)
        down = lambda more=(): self.site(r.randrange(depth), scope + list(more))
        operand = lambda: self.plain(depth, scope)
        if kind == "local":
            site = ["local", r.choice(scope[-3:] + scope)]
        elif kind == "literal":
            site = ["literal", r.choice(list(self.pool))]
        elif kind == "tuple":
            site = ["tuple", [down() for _ in range(r.choice([0, 1, 2, 2, 3]))]]
        elif kind == "case":
            choice = r.choice([c for c in self.choices if self.choices[c]])
            site = ["case", choice, r.randrange(self.choices[choice]), down()]
        elif kind in ("add", "sub", "compare"):
            left = operand()
            site = ["prim", kind, [left, left if r.random() < 0.1 else operand()]]
        elif kind == "get":
            if r.random() < 0.3:
                subject = operand()
            else:
                subject = f"s{len(self.sites)}"
                self.sites[subject] = None
                self.sites[subject] = ["tuple", [down() for _ in range(r.randint(0, 3))]]
            site = ["get", subject, operand()]
        elif kind == "length":
            site = ["length", operand()]
        elif kind == "let":
            initializer = down()
            site = ["let", initializer, down([f"{self.name}.{me}"])]
        elif kind == "call":
            names = list(self.shape)
            later = names[names.index(self.name) + 1:]
            target = r.choice(later if later and r.random() < 0.8 else names) if later or r.random() < 0.3 else None
            if target is None:                      # else nearly every run would end in a recursion without end
                target = r.choice(names[1:] or names) if r.random() < 0.2 else None
            if target is None:
                self.sites[me] = ["tuple", [down()]]
                return me
            site = ["call", target, [down() for _ in range(self.shape[target])]]
        else:
            choice = r.choice([c for c in self.choices] + ["order", "option"] * 2)
            count = self.choices[choice]
            subject = self.case_of(choice, down) if count and r.random() < 0.6 else down()
            numbers = r.sample(range(count), r.randint(0, count))
            branches = [[j, down([f"{self.name}.{me}.b{i}"])] for i, j in enumerate(numbers)]
            site = ["case_of", subject, choice, branches, down() if len(numbers) < count or r.random() < 0.2 else None]
        self.sites[me] = site
        return me

    def case_of(self, choice, down):
        me = f"s{len(self.sites)}"
        self.sites[me] = None
        if choice == "order" and self.r.random() < 0.5:
            self.sites[me] = ["prim", "compare", [self.natural(), self.natural()]]
        else:
            self.sites[me] = ["case", choice, self.r.randrange(self.choices[choice]), down()]
        return me

    def natural(self):
        me = f"s{len(self.sites)}"
        self.sites[me] = ["literal", self.r.choice([l for l in self.pool if type(self.pool[l]) is int or self.pool[l][0] == "natural"])]
        return me

    def plain(self, depth, scope):
        """an operand of a primitive: mostly no analysis at its end, since such a start is refused"""
        if self.r.random() < 0.4:
            return self.natural()
        for _ in range(4):
            before = list(self.sites)
            site = self.site(self.r.randrange(depth), scope)
            end = site
            while self.sites[end][0] == "let":
                end = self.sites[end][2]
            if self.sites[end][0] != "case_of" or self.r.random() < 0.01:
                return site
            for s in [s for s in self.sites if s not in before]:
                del self.sites[s]
        me = f"s{len(self.sites)}"
        self.sites[me] = ["literal", self.r.choice(list(self.pool))]
        return me

    def start(self):
        r, labels = self.r, list(self.pool)
        odd = lambda usual: r.choice(ODD) if r.random() < 0.15 else usual
        handle = odd("h")
        roots = [["d", s, r.randint(1, 3)] for s, form in self.definitions["d"]["sites"].items() if form[0] not in ("let", "case_of")]
        return {"batch": odd("B"), "start": odd("s"),
                "context": {"admission": odd("A"), "admission_map": odd("M"), "build": odd("B"), "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3b-pair" if self.a3b else "a3a-pair"},
                            "export": "b", "program": odd("P"), "schedule": "no-external-interruption", "scope": "serial-root"},
                "pool": self.pool, "admissions": {handle: r.choice(labels)}, "offered": [handle], "builtin_pool": r.sample(labels, r.choice([0, 0, 1])),
                "grant": {"W": r.choice([150, 400]), "C": r.choice([40, 100])}, "declarations": self.declared,
                "program": {"entry": "d", "definitions": self.definitions}, "selection": r.choice(roots + [["d", "entry", 1]])}


def run(program, raw, observer):
    p = subprocess.run([program, "k/k", observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
    return p.returncode, p.stdout, p.stderr


def ending(code, out):
    if code:
        return f"exit {code}"
    last = json.loads(out.splitlines()[-1])
    if last["kind"] == "pre-entry":
        return "report"
    end = last["projection"]
    return "result" if "result" in end else "failure" if "failure" in end else "cut " + end["stop"]["axis"] if "axis" in end["stop"] else "stop"


def one(number):
    r = random.Random(f"pull-four/{number}")
    start, tally, faults = Draw(r).start(), collections.Counter(), []
    key = start["batch"] + "/" + start["start"]

    def both(start, what):
        raw, first = dump(start), None
        for observer in ("ordinary", "linked-exact"):
            p = subprocess.run([REF, key, observer, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=60)
            want, got = (p.returncode, p.stdout), run(RUST, raw, observer)
            end = ending(*want)
            tally[what, end] += 1
            tally["runs"] += 1
            if want != got[:2] or bool(p.stderr) != bool(got[2]):
                faults.append((number, what, observer, end, got[0], raw))
            first = first or want
        for line in first[1].splitlines() if first[0] == 0 else ():
            line = json.loads(line)
            tally["line", line.get("event") or line.get("transition") or line["kind"]] += 1
            if line.get("transition") == "rule-selection":
                tally["rules", line["selection"]] += 1
            if line.get("transition") == "analysis-select":
                tally["analysis", line["selection"]["kind"]] += 1
        return first

    code, out = both(start, "large grant")
    events = [x for x in map(json.loads, out.split(b"\n")[:-1]) if x["kind"] == "private-event"] if code == 0 else []
    if events:
        for what in ("short grant", "ordered stop"):
            x, new = r.choice(events), json.loads(dump(start))
            spent = [a - b for a, b in zip(x["initial"], x["balances_before"])]
            need = x["event_debit"] if x["phase"] == "Commit" else [w or 0 for w in x["requested"]]
            grant = [s + n for s, n in zip(spent, need)]
            short = r.choice(["exact", "work", "construction", "both"]) if what == "short grant" else r.choice(["exact"] * 4 + ["work", "construction"])
            if short in ("work", "both"):
                grant[0] = max(0, grant[0] - r.choice([1, 1, 2, need[0] or 1]))
            if short in ("construction", "both"):
                grant[1] = max(0, grant[1] - r.choice([1, 1, need[1] or 1]))
            new["grant"] = {"W": grant[0], "C": grant[1]}
            place = [x["definition"], x["occurrence"], x["visit"]]
            new["selection"] = place
            if what == "ordered stop":
                after = r.choice(["before-quote", "hold", "commit"])
                new["context"]["schedule"] = {"selection": place, "after": after, "cause": r.choice(["why"] + ODD)}
                tally["asked", after] += 1
            both(new, what)
    return tally, faults


if __name__ == "__main__":
    total, wrong = collections.Counter(), []
    with ThreadPoolExecutor(4) as pool:
        for tally, faults in pool.map(one, range(FIRST, FIRST + COUNT)):
            total.update(tally)
            wrong += faults
    if "--quiet" not in sys.argv:
        for k in sorted(total, key=str):
            print(f"{total[k]:8}  {k if isinstance(k, str) else ': '.join(k)}")
    for f in wrong[:3]:
        print("DIFFERENT", f[:5], f[5].decode()[:3000])
    ends = {k[1] for k in total if isinstance(k, tuple) and k[0] in ("large grant", "short grant", "ordered stop")}
    missing = {"result", "failure", "cut work", "cut construction", "stop"} - ends
    lines = {k[1] for k in total if isinstance(k, tuple) and k[0] == "line"}
    missing |= {"entry", "literal", "local", "call", "tuple", "case", "add", "sub", "compare", "get", "length", "let-extension", "analysis-enter", "analysis-select", "analysis-subject-cut", "rule-selection"} - lines
    print(f"{COUNT} programs from {FIRST}, {total['runs']} runs on each evaluator, {len(wrong)} different; missing kinds: {sorted(missing) or 'none'}")
    sys.exit(1 if wrong or missing else 0)
