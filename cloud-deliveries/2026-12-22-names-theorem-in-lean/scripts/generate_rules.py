#!/usr/bin/env python3
"""Random well-formed starts of profile a3b-pair: case analysis, rules, failures and a counted
recursion whose old values die, beside all forms of generate.py.

    generate_rules.py EVALUATOR OUT [--seed N] [--programs N]

A program that the reference refuses before entry (an analysis as a live operand, for example) is dropped
and counted. The starts of each program are those of generate.py: ample, exact, short, interrupted."""
import argparse, json, os, random
from concurrent.futures import ThreadPoolExecutor
from generate import Program, reference, text, variants


class Ruled(Program):
    def definition(self, d):
        """An analysis may not be a live operand of a primitive; a let with a read of its own value may."""
        out = self.written(d)
        ends = lambda s: ends(self.sites[s][2]) if self.sites[s][0] == "let" else self.sites[s][0] == "case_of"
        for node in list(self.sites.values()):
            holder, places = {"prim": (2, (0, 1)), "length": (0, (1,)), "get": (0, (1, 2))}.get(node[0], (0, ()))
            operands, new = node[holder] if holder else node, {}
            for i in places:
                o = operands[i]
                if o not in new:
                    new[o] = o
                    if ends(o):
                        new[o] = self.site(None)
                        self.sites[new[o]] = ["let", o, self.site(["local", f"f{d}.{new[o]}"])]
                operands[i] = new[o]
        return out

    def written(self, d):
        last = d == len(self.arity) - 1
        if d and last and self.rng.random() < 0.5:
            return self.loop(d)
        if d and self.rng.random() < 0.6:
            return self.rules(d)
        return super().definition(d)

    def loop(self, d):
        """f(n, …): while n > 0 go on with n - 1 and new values; then return the second parameter."""
        r = self.rng
        self.arity[d] = max(2, self.arity[d])
        self.d, self.sites, self.looping = d, {}, d
        me = f"f{d}"
        names = [f"p{i}" for i in range(self.arity[d])]
        scope = [(f"{me}.{p}", "nat" if i == 0 else "any") for i, p in enumerate(names)]
        read = lambda b: self.site(["local", f"{me}.{b}"])
        literal = lambda n: self.site(["literal", self.intern(n)])
        root = self.site(None)
        test = self.site(["prim", "compare", [read("p0"), literal(0)]])
        inner = scope + [(f"{me}.{root}.b0", "tuple")]
        # small numbers again and again, so that equal values are formed after the first ones died
        rest = [self.expression(inner, r.choice(["nat", "tuple", "case"]), 2) for _ in names[1:]]
        again = self.site(["call", me, [self.site(["prim", "sub", [read("p0"), literal(1)]])] + rest])
        self.sites[root] = ["case_of", test, "order", [[2, again]], read("p1")]
        self.result[d] = "any"
        return {"parameters": names, "root": root, "sites": self.sites}

    def pattern(self, d, depth, names):
        r = self.rng
        if depth == 0 or r.random() < 0.4:
            names.append(f"x{len(names)}")
            return ["var", names[-1]]
        name, count = r.choice(self.choices[:3] if r.random() < 0.6 else self.choices)
        return ["con", name, r.randrange(count), [self.pattern(d, depth - 1, names)] if r.random() < 0.6 else []]

    def rules(self, d):
        self.d, self.sites = d, {}
        r, out = self.rng, []
        parameters = [f"p{i}" for i in range(self.arity[d])]
        want = r.choice(["nat", "tuple", "case"])
        count = r.randint(1, 3)
        for i in range(count):
            names = []
            depth = 0 if i == count - 1 and r.random() < 0.75 else 2
            patterns = [self.pattern(d, depth, names) for _ in parameters]
            scope = [(f"f{d}.r{i}.{x}", "any") for x in names]
            body = self.expression(scope, want, 2) if scope else self.site(["literal", self.intern(self.value(want, 1))])
            out.append({"patterns": patterns, "body": body})
        self.result[d] = want
        return {"parameters": parameters, "rules": out, "sites": self.sites}

    def expression(self, scope, want, depth):
        r = self.rng
        looping = getattr(self, "looping", None)
        if depth and r.random() < 0.18:
            name = self.site(None)
            choice, count = r.choice(self.choices[:3] if r.random() < 0.6 else self.choices)
            subject = self.expression(scope, "case", depth - 1)
            full = r.random() < 0.4
            numbers = list(range(count)) if full else r.sample(range(count), r.randint(0, count))
            r.shuffle(numbers)
            arms = [[j, self.expression(scope + [(f"f{self.d}.{name}.b{i}", "any")], want, depth - 1)]
                    for i, j in enumerate(numbers)]
            other = None if len(numbers) == count and r.random() < 0.7 else self.expression(scope, want, depth - 1)
            self.sites[name] = ["case_of", subject, choice, arms, other]
            return name
        later = list(range(self.d + 1, len(self.arity)))
        if later and depth and r.random() < 0.3:
            c = r.choice(later)
            args = [self.expression(scope, r.choice(["case", "case", "nat", "tuple"]), depth - 1)
                    for _ in range(self.arity[c])]
            if c == looping:
                args[0] = self.site(["literal", self.intern(r.randint(0, 6))])
            return self.site(["call", f"f{c}", args])
        node = super().expression(scope, want, depth)
        # the base class may call the loop with a large number
        called = self.sites.get(node)
        if looping is not None and called and called[0] == "call" and called[1] == f"f{looping}":
            called[2][0] = self.site(["literal", self.intern(r.randint(0, 6))])
        return node

    def start(self, *a, **k):
        doc = super().start(*a, **k)
        doc["context"]["descriptors"]["profile"] = "a3b-pair"
        doc["batch"], doc["start"] = "names", "R" + doc["start"][1:]
        doc["context"]["program"] = "R" + doc["context"]["program"][1:]
        # a site that lost its parent when an argument was replaced is not part of the program
        doc["program"] = {"entry": "f0", "definitions": {n: self.reached(d) for n, d in self.definitions.items()}}
        return doc

    @staticmethod
    def reached(d):
        seen, todo = set(), [d["root"]] if "root" in d else [r["body"] for r in d["rules"]]
        while todo:
            s = todo.pop()
            if s in seen:
                continue
            seen.add(s)
            n = d["sites"][s]
            kids = {"local": lambda: [], "literal": lambda: [], "let": lambda: n[1:3], "call": lambda: n[2],
                    "tuple": lambda: n[1], "case": lambda: [n[3]], "prim": lambda: n[2], "length": lambda: n[1:],
                    "get": lambda: n[1:],
                    "case_of": lambda: [n[1]] + [b for _, b in n[3]] + ([n[4]] if n[4] else [])}[n[0]]()
            todo += kids
        return {**d, "sites": {k: v for k, v in d["sites"].items() if k in seen}}


def main():
    a = argparse.ArgumentParser()
    a.add_argument("evaluator")
    a.add_argument("out")
    a.add_argument("--seed", type=int, default=20261223)
    a.add_argument("--programs", type=int, default=600)
    a = a.parse_args()
    rng = random.Random(a.seed)
    programs = [Ruled(rng, i) for i in range(a.programs)]
    big = (10 ** 9, 10 ** 9)
    probes = [text(p.start("probe", big, ["f0", "entry", 1])) for p in programs]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        runs = list(pool.map(lambda line: reference(a.evaluator, line, "ordinary"), probes))
    count, refused = 0, {}
    with open(a.out, "w", encoding="utf-8", newline="\n") as f:
        for p, records in zip(programs, runs):
            if isinstance(records, str) or records[-1]["kind"] != "public-projection":
                why = records if isinstance(records, str) else records[-1]["report"]["cause"]
                why = why.split(" at /")[0][:90]
                refused[why] = refused.get(why, 0) + 1
                continue
            for doc in variants(p, records, rng):
                f.write(text(doc) + "\n")
                count += 1
    print(f"{a.programs} programs, {sum(refused.values())} refused, {count} starts, seed {a.seed}")
    for why, n in sorted(refused.items()):
        print(f"  {n} x {why}")


if __name__ == "__main__":
    main()
