"""Recomputes V, R, growth and largest_alive from the start document and the lines of the record.
Author: the reviewer. It never looks at a value of the document, computes no sum, compares nothing,
matches no pattern: every result, chosen branch and chosen rule is taken from the lines.
The document gives: rooms, order of the sites, scopes, jumps.  Works through the text with a cursor.
"""
import sys
sys.setrecursionlimit(1000000)
class Wrong(Exception): pass
class End(Exception): pass
class Jump(Exception): pass

def formed(x): return isinstance(x, list) and x[0] == "formed"

def rooms_of(defs):
    def at(d, e):
        f = d["sites"][e]; k = f[0]
        if k in ("local", "literal"): return 1
        if k == "let": return max(at(d, f[1]), 1 + at(d, f[2]))
        if k == "case_of":
            return max([at(d, f[1])] + [1 + at(d, b) for _, b in f[3]] + ([at(d, f[4])] if f[4] is not None else []))
        return max([1] + [i + at(d, c) for i, c in enumerate(kids(f))])
    def pv(p): return 1 if p[0] == "var" else sum(map(pv, p[3]))
    out = {}
    for n, d in defs.items():
        body = at(d, d["root"]) if "root" in d else max([0] + [sum(map(pv, x["patterns"])) + at(d, x["body"]) for x in d["rules"]])
        out[n] = 1 + len(d["parameters"]) + body
    return out
def kids(f):
    return {"call": lambda: f[2], "tuple": lambda: f[1], "case": lambda: [f[3]], "prim": lambda: f[2],
            "length": lambda: [f[1]], "get": lambda: f[1:3]}[f[0]]()

FORMS = {"local": "local", "literal": "literal", "call": "call", "tuple": "tuple", "case": "case", "length": "length", "get": "get"}

class Replay:
    def __init__(self, doc, lines, fault=None):
        self.defs, self.lines, self.n = doc["program"]["definitions"], lines, 0
        self.entry, self.fault = doc["program"]["entry"], fault
        self.L = doc["grant"]["L"]
        self.room = rooms_of(self.defs)
        self.parts, self.cost = {}, {}      # name k -> the formed names it has as fields; its cost
        self.holders, self.R, self.k = [], 0, 0      # holders: one entry for each reference held
        self.largest, self.checks, self.acts, self.last = 0, [], 0, 0
    # -- lines
    def peek(self): return self.lines[self.n] if self.n < len(self.lines) else {}
    def line(self, kind, definition, site, transition=None):
        l = self.peek()
        if l.get("kind") != kind or l.get("transition") != transition or l.get("definition") != definition or l.get("occurrence") != site:
            raise Wrong("line %d: expected %s %s.%s, found %s %s %s" % (self.n, transition or kind, definition, site, l.get("kind"), l.get("transition"), l.get("site")))
        self.n += 1; return l
    # -- holders
    def V(self):
        seen, todo, v = set(), [x[1] for x in self.holders if formed(x)], 0
        while todo:
            k = todo.pop()
            if k in seen: continue
            if k not in self.cost: raise Wrong("name %d was never formed" % k)
            seen.add(k); v += self.cost[k]; todo += self.parts[k]
        return v
    def hold(self, x): self.holders.append(x)
    def drop(self, n):                      # the last n holders go
        if n: del self.holders[-n:]
    def under(self, n):                     # the n holders just below the last one go
        if n: del self.holders[-1 - n:-1]
    # -- one event: compares what the line says about the check, gives back its Stage fragment or ends
    def event(self, d, site, growth, act):
        l = self.line("private-event", d, site)
        if l["activation"] != act: raise Wrong("activation")
        frs = {f["phase"]: f for f in l["fragments"]}
        w, c = l["requested"] or (None, None)
        g = c if growth is None else growth
        chk = frs.get("LiveCheck")
        tm = l["terminal"].get("stop") or {}
        if self.fault == "operands" and self.last: self.holders, old = self.holders[:-self.last], self.holders
        v = self.V() if g is not None else None
        if self.fault == "operands" and self.last: self.holders = old
        if chk is None:
            if tm.get("axis") == "live": raise Wrong("a refusal by L without its check")
            reached = "FullHold" in frs
            if reached and g: raise Wrong("no LiveCheck at %s.%s" % (d, site))
        else:
            if not g: raise Wrong("a LiveCheck without growth")
            mine = dict(phase="LiveCheck", values=v, rooms=self.R, growth=g, limit=self.L,
                        affordable=v + self.R + g <= self.L, deficit=max(0, v + self.R + g - self.L))
            self.checks.append((v, self.R, g))
            if mine != chk: raise Wrong("line %d %s.%s: mine %s, record %s" % (self.n - 1, d, site, mine, chk))
            if mine["affordable"] == (tm.get("axis") == "live"): raise Wrong("ending of the check")
        if "commit" not in l["terminal"]: raise End()
        if g: self.largest = max(self.largest, v + self.R + g)
        self.committed = l
        return frs["Stage"]
    def interrupted(self):
        return "stop" in self.committed["terminal"]
    def form(self, st, c, n):
        """a formation: result held, then the n operands go"""
        r = st["reference"]
        if formed(r) and c:
            self.k += 1
            if self.fault == "names": pass
            elif r[1] != self.k: raise Wrong("name %s is not the %d-th" % (r, self.k))
            if "width" in st and "binary_digits" in st: cost = st["width"]
            elif "slots" in st: cost = 1 + len(st["slots"]) if st["header"]["kind"] == "tuple" else 2
            else: cost = st["width"]        # length
            if cost != c: raise Wrong("cost %d, paid %d" % (cost, c))
            self.cost[r[1]] = cost; self.parts[r[1]] = [x[1] for x in st.get("slots", []) if formed(x)]
        elif c or (formed(r) and r[1] not in self.cost): raise Wrong("result of an unformed value")
        self.hold(r)
        if self.interrupted(): raise End()
        self.under(n)
    # -- a site. Ends with one more holder: the result. env: binder -> name, for a check of the reads
    def site(self, d, e, env, act, whole):
        D = self.defs[d]; f = D["sites"][e]; k = f[0]
        if k == "local" or k == "literal":
            st = self.event(d, e, 0, act)
            if k == "local" and st["reference"] != env[f[1]]: raise Wrong("read of %s" % f[1])
            return self.form(st, 0, 0)
        if k == "let":
            self.site(d, f[1], env, act, False)
            l = self.line("private-structure", d, e, "let-extension")
            if l["reference"] != self.holders[-1]: raise Wrong("let")
            self.site(d, f[2], {**env, "%s.%s" % (d, e): l["reference"]}, act, whole)
            return self.under(0 if self.fault == "let" else 1)
        if k == "case_of":
            self.line("private-structure", d, e, "analysis-enter")
            self.site(d, f[1], env, act, False)
            l = self.line("private-structure", d, e, "analysis-select"); s = l["selection"]
            if l["subject_reference"] != self.holders[-1]: raise Wrong("subject")
            if s["kind"] == "branch":
                b = s["binding"]["reference"]; self.hold("nothing" if self.fault == "branch" else b); self.under(1)
                n = s["position"]
                return self.site(d, s["body"]["occurrence"], {**env, "%s.%s.b%d" % (d, e, n): b}, act, whole) or self.under(1)
            if s["kind"] == "else":
                self.drop(1); return self.site(d, s["body"]["occurrence"], env, act, whole)
            self.hold(s["reference"]); return self.under(1)
        cs = kids(f); first = len(self.holders)
        for c in cs: self.site(d, c, env, act, False)
        ops = self.holders[first:]
        if k != "call":
            self.last = len(cs); st = self.event(d, e, None, act); self.last = 0
            return self.form(st, self.committed["event_debit"][1], len(cs))
        t = f[1]; jump = whole and t == d
        if self.fault == "jump": jump = False
        st = self.event(d, e, 0 if jump else self.room[t], act)
        if [b["reference"] for b in st["bindings"]] != ops: raise Wrong("arguments")
        self.acts += 1
        if st["activation"] != self.acts: raise Wrong("number of the activation")
        if self.interrupted(): raise End()
        if jump: raise Jump(len(cs))
        self.R += self.room[t]
        self.activation(t, ops, self.acts, (d, e))
        self.R -= self.room[t]
    def activation(self, t, args, act, call):
        """parameters are the last holders. Ends with the result in their place"""
        base = len(self.holders) - len(args); D = self.defs[t]
        while True:
            env, body = {"%s.%s" % (t, p): a for p, a in zip(D["parameters"], args)}, D.get("root")
            if body is None:
                l = self.line("private-structure", call[0], call[1], "rule-selection")
                if l["selection"] != "matched": raise End()
                s = l["selected"]; env = {b["binder"]: b["reference"] for b in s["substitution"]}; body = s["body"]["occurrence"]
                if self.fault != "rulevars":
                    for x in env.values(): self.hold(x)
            try:
                self.site(t, body, env, act, True); break
            except Jump as j:
                n = j.args[0]; args = self.holders[-n:]; del self.holders[base:]; self.holders += args
                act = self.acts; call = (t, self.committed["occurrence"])
        self.under(len(self.holders) - 1 - base)
    def run(self):
        try:
            st = self.event(self.entry, "entry", self.room[self.entry], None)
            self.R = self.room[self.entry]; self.acts = 1
            if self.interrupted(): raise End()
            a = [b["reference"] for b in st["bindings"]]; self.hold(a[0])
            self.activation(self.entry, a, 1, (self.entry, "entry"))
        except End: pass
        while self.n < len(self.lines) - 1:   # after the end only cuts and the line of a refused rule call
            if self.peek().get("transition") not in ("analysis-subject-cut", "rule-selection"): raise Wrong("line after the end")
            self.n += 1
        p = self.lines[-1]
        if p["kind"] != "public-projection" or p["largest_alive"] != self.largest: raise Wrong("largest_alive: mine %d, record %s" % (self.largest, p.get("largest_alive")))
        return self.checks, self.largest

def replay(doc, lines, fault=None): return Replay(doc, lines, fault).run()
if __name__ == "__main__":
    import json
    doc = json.load(open(sys.argv[1])); lines = [json.loads(l) for l in open(sys.argv[2])]
    for v, r, g in replay(doc, lines)[0]: print("V=%d R=%d growth=%d" % (v, r, g))
