"""The documents of card 0305, rebuilt number by number. Its delivery has only their digests; its generate.py is missing.
python3 -I -B documents.py LOGS OUT.jsonl REF      LOGS: folder with the decoded builds/runs logs (decode_logs.py). REF: the reference evaluator, for the
variants (a grant or a schedule is placed at an event of the funded run). Writes one line per (number, variant): n, v, document text.
The rules below were found by search against the recorded digests, from FREEZE-NORMAL.md, the logs' form counts and the public generator of 0299.
Nothing is assumed: a document counts only if its SHA-256 is the recorded start_sha256."""
import collections, copy, hashlib, json, random, subprocess, sys
BASE = 30520261222
WIDTHS = [31, 32, 33, 63, 64, 65, 127, 128, 129]
PARENTS = ["let", "tuple", "case", "add", "sub", "compare", "length", "get", "analysis", "call"]
CHILDREN = ["literal", "local", "let", "tuple", "case", "add", "sub", "compare", "length", "get", "analysis", "call"]
TAILS = ["empty tuple", "equal cases", "add wrong", "sub wrong", "compare wrong", "length wrong", "get wrong", "get outside", "else", "outside", "one child twice"]
sha = lambda b: hashlib.sha256(b).hexdigest()
wire = lambda d: (json.dumps(d, ensure_ascii=False, separators=(",", ":")) + "\n").encode()
class Program:
    def __init__(self, n):
        self.n, self.count = n, 0
        self.r = random.Random(int.from_bytes(hashlib.sha256(str(BASE + n).encode()).digest(), "big"))
        self.pool = {"empty": ["tuple", []], "none": ["case", "option", 2, 0, "empty"]}
        self.defs = {"main": {"parameters": ["p"], "sites": {}}}
    def name(self): self.count += 1; return "s%d" % self.count
    def put(self, node, d="main", at=None): at = at or self.name(); self.defs[d]["sites"][at] = node; return at
    def lit(self, k):
        value = k if k.bit_length() <= 64 else ["natural", k.bit_length(), bin(k)[:1:-1]]
        for label, v in self.pool.items():
            if v == value: return self.put(["literal", label])
        label = "v%d" % len(self.pool); self.pool[label] = value; return self.put(["literal", label])
    def small(self): return self.r.randrange(1, 12)
    def prim(self, op, a, b): return self.put(["prim", op, [a, b]])
    def let(self, init):
        l = self.name(); body = self.put(["local", "main." + l]); return self.put(["let", init, body], at=l)
    def function(self, parameters, reads, arguments):
        f = "f%d" % len(self.defs); self.defs[f] = {"parameters": parameters, "sites": {}}
        self.defs[f]["root"] = self.put(["local", f + "." + reads], f); return self.put(["call", f, arguments()])
    def tuple(self, *kids): return self.put(["tuple", list(kids)])
    def case(self): j = self.r.randrange(2); return self.put(["case", "c", j, self.lit(self.small())])
    def analysis(self, wanted):
        """wanted: branch, else or outside"""
        if wanted == "outside": subject = self.lit(2) if self.r.randrange(2) else self.put(["literal", "none"])
        else: j = self.r.randrange(2) if wanted == "branch" else 0; subject = self.put(["case", "c", j, self.lit(7)])
        a = self.name(); one = self.lit(3)
        if wanted == "else": return self.put(["case_of", subject, "c", [[1, one]], self.lit(9)], at=a)
        return self.put(["case_of", subject, "c", [[1, one], [0, self.put(["local", "main." + a + ".b1"])]], None], at=a)
    def child(self, kind):
        r = self.r
        if kind == "literal": return self.lit((1 << WIDTHS[self.n // 3 % 9] - 1) + r.randrange(30) if self.n % 3 == 0 else self.small())
        if kind == "local": return self.put(["local", "main.p"])
        if kind == "let": return self.let(self.lit(self.small()))
        if kind == "tuple": return self.tuple(self.lit(3), self.lit(8), self.lit(2))
        if kind == "case": return self.case()
        if kind in ("add", "sub"): a = self.lit(self.small()); return self.prim(kind, a, self.lit(self.small()))
        if kind == "compare": x, y = r.choice([(4, 5), (5, 4), (4, 4)]); a = self.lit(x); return self.prim("compare", a, self.lit(y))
        if kind == "length": return self.put(["length", self.tuple(self.lit(2), self.lit(2)) if r.randrange(2) else self.tuple()])
        if kind == "get": t = self.tuple(self.lit(3), self.lit(8)); return self.put(["get", t, self.lit(1)])
        if kind == "analysis": return self.analysis("branch")
        return self.function(["p", "q", "r"], "q", lambda: [self.lit(self.small()) for _ in range(3)])
    def parent(self, kind, c):
        r = self.r
        if kind == "let": return self.let(c)
        if kind == "tuple": return self.tuple(c, self.lit(r.randrange(1, 9)))
        if kind == "case": return self.put(["case", "c", r.randrange(2), c])
        if kind == "length": return self.put(["length", c])
        if kind == "get": return self.put(["get", c, self.lit(r.randrange(3))])
        if kind == "analysis": s = self.put(["case", "c", 0, self.lit(1)]); return self.put(["case_of", s, "c", [[0, c], [1, self.lit(2)]], None])
        if kind == "call": return self.function(["p"], "p", lambda: [c])
        return self.prim(kind, c, self.lit(r.randrange(12)))
    def tail(self, kind):
        L = self.lit
        if kind == "empty tuple": return self.tuple()
        if kind == "equal cases": a = self.put(["case", "c", 0, L(3)]); return self.tuple(a, self.put(["case", "c", 0, L(3)]))
        if kind == "length wrong": return self.put(["length", L(3)])
        if kind.endswith("wrong") and kind != "get wrong": t = self.tuple(); return self.prim(kind.split()[0], t, L(self.small()))
        if kind == "get wrong": s = L(3); return self.put(["get", s, L(0)])
        if kind == "get outside": s = self.tuple() if self.r.randrange(2) else self.tuple(L(3)); return self.put(["get", s, L(self.r.choice([1, 20]))])
        if kind == "one child twice": a = L(self.small()); return self.prim("add", a, a)
        return self.analysis(kind)
def funded(n):
    p = Program(n); root = p.parent(PARENTS[n % 10], p.child(CHILDREN[n % 120 // 10])); k = n // 7
    if n % 7 == 0:
        low = 1 << WIDTHS[k % 9] - 1; a = p.lit(low + p.r.randrange(4)); b = p.lit(p.r.choice([0, 1, low + 1]))
        root = p.tuple(root, p.prim(["add", "sub", "compare"][k % 3], a, b))
    if n % 7 == 1: root = p.tuple(root, p.tail(TAILS[k % 11]))
    if n % 19 == 0:
        for _ in range(n // 19 % 24 + 1): root = p.let(root)
    p.defs["main"]["root"] = root
    offered = next((l for l, v in p.pool.items() if v == 1), None) or p.pool.setdefault("input", 1) and "input"
    return {"batch": "dot0305", "start": "n%d" % n, "context": {"admission": "A0", "admission_map": "M0", "build": "B0", "descriptors": {"canonical": "K0", "hash": "H0",
            "profile": "a3b-pair"}, "export": "b", "program": "P%d" % n, "schedule": "no-external-interruption", "scope": "serial-root"}, "pool": p.pool,
            "admissions": {"h": offered}, "offered": ["h"], "grant": {"W": 10**7, "C": 10**7}, "declarations": [["c", 2]],
            "program": {"entry": "main", "definitions": p.defs}, "selection": ["main", "entry", 1], "builtin_pool": ["empty", "none"]}
def evaluate(ref, text, observer):
    d = json.loads(text); p = subprocess.run([ref, d["batch"] + "/" + d["start"], observer, "program-stdin", str(len(text))], input=text, capture_output=True, timeout=60)
    return p.returncode, p.stdout, p.stderr.decode()
def variant(d, v, want, events):
    """The variant whose digest is `want`: the selected event, and the grant or the schedule at it."""
    for site, paid in events:
        x = copy.deepcopy(d); x["selection"] = list(site)
        if v[0] in "WC": x["grant"][v[0]] = paid["WC".index(v[0])] + int(v[1:]) if paid else -1
        else: x["context"]["schedule"] = {"selection": list(site), "after": v, "cause": "model-test"}
        if sha(wire(x)) == want: return x
def main():
    logs, out, ref = sys.argv[1:4]; want = {}
    for f in ("normal-results--runs.jsonl", "normal-batch-results--runs.jsonl"):
        for l in open(logs + "/" + f): r = json.loads(l); want[r["n"], r["v"]] = r["start_sha256"]
    count = collections.Counter()
    with open(out, "w") as o:
        for (n, v), h in sorted(want.items()):
            if n >= 6000: count["loops and depth, not rebuilt"] += 1; continue
            d = funded(n)
            if v != "funded":
                code, stream, _ = evaluate(ref, wire(d), "ordinary")
                if code: count["%s, not rebuilt: the evaluator refuses the program (analysis as operand)" % "variant"] += 1; continue
                events = [((r["definition"], r["occurrence"], r["visit"]), r["committed_pair"]) for r in map(json.loads, stream.splitlines()) if r["kind"] == "private-event"]
                d = variant(d, v, h, events)
            good = d is not None and sha(wire(d)) == h; count["funded" if v == "funded" else "variant", good] += 1
            if good: o.write(json.dumps([n, v, wire(d).decode()]) + "\n")
    for k, c in count.items(): print(k, c)
if __name__ == "__main__": main()
