"""A desk model of edition 3, written from EDITION.md and PROGRAM-INPUT.md alone, to predict a run before the evaluator is asked.
predict(document) -> {"ending","result","W","C","paid","events","selected","available"} for a start that is admitted. It does not judge admission.
Sentences are cited as in rules/sentences.tsv. Values: int, ("t", v...), ("c", choice, count, number, v)."""
import sys
sys.setrecursionlimit(100000)
EMPTY = ("t",); NONE = ("c", "option", 2, 0, EMPTY); BUILTIN = {"option": 2, "order": 3, "truth": 2}
bits = lambda n: max(1, n.bit_length())                                   # L19.3
h = lambda v: bits(v) if isinstance(v, int) else 1                        # L19.4, L49.9
class End(Exception): pass
def text(v):
    if isinstance(v, int): return str(v)
    if v[0] == "t": return "⟨" + ",".join(map(text, v[1:])) + "⟩"
    return "%s.%d(%s)" % (v[1], v[3], text(v[4]))
shown = lambda v: v if isinstance(v, int) else text(v)                    # L116.14, L116.15
class Run:
    def __init__(self, d):
        self.d, self.W, self.C = d, d["grant"]["W"], d["grant"]["C"]
        self.visits, self.paid, self.spent, self.events, self.sample = {}, 0, [0, 0], [], None
        self.defs, self.pool = d["program"]["definitions"], {}
        decl = d["declarations"]; self.counts = {**BUILTIN, **dict(decl if isinstance(decl, list) else decl.items())}
        s = d["context"]["schedule"]; self.stop = s if isinstance(s, dict) else None
    def value(self, label):
        if label not in self.pool:
            e = self.d["pool"][label]
            self.pool[label] = e if isinstance(e, int) else int(e[2][::-1], 2) if e[0] == "natural" else ("t", *map(self.value, e[1])) if e[0] == "tuple" else ("c", e[1], e[2], e[3], self.value(e[4]))
        return self.pool[label]
    def due(self, place, after): return self.stop and self.stop["selection"] == list(place) and self.stop["after"] == after
    def pay(self, d, s, row, w, c):
        """One priced event. `c` is a number, or a function for arithmetic, which is sized after the work is held (L53.10)."""
        v = self.visits[d, s] = self.visits.get((d, s), 0) + 1; place = (d, s, v)       # L3.4, at the event
        self.events.append((d + "." + s, row)); cut = lambda: self.stop["cause"]
        if self.due(place, "before-quote"): raise End("stop before-quote", cut())       # L122.2
        if w > self.W: raise End("cut work", None)                                      # L51.1
        c = c() if callable(c) else c
        if c > self.C: raise End("cut construction", None)
        if self.due(place, "hold"): raise End("stop hold", cut())
        self.W -= w; self.C -= c; self.spent[0] += w; self.spent[1] += c; self.paid += 1
        if list(place) == self.d["selection"]: self.sample = [[w, c], [self.W, self.C]]  # L116.5
        if self.due(place, "commit"): raise End("stop commit", cut())
    def eval(self, d, s, env):
        sites = self.defs[d]["sites"]; n = sites[s]; k = n[0]; go = lambda x, e=env: self.eval(d, x, e)
        if k == "local": self.pay(d, s, "local", 1, 0); return env[n[1]]
        if k == "literal": self.pay(d, s, "literal", 1, 0); return self.value(n[1])
        if k == "let": v = go(n[1]); return go(n[2], {**env, d + "." + s: v})
        if k == "tuple":
            vs = [go(x) for x in n[1]]; self.pay(d, s, "tuple", sum(map(h, vs)) + len(vs) + 1, len(vs) + 1); return ("t", *vs)
        if k == "case": v = go(n[3]); self.pay(d, s, "case", h(v) + 2, 2); return ("c", n[1], self.counts[n[1]], n[2], v)
        if k == "case_of":
            v = go(n[1])
            if isinstance(v, int) or v[0] != "c" or v[1:3] != (n[2], self.counts[n[2]]): return NONE     # L67.4
            for i, (j, body) in enumerate(n[3]):
                if j == v[3]: return go(body, {**env, "%s.%s.b%d" % (d, s, i): v[4]})                    # L67.2
            return go(n[4])                                                                              # L67.3
        if k == "call": vs = [go(x) for x in n[2]]; self.pay(d, s, "call", 1, 0); return self.enter(n[1], vs)
        if k == "length":
            v = go(n[1]); t = not isinstance(v, int) and v[0] == "t"; j = len(v) - 1 if t else 0
            self.pay(d, s, "length", 1 + bits(j) if t else h(v) + 1, bits(j) if t else 0); return j if t else NONE
        if k == "get":
            t, i = go(n[1]), go(n[2]); inside = not isinstance(t, int) and t[0] == "t" and isinstance(i, int) and i < len(t) - 1
            self.pay(d, s, "get", 2 + bits(i) if inside else h(t) + h(i) + 1, 0); return t[i + 1] if inside else NONE
        x, y = go(n[2][0]), go(n[2][1]); op = n[1]
        if not (isinstance(x, int) and isinstance(y, int)): self.pay(d, s, op, h(x) + h(y) + 1, 0); return NONE
        a, b = bits(x), bits(y); m, p = max(a, b), bits(2 * (a + b + 2))
        if op == "add": self.pay(d, s, op, a + b + m + 1 + 4 * p + 2 * (m + 1), bits(x + y)); return x + y
        if op == "sub": z = max(x - y, 0); self.pay(d, s, op, a + b + a + 4 * p + 2 * (m + 1), bits(z)); return z
        self.pay(d, s, op, a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2); return ("c", "order", 3, 0 if x < y else 1 if x == y else 2, EMPTY)
    def fits(self, p, v, got):
        if p[0] == "var": got.append((p[1], v)); return True
        if isinstance(v, int) or v[0] != "c" or v[1:4] != (p[1], self.counts[p[1]], p[2]): return False
        return self.fits(p[3][0], v[4], got) if p[3] else v[4] == EMPTY                                  # L69.5
    def enter(self, f, vs):
        g = self.defs[f]
        if "root" in g: return self.eval(f, g["root"], {f + "." + p: v for p, v in zip(g["parameters"], vs)})
        for i, r in enumerate(g["rules"]):                                                               # L69.3
            got = []
            if all(self.fits(p, v, got) for p, v in zip(r["patterns"], vs)): return self.eval(f, r["body"], {"%s.r%d.%s" % (f, i, x): v for x, v in got})
        raise End("failure", [f, [shown(v) for v in vs]])                                                # L69.8
    def go(self):
        e = self.d["program"]["entry"]
        try:
            self.pay(e, "entry", "entry", 1, 0)
            end = "return", shown(self.eval(e, self.defs[e]["root"], {e + "." + self.defs[e]["parameters"][0]: self.value(self.d["admissions"][self.d["offered"][0]])}))
        except End as x: end = x.args
        selected, available = self.sample or [[0, 0], [self.W, self.C]]
        return dict(ending=end[0], result=end[1], W=self.spent[0], C=self.spent[1], paid=self.paid, events=len(self.events), selected=selected, available=available)
def predict(d): return Run(d).go()
