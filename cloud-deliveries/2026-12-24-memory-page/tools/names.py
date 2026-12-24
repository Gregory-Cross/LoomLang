"""Three rules for how long a name holds its value, on the shelf and on two loops. python3 -B names.py FOLDER_OF_STARTS

scope   as the page says: to the end of its part of the text
tail    a call in last place, also of another definition, lets go of everything that its caller holds
last    until no read of it can follow, read off the text (A-g, Q2)
A counter only: no evaluator has the second, and today's patches don't have the third."""
import glob, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from alive import JUMP, Run
from twelve import LONG
from write import program


class Names(Run):
    """The run of alive.py again, but a place that has ended is None."""
    def __init__(self, doc, rule):
        super().__init__(doc)
        self.rule, self.memo = rule, {}

    def alive(self):
        whole, self.calls = self.calls, [[v for v in places if v is not None] for places in self.calls]
        try: return super().alive()
        finally: self.calls = whole

    def reads(self, d, site):
        if (d, site) not in self.memo:
            n = self.defs[d]["sites"][site]
            below = {"local": [], "literal": [], "let": n[1:], "tuple": n[1], "case": n[3:4], "length": n[1:], "get": n[1:]}.get(n[0])
            if below is None: below = [n[1], *[b for _, b in n[3]], *([n[4]] if n[4] else [])] if n[0] == "case_of" else n[2]
            self.memo[d, site] = frozenset([n[1]] if n[0] == "local" else []).union(*[self.reads(d, b) for b in below])
        return self.memo[d, site]

    def bind(self, name, v, env, wanted):
        """A place for a name, or none if nothing can read it."""
        places = self.calls[-1]
        places.append(v if self.rule != "last" or name in wanted else None)
        return name, v, env, len(places) - 1

    def settle(self, env, wanted):
        if self.rule == "last":
            while env:
                if env[0] not in wanted: self.calls[-1][env[3]] = None
                env = env[2]

    def eval(self, d, site, env, last, after=frozenset()):
        node = self.defs[d]["sites"][site]
        kind, places = node[0], self.calls[-1]
        if kind == "local":
            e = env
            while e[0] != node[1]: e = e[2]
            self.event(d, site, "local", 1, 0)
            self.settle(env, after)
            return e[1]
        if kind == "literal": return super().eval(d, site, env, last)
        depth = len(places)
        if kind == "let":
            body = self.reads(d, node[2])
            first = self.eval(d, node[1], env, False, after | body)
            out = self.eval(d, node[2], self.bind(f"{d}.{site}", first, env, body), last, after)
        elif kind == "case_of":
            branches = frozenset().union(*[self.reads(d, b) for _, b in node[3]], self.reads(d, node[4]) if node[4] else ())
            v = self.eval(d, node[1], env, False, after | branches)
            chosen = None
            if v.kind == "case" and v.tag[:2] == (node[2], self.count[node[2]]):
                chosen = next(((k, b) for k, (j, b) in enumerate(node[3]) if j == v.tag[2]), (None, node[4]))
            if not chosen:
                self.settle(env, after)
                return self.none
            k, body = chosen
            wanted = self.reads(d, body)
            self.settle(env, after | wanted)
            if k is not None: env = self.bind(f"{d}.{site}.b{k}", v.slots[0], env, wanted)
            out = self.eval(d, body, env, last, after)
        else:
            children = node[1] if kind == "tuple" else node[2] if kind in ("call", "prim") else [node[3]] if kind == "case" else node[1:]
            for i, child in enumerate(children):
                places.append(self.eval(d, child, env, False, after.union(*[self.reads(d, c) for c in children[i + 1:]])))
            got = places[depth:]
            if kind != "call":
                self.held = out = self.operate(d, site, kind, node, got)
                del places[depth:]
                self.held = None
                return out
            jump, free = last and node[1] == d, last and self.rule == "tail"
            if last and self.rule == "hand": jump, self.next = True, node[1]
            self.event(d, site, "call", 1, 0, g=0 if jump else 1 if free else 1 + sum(v is not None for v in places[:depth]))
            if jump:
                self.args, self.next = got, node[1]
                return JUMP
            del places[0 if free else depth:]
            return self.enter(node[1], got)
        if out is not JUMP: del places[depth:]
        return out

    def enter(self, name, args):
        self.calls.append([])
        self.next = name
        while True:
            name = self.next
            definition, places = self.defs[name], self.calls[-1]
            places[:] = args
            if "rules" in definition:
                from alive import End
                for r, rule in enumerate(definition["rules"]):
                    found = []
                    if all(self.match(p, a, found) for p, a in zip(rule["patterns"], args)): break
                else: raise End({"failure": (name, args)})
                body, env = rule["body"], None
                if self.rule == "last": places[:] = [None] * len(args)
                for x, v in found: env = self.bind(f"{name}.r{r}.{x}", v, env, self.reads(name, body))
            else:
                body, env = definition["root"], None
                places.clear()
                for p, v in zip(definition["parameters"], args): env = self.bind(f"{name}.{p}", v, env, self.reads(name, body))
            out = self.eval(name, body, env, True)
            if out is not JUMP:
                self.calls.pop()
                return out
            args = self.args


def row(job):
    name, doc = job
    runs = [Names(doc, r).run() for r in ("scope", "tail", "hand", "last")]
    plain = Run(doc).run()
    assert runs[0].largest == plain.largest and all(r.end == plain.end and r.paid == plain.paid for r in runs)
    assert runs[0].largest >= runs[1].largest >= runs[2].largest
    def part(r):
        e = max((e for e in r.events if e["check"]), key=lambda e: e["values"] + e["calls"] + e["growth"])
        return f"{r.largest:5} ({e['values']}+{e['calls']}+{e['growth']})"
    return f"{name:36}" + "".join(f"{part(r):>22}" for r in runs)


if __name__ == "__main__":
    jobs = [(os.path.basename(f)[:-11], json.load(open(f, encoding="utf-8"))) for f in sorted(glob.glob(sys.argv[1] + "/*.start.json"))]
    turn = LONG[3][1]
    count = {"main": (("x",), ("call", "a", "x")), "a": (("n",), ("of", ("compare", "n", 0), "order", {1: ("e", "n")}, ("call", "b", ("sub", "n", 1))))}
    count["b"] = (("n",), ("of", ("compare", "n", 0), "order", {1: ("e", "n")}, ("call", "a", ("sub", "n", 1))))
    jobs += [("two definitions in turn, 400", program(count, 400)), ("a number halved and less one, 2^40", program(turn, 2**40))]
    print(f"{'largest_alive (values+calls+asked)':36}{'scope':>22}{'tail':>22}{'hand':>22}{'last':>22}")
    with ProcessPoolExecutor(3) as pool:
        for r in pool.map(row, jobs): print(r)
