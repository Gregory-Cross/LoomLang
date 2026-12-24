"""Drawn programs with all forms of a4-pair, many with calls in last place that change order, number and kind of the arguments.
progs.py MODE FROM TO [flags]: whole records of image and evaluator, at a large grant, at refusals and stops all over the run."""
import collections, json, random, sys, rc
from price import OPS
sys.set_int_max_str_digits(0)
import os
PROFILE = os.environ.get("PROFILE", "a4-pair")
if PROFILE != "a4-pair": OPS = ("add", "sub", "compare")   # edition 3
TEN = ("add", "sub", "compare", *OPS)
NUMBERS = [0, 1, 2, 3, 5, 6, 31, 32, 33, 2**30 - 1, 2**30, 2**32 - 1, 2**32, 2**60, 2**61 - 1, 2**64 - 1, 2**64, 2**97 + 5]
CHOICE = {"option": 2, "order": 3, "truth": 2, "a": 3}
class Draw:
    def __init__(self, seed):
        self.r = r = random.Random(seed)
        self.pool = {"zero": 0, "one": 1, "e": ["tuple", []], "none": ["case", "option", 2, 0, "e"]}
        for i, v in enumerate(r.sample(NUMBERS[2:], 5)): self.pool[f"v{i}"] = v
        self.pool["t"] = ["tuple", ["v0", "v1", "one"]]; self.pool["c"] = ["case", "a", 3, 1, "t"]; self.pool["o"] = ["case", "option", 2, 1, "v2"]
        self.pool["big"] = r.getrandbits(150) | 1 << 149
        self.pool["in"] = r.choice([4, 7, 9, 70, 90, 130])
        while list(self.pool.values()).count(self.pool["in"]) > 1: self.pool["in"] += 1
        self.names = ["d"] + [f"f{i}" for i in range(r.randint(1, 5))]
        self.arity = {"d": 1, **{f: r.randint(1, 4) for f in self.names[1:]}}
        self.ruled = {f for f in self.names[1:] if r.random() < .3}
        self.loops = r.random() < .6                         # only calls in last place: long runs in few frames
        self.defs = {f: self.definition(f) for f in self.names}
    def new(self, item): self.k += 1; s = f"s{self.k}"; self.sites[s] = item; return s
    def leaf(self, scope):
        r = self.r
        return self.new(["local", r.choice(scope)]) if scope and r.random() < .65 else self.new(["literal", r.choice(list(self.pool))])
    def value(self, scope, depth, calls, plain=False):
        """An expression that isn't in last place. plain: an operand, so no analysis at its end."""
        r = self.r
        if depth <= 0: return self.leaf(scope)
        w = r.random()
        if w < .15: return self.leaf(scope)
        if w < .55:
            op = r.choice(TEN if r.random() < .3 else OPS); a = self.value(scope, depth - 1, calls, True)
            return self.new(["prim", op, [a, a if r.random() < .12 else self.value(scope, depth - 1, calls, True)]])
        if w < .63: return self.new(["tuple", [self.value(scope, depth - 1, calls) for _ in range(r.randint(0, 3))]])
        if w < .68: c = r.choice(list(CHOICE)); return self.new(["case", c, r.randrange(CHOICE[c]), self.value(scope, depth - 1, calls)])
        if w < .74: return self.new(["get", self.value(scope, depth - 1, calls, True), self.leaf(scope)])
        if w < .77: return self.new(["length", self.value(scope, depth - 1, calls, True)])
        if w < .87: return self.bound(lambda s: self.value(s, depth - 1, calls, plain), scope, depth, calls)
        if w < .94 and not plain: return self.analysis(lambda s: self.value(s, depth - 1, calls), scope, depth, calls)
        if calls and not self.loops: return self.call(scope, depth, None)
        return self.leaf(scope)
    def bound(self, body, scope, depth, calls):
        self.k += 1; s = f"s{self.k}"; self.sites[s] = None
        first = self.value(scope, depth - 1, calls); self.sites[s] = ["let", first, body(scope + [f"{self.f}.{s}"])]; return s
    def analysis(self, body, scope, depth, calls):
        r = self.r; self.k += 1; s = f"s{self.k}"; self.sites[s] = None; c = r.choice(list(CHOICE))
        subject = self.value(scope, depth - 1, calls); arms = r.sample(range(CHOICE[c]), r.randint(0, CHOICE[c]))
        made = [[j, body(scope + [f"{self.f}.{s}.b{i}"])] for i, j in enumerate(arms)]
        self.sites[s] = ["case_of", subject, c, made, body(scope) if len(arms) < CHOICE[c] else None]; return s
    def call(self, scope, depth, target):
        r = self.r; g = target or r.choice(self.names); n = self.counter
        first = self.new(["prim", "sub", [self.new(["local", n]), self.new(["literal", "one"])]])
        return self.new(["call", g, [first] + [self.value(scope, r.choice([0, 0, 1, 2]) if depth else 0, False) for _ in range(self.arity[g] - 1)]])
    def last(self, scope, depth):
        """An expression in last place that ends in calls."""
        w = self.r.random()
        if w < .2 and depth: return self.bound(lambda s: self.last(s, depth - 1), scope, depth, True)
        if w < .4 and depth: return self.analysis(lambda s: self.last(s, depth - 1), scope, depth, True)
        if w < .45 and self.f != "d": return self.value(scope, 2, True)
        return self.call(scope, depth, None)
    def body(self, scope):
        test = self.new(["prim", "compare", [self.new(["local", self.counter]), self.new(["literal", "zero"])]])
        self.k += 1; s = f"s{self.k}"; self.sites[s] = None
        self.sites[s] = ["case_of", test, "order", [[2, self.last(scope, 2)]], self.value(scope, 3, False)]; return s
    def pattern(self, names, depth=0):
        r = self.r
        if r.random() < .45 + .2 * depth: names.append(f"x{len(names)}"); return ["var", names[-1]]
        c = r.choice(list(CHOICE)); return ["con", c, r.randrange(CHOICE[c]), [self.pattern(names, depth + 1)] if r.random() < .85 else []]
    def definition(self, f):
        self.f, self.k, self.sites = f, 0, {}
        ps = [f"p{i}" for i in range(self.arity[f])]
        if f not in self.ruled:
            self.counter = f"{f}.p0"; root = self.body([f"{f}.{p}" for p in ps])
            return dict(parameters=ps, root=root, sites=self.sites)
        rules = []
        for k in range(self.r.randint(1, 3)):
            names = ["m"]; heads = [["var", "m"], *(self.pattern(names) for _ in ps[1:])]; self.counter = f"{f}.r{k}.m"
            rules.append(dict(patterns=heads, body=self.body([f"{f}.r{k}.{x}" for x in names])))
        names = ["m"] + [f"y{i}" for i in range(1, len(ps))]; self.counter = f"{f}.r{len(rules)}.m"
        rules.append(dict(patterns=[["var", x] for x in names], body=self.body([f"{f}.r{len(rules)}.{x}" for x in names])))
        return dict(parameters=ps, rules=rules, sites=self.sites)
    def start(self, W, C, schedule="no-external-interruption", select=None):
        return json.dumps(dict(batch="RP", start="s", context=dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile=PROFILE), export="b", program="P", schedule=schedule, scope="serial-root"),
            pool=self.pool, admissions=dict(h="in"), offered=["h"], builtin_pool=[], grant=dict(W=W, C=C), declarations=[["a", 3]], program=dict(entry="d", definitions=self.defs), selection=select or ["d", "entry", 1]), separators=(",", ":"), ensure_ascii=False).encode()
def judge(image, raw, observer, env={}):
    code, out, err, live, _ = rc.run(image, rc.offer(raw, observer), **env)
    ec, eo, ee = rc.evaluator(raw, observer)
    if ec: return "evaluator refuses", [] if code == 2 and not out else [code, ee[:200]], eo
    bad = rc.clean(live)
    if code == 0 and out == eo:
        end = json.loads(out.splitlines()[-1]).get("projection")
        if end is None: return "match, report", bad, eo
        return "match, " + ("result" if "result" in end else "failure" if "failure" in end else end["stop"].get("axis") or "interrupted"), bad, eo
    if code == 0 and b'"cause":"stack guard"' in out:
        got, want = out.splitlines(True), eo.splitlines(True); at = next(i for i, l in enumerate(got) if b'"cause":"stack guard"' in l)
        own, due = json.loads(got[at]), json.loads(want[at])
        if got[:at] == want[:at] and own["event"] == "call" == due["event"] and own["site"] == due["site"] and own["visit"] == due["visit"] and own["phase"] == "HostStop" and own["event_debit"] == [0, 0]: return "stack guard", bad, eo
    if code == 3 and eo.startswith(out): return "incomplete: " + err.splitlines()[0].split(" at ")[0], bad, eo
    return "DIFFERENT", [code, err[:300], rc.first_difference(out, eo)], eo
def variants(p, record, r, count):
    """Grants and schedules that end the run at drawn events of this record."""
    rows = [json.loads(l) for l in record.splitlines()]; events = [x for x in rows if x.get("kind") == "private-event"]
    for _ in range(count):
        e = r.choice(events[len(events) // 3:] or events)
        W0, C0 = e["initial"]; at = [e["initial"][0] - e["balances_before"][0], e["initial"][1] - e["balances_before"][1]]; q = e["requested"]
        if not q or None in q: continue
        kind = r.randrange(6); select = [e["definition"], e["occurrence"], e["visit"]]
        if kind == 0: yield p.start(at[0] + q[0] - 1, C0, select=select)
        elif kind == 1 and q[1]: yield p.start(W0, at[1] + q[1] - 1, select=select)
        elif kind == 2: yield p.start(at[0] + q[0], at[1] + q[1], select=select)
        else: yield p.start(W0, C0, dict(selection=select, after=("before-quote", "hold", "commit")[kind % 3], cause="t"), select)
def main():
    mode, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); count = collections.Counter(); seen = collections.Counter(); hands = 0; made = 0; long = 0
    for seed in range(a, b):
        p = Draw(seed); r = random.Random(seed); raw = p.start(6000, 3000)
        try: image, meta = rc.build(raw, mode)
        except ValueError as e: count["not built: " + str(e)[-60:]] += 1; continue
        made += 1; hands += bool(meta.get("hands"))
        def say(raw, i):
            said, bad, eo = judge(image, raw, ("ordinary", "linked-exact")[(i + seed) % 2]); count[said] += 1
            if bad: print("BAD", seed, i, said, bad, flush=True); (rc.WORK / f"bad-{seed}-{i}.json").write_bytes(raw)
            return said, eo
        said, eo = say(raw, 0)
        if said == "evaluator refuses": continue
        for l in eo.splitlines():
            x = json.loads(l)
            if x.get("kind") == "private-event" and x["event"] in OPS and x["fragments"]: seen[x["event"], x["fragments"][-1]["phase"], (x.get("primitive") or {}).get("route")] += 1
        long += len(eo.splitlines()) > 300
        for i, v in enumerate(variants(p, eo, r, 7)): say(v, i + 1)
    print("programs", made, "that hand over", hands, "with more than 300 lines", long)
    for k, v in sorted(count.items()): print(k, v)
    for k, v in sorted(seen.items(), key=str): print("op", *k, v)
if __name__ == "__main__": main()
