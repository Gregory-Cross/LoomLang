"""Reviewer's own tools for 0310 (import only; no run of its own).
- Meter: an independent interpreter of the E3 forms used by the fraction program, priced by the E3-b table as read by the reviewer.
- doc(): builds an E3 start document from a template start (program, declarations kept) and an input value.
- run_ref(): runs the reference evaluator, streaming its stdout; returns result text, paid pair and count of paid events.
Values: natural = int; tuple = Python tuple; case = Case(name, j, payload)."""
import json, subprocess, sys
from collections import namedtuple
Case = namedtuple("Case", "name j payload")
NONE = Case("option", 0, ())
def bits(x): return max(1, x.bit_length())
def istup(v): return isinstance(v, tuple) and not isinstance(v, Case)
def h(v): return bits(v) if isinstance(v, int) else 1
def order(k): return Case("order", k, ())
sys.setrecursionlimit(1000000)

class Stop(Exception): pass

class Meter:
    """fault: optional name of a planted price fault, for controls."""
    def __init__(self, prog, fault=None, max_events=10**9):
        self.defs = prog["definitions"]; self.W = self.C = self.E = 0; self.fault = fault; self.max = max_events
    def pay(self, w, c):
        self.W += w; self.C += c; self.E += 1
        if self.E > self.max: raise Stop("capped")
    def prim(self, op, x, y):
        if not (isinstance(x, int) and isinstance(y, int)):
            self.pay(h(x) + h(y) + 1, 0); return NONE
        a, b = bits(x), bits(y); m = max(a, b); p = bits(2 * (a + b + 2))
        if op == "add": self.pay(a + b + (m + 1) + 4 * p + 2 * (m + 1), bits(x + y)); return x + y
        if op == "sub": self.pay(a + b + a + 4 * p + 2 * (m + 1), bits(max(x - y, 0))); return max(x - y, 0)
        extra = 2 * m if a == b else 0
        if self.fault == "compare-no-scan": extra = 0
        self.pay(a + b + 3 + 4 * p + 1 + extra, 2)
        return order(0 if x < y else 1 if x == y else 2)
    def call(self, name, args):
        d = self.defs[name]
        while True:
            if "root" in d:
                env = {name + "." + p: v for p, v in zip(d["parameters"], args)}
                return self.ev(name, d["sites"], d["root"], env)
            for i, r in enumerate(d["rules"]):
                env = {}
                if all(self.match(pt, v, "%s.r%d." % (name, i), env) for pt, v in zip(r["patterns"], args)):
                    return self.ev(name, d["sites"], r["body"], env)
            raise Stop("unmatched")
    def match(self, pt, v, pre, env):
        if pt[0] == "var": env[pre + pt[1]] = v; return True
        _, nm, j, ch = pt
        if not (isinstance(v, Case) and v.name == nm and v.j == j): return False
        if not ch: return istup(v.payload) and v.payload == ()
        return self.match(ch[0], v.payload, pre, env)
    def ev(self, dn, sites, k, env):
        s = sites[k]; t = s[0]; E = lambda x, e=env: self.ev(dn, sites, x, e)
        if t == "local": self.pay(1, 0); return env[s[1]]
        if t == "literal": self.pay(1, 0); return self.pool[s[1]]
        if t == "let":
            v = E(s[1]); e2 = dict(env); e2["%s.%s" % (dn, k)] = v; return E(s[2], e2)
        if t == "call":
            args = [E(a) for a in s[2]]; self.pay(1, 0); return self.call(s[1], args)
        if t == "tuple":
            vs = [E(a) for a in s[1]]; j = len(vs)
            w = sum(map(h, vs)) + j + 1
            if self.fault == "tuple-no-plus1": w -= 1
            self.pay(w, j + 1); return tuple(vs)
        if t == "case":
            v = E(s[3]); self.pay(h(v) + 2, 2); return Case(s[1], s[2], v)
        if t == "case_of":
            v = E(s[1])
            if not (isinstance(v, Case) and v.name == s[2]): return NONE
            for pos, (j, body) in enumerate(s[3]):
                if j == v.j:
                    e2 = dict(env); e2["%s.%s.b%d" % (dn, k, pos)] = v.payload; return E(body, e2)
            if s[4] is None: raise Stop("uncovered")
            return E(s[4])
        if t == "prim":
            x = E(s[2][0]); y = E(s[2][1]); return self.prim(s[1], x, y)
        if t == "length":
            v = E(s[1])
            if istup(v): self.pay(1 + bits(len(v)), bits(len(v))); return len(v)
            self.pay(h(v) + 1, 0); return NONE
        if t == "get":
            v = E(s[1]); i = E(s[2])
            if istup(v) and isinstance(i, int):
                if i < len(v): self.pay(2 + bits(i), 0); return v[i]
                self.pay(h(v) + h(i) + 1, 0); return NONE
            self.pay(h(v) + h(i) + 1, 0); return NONE
        raise ValueError(t)
    def run(self, entry, value, pool):
        self.pool = pool; self.pay(1, 0)  # top.entry
        return self.call(entry, [value])

def show(v):
    if isinstance(v, int): return str(v)
    if istup(v): return "\u27e8" + ",".join(map(show, v)) + "\u27e9"
    return "%s.%d(%s)" % (v.name, v.j, show(v.payload))

COUNTS = {"option": 2, "order": 3, "truth": 2}
def find_prog(t):
    return t["program"]
def literal_pool(t):
    """Decode the template's pool into values for every label (literal reads)."""
    P = t["pool"]; out = {}
    def dec(l):
        e = P[l]
        if isinstance(e, int): return e
        if e[0] == "natural": return int(e[2][::-1], 2)
        if e[0] == "tuple": return tuple(dec(x) for x in e[1])
        return Case(e[1], e[3], dec(e[4]))
    for l in P: out[l] = dec(l)
    return out

def doc(t, value, start, grant=(10**15, 10**15), program=None, declarations=None):
    """Start document: the template's program literals kept (only labels named by the program's literals), plus the input."""
    prog = program or t["program"]
    decl = declarations or t["declarations"]
    counts = dict(COUNTS); counts.update({n: c for n, c in decl})
    lits = set()
    for d in prog["definitions"].values():
        for s in d["sites"].values():
            if s[0] == "literal": lits.add(s[1])
    tp = literal_pool(t)
    pool = {}; bykey = {}
    def key(v): return json.dumps(v, default=lambda c: ["case", c.name, c.j, c.payload]) + type(v).__name__
    def put(v, label=None):
        k = (type(v).__name__, show(v))
        if k in bykey: return bykey[k]
        if isinstance(v, int): e = v
        elif istup(v): e = ["tuple", [put(x) for x in v]]
        else: e = ["case", v.name, counts[v.name], v.j, put(v.payload)]
        lab = label or "v%d" % len(pool)
        pool[lab] = e; bykey[k] = lab; return lab
    for l in sorted(lits): put(tp[l], l)
    inp = put(value)
    return {"batch": "R0310", "start": start, "context": t["context"], "pool": pool, "admissions": {"input": inp},
            "offered": ["input"], "grant": {"W": grant[0], "C": grant[1]}, "declarations": decl, "program": prog,
            "selection": [prog["entry"], "entry", 1], "builtin_pool": []}

def run_ref(ref, d, observer="ordinary", timeout=3600):
    """Streams stdout; returns (exit, result-or-other text, [W,C] committed pair, paid events, stderr head)."""
    b = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
    p = subprocess.Popen([ref, "%s/%s" % (d["batch"], d["start"]), observer, "program-stdin", str(len(b))],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    p.stdin.write(b); p.stdin.close()
    last_ev = None; last = None; n = 0
    for line in p.stdout:
        if b'"kind":"private-event"' in line[:400] or b'"private-event"' in line:
            last_ev = line
        last = line
    err = p.stderr.read().decode("utf-8", "replace"); rc = p.wait()
    j = json.loads(last_ev) if last_ev else {}
    pair = j.get("committed_pair"); n = j.get("committed_prefix_after")
    proj = json.loads(last) if last else None
    res = None
    if proj and proj.get("kind") == "public-projection":
        pr = proj["projection"]; res = pr.get("result", pr)
    elif proj: res = proj
    return rc, res, pair, n, err[:300]
