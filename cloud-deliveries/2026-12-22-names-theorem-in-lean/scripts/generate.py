#!/usr/bin/env python3
"""Random well-formed starts of profile a3a-pair, one JSON document per line.

    generate.py EVALUATOR OUT [--seed N] [--programs N]

Each program is first run by the reference evaluator with ample allowance. That run gives the exact
price, and the events at which the later starts are cut or interrupted. The same seed and the same
evaluator give the same file."""
import argparse, json, os, random, subprocess
from concurrent.futures import ThreadPoolExecutor

BUILTINS = [("option", 2), ("order", 3), ("truth", 2)]
NAMES = ["a", "b", "shape", "é", "two words", ""]


def width(n):
    return max(1, n.bit_length())


class Program:
    """One random program. Values are ints, ("t", (fields)) or ("c", name, count, number, payload)."""

    def __init__(self, rng, number):
        self.rng, self.number = rng, number
        self.pool, self.label = {}, {}
        self.naturals = [0, 1]
        self.declared = [(n, rng.randint(1, 4)) for n in rng.sample(NAMES, rng.randint(0, 3))]
        self.choices = BUILTINS + self.declared
        # a definition calls only later ones, so no call comes back
        count = rng.choice([1, 2, 2, 3, 4])
        self.arity = [1] + [rng.randint(1, 3) for _ in range(count - 1)]
        self.result = ["any"] * count
        self.input = self.value(rng.choice(["nat", "tuple", "case"]), 2)
        self.input_label = self.intern(self.input)
        self.definitions = {}
        for d in reversed(range(count)):
            self.definitions[f"f{d}"] = self.definition(d)
        self.definitions = dict(sorted(self.definitions.items()))
        self.reserved = rng.choice([[], [self.intern(("t", ()))],
                                    [self.intern(("t", ())), self.intern(("c", "option", 2, 0, ("t", ())))]])
        if rng.random() < 0.1:  # an entry that no root reaches is not checked against the choices
            self.pool["loose"] = ["case", "nowhere", 1, 5, self.input_label]

    # values
    def natural(self):
        r = self.rng
        pick = r.random()
        if pick < 0.2:
            n = r.randint(0, 3)
        elif pick < 0.45:
            n = r.randint(0, 40)
        elif pick < 0.6:  # next to a power of two
            n = max(0, 2 ** r.randint(1, 12) + r.randint(-1, 1))
        elif pick < 0.7:
            n = r.getrandbits(r.randint(200, 700))
        else:  # near an earlier one: equal, close or of the same width
            m = r.choice(self.naturals)
            w = width(m)
            n = r.choice([m, m + 1, max(0, m - 1), r.randint(2 ** (w - 1), 2 ** w - 1) if w > 1 else m])
        self.naturals.append(n)
        return n

    def value(self, kind, depth):
        r = self.rng
        if kind == "any" or (kind != "nat" and depth == 0):
            kind = r.choice(["nat", "tuple", "case"]) if depth else "nat"
        if kind == "nat":
            return self.natural()
        if kind == "tuple":
            return ("t", tuple(self.value("any", depth - 1) for _ in range(r.randint(0, 3))))
        name, count = r.choice(self.choices)
        payload = ("t", ()) if r.random() < 0.3 else self.value("any", depth - 1)
        return ("c", name, count, r.randrange(count), payload)

    def intern(self, v):
        if v in self.label:
            return self.label[v]
        if isinstance(v, int):
            w = width(v)
            entry = v if self.rng.random() < 0.6 else ["natural", w, format(v, "b")[::-1]]
        elif v[0] == "t":
            entry = ["tuple", [self.intern(x) for x in v[1]]]
        else:
            entry = ["case", v[1], v[2], v[3], self.intern(v[4])]
        self.label[v] = f"v{len(self.label)}"
        self.pool[self.label[v]] = entry
        return self.label[v]

    # expressions
    def definition(self, d):
        self.d, self.sites = d, {}
        parameters = [f"p{i}" for i in range(self.arity[d])]
        first = {int: "nat"}.get(type(self.input)) or {"t": "tuple", "c": "case"}[self.input[0]]
        scope = [(f"f{d}.{p}", first if d == 0 else "any") for p in parameters]
        want = self.rng.choice(["nat", "tuple", "case"])
        root = self.expression(scope, want, 4 if d == 0 else 3)
        self.result[d] = want
        return {"parameters": parameters, "root": root, "sites": self.sites}

    def site(self, node):
        name = f"n{len(self.sites)}"
        self.sites[name] = node
        return name

    def expression(self, scope, want, depth):
        r = self.rng
        if r.random() < 0.12:
            want = r.choice(["nat", "tuple", "case"])  # so wrong kinds occur
        sub = lambda kind: self.expression(scope, kind, depth - 1)
        if depth == 0 or r.random() < 0.12:
            fits = [b for b, k in scope if k == want]
            if fits and r.random() < 0.7:
                return self.site(["local", r.choice(fits)])
            if r.random() < 0.15:
                return self.site(["local", r.choice(scope)[0]])
            return self.site(["literal", self.intern(self.value(want, 2))])
        if r.random() < 0.15:
            kind = r.choice(["nat", "tuple", "case"])
            name = self.site(None)  # the binder has the name of the let's own site
            init = sub(kind)
            body = self.expression(scope + [(f"f{self.d}.{name}", kind)], want, depth - 1)
            self.sites[name] = ["let", init, body]
            return name
        later = list(range(self.d + 1, len(self.arity)))
        if later and r.random() < 0.3:
            fitting = [c for c in later if self.result[c] == want] or later
            c = r.choice(fitting)
            return self.site(["call", f"f{c}", [sub("any" if r.random() < 0.3 else "nat")
                                                for _ in range(self.arity[c])]])
        if want == "nat":
            form = r.choice(["add", "sub", "length", "get", "add", "sub"])
        elif want == "tuple":
            form = r.choice(["tuple", "tuple", "get"])
        else:
            form = r.choice(["case", "compare", "compare"])
        if form in ("add", "sub", "compare"):
            left = sub("nat")
            right = left if r.random() < 0.15 else sub("nat")
            return self.site(["prim", form, [left, right]])
        if form == "length":
            return self.site(["length", sub("tuple")])
        if form == "get":
            subject = sub("tuple")
            if r.random() < 0.75:
                index = self.site(["literal", self.intern(r.choice([0, 0, 0, 1, 1, 2, 3, 9]))])
            else:
                index = sub("nat")
            return self.site(["get", subject, index])
        if form == "tuple":
            return self.site(["tuple", [sub("any" if r.random() < 0.5 else "nat")
                                        for _ in range(r.choice([0, 1, 2, 2, 3]))]])
        name, count = r.choice(self.choices)
        return self.site(["case", name, r.randrange(count), sub("any")])

    def start(self, suffix, grant, selection, schedule="no-external-interruption"):
        name = f"P{self.number:04d}-{suffix}"
        return {"batch": "lean", "start": name,
                "context": {"admission": "A0", "admission_map": "M", "build": "B0",
                            "descriptors": {"canonical": "K0", "hash": "H0", "profile": "a3a-pair"},
                            "export": "b", "program": f"P{self.number:04d}", "schedule": schedule,
                            "scope": "serial-root"},
                "pool": self.pool, "admissions": {"h0": self.input_label}, "offered": ["h0"],
                "grant": {"W": grant[0], "C": grant[1]},
                "declarations": [list(c) for c in self.declared],
                "program": {"entry": "f0", "definitions": self.definitions},
                "selection": selection, "builtin_pool": self.reserved}


def text(doc):
    return json.dumps(doc, ensure_ascii=False, separators=(",", ":"))


def reference(evaluator, line, observer):
    """The records of one run. A nonzero exit is an error text."""
    data = line.encode()
    doc = json.loads(line)
    done = subprocess.run([evaluator, f"{doc['batch']}/{doc['start']}", observer, "program-stdin", str(len(data))],
                          input=data, capture_output=True)
    if done.returncode:
        return f"exit {done.returncode}: {done.stderr.decode().strip()}"
    return [json.loads(l) for l in done.stdout.decode().splitlines()]


def variants(p, records, rng):
    """The starts of one program, from the events of its ample run."""
    events = [e for e in records if e["kind"] == "private-event"]
    W, C = events[-1]["committed_pair"]
    target = lambda e: [e["definition"], e["occurrence"], e["visit"]]

    def selection():
        s = target(rng.choice(events))
        if rng.random() < 0.15:
            s[2] += 100  # never reached
        return s

    out = [p.start("ample", (W + rng.choice([1, 1000, 2 ** 70]), C + rng.choice([1, 1000, 2 ** 70])), selection()),
           p.start("exact", (W, C), target(events[-1])),
           p.start("work-1", (W - 1, C), selection())]
    if C:
        out.append(p.start("construction-1", (W, C - 1), selection()))
        out.append(p.start("construction", (W, rng.randrange(C)), selection()))
    out.append(p.start("work", (rng.randrange(W), C), selection()))
    out.append(p.start("both", (rng.randrange(W), rng.randint(0, C)), selection()))
    dear = [e for e in events if e["event"] in ("add", "sub") and e["requested"][1]]
    if dear:  # cut a natural add or sub for work, with construction near its price
        e = rng.choice(dear)
        w, c = e["requested"]
        left = max(0, e["balances_before"][1] - events[-1]["settled"][1])  # still needed here
        spent = C - left
        out.append(p.start("sizing", (e["committed_pair"][0] - 1 - rng.randrange(w),
                                      spent + max(0, c + rng.randint(-2, 2))), target(e)))
    for after in ("before-quote", "hold", "commit"):
        e = rng.choice(events)
        grant = (W, C) if rng.random() < 0.8 else (rng.randrange(W), C)
        out.append(p.start(after, grant, target(e) if rng.random() < 0.5 else selection(),
                           {"selection": target(e), "after": after, "cause": rng.choice(["timer", "host é"])}))
    if rng.random() < 0.2:
        out.append(p.start("no-visit", (W, C), selection(),
                           {"selection": target(events[-1])[:2] + [99], "after": "hold", "cause": "late"}))
    return out


def main():
    a = argparse.ArgumentParser()
    a.add_argument("evaluator")
    a.add_argument("out")
    a.add_argument("--seed", type=int, default=20261222)
    a.add_argument("--programs", type=int, default=400)
    a = a.parse_args()
    rng = random.Random(a.seed)
    programs = [Program(rng, i) for i in range(a.programs)]
    big = (10 ** 9, 10 ** 9)
    probes = [text(p.start("probe", big, ["f0", "entry", 1])) for p in programs]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        runs = list(pool.map(lambda line: reference(a.evaluator, line, "ordinary"), probes))
    count = 0
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for p, line, records in zip(programs, probes, runs):
            if isinstance(records, str):
                raise SystemExit(f"program {p.number} refused by the reference: {records}\n{line}")
            for doc in variants(p, records, rng):
                f.write(text(doc) + "\n")
                count += 1
    print(f"{a.programs} programs, {count} starts, seed {a.seed}")


if __name__ == "__main__":
    main()
