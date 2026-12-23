"""The records under the decided rule for names, made from the records of today.
Decision: the k-th value formed in a run is value k, whether or not an equal one was formed before, and the member `interned` goes.
translate(document, stdout) -> the new bytes. The old record alone doesn't say which of two equal values a name means, so the program is followed beside
the record: every value formed is a node of its own with its old and its new name, and each place of a record that holds a name is asked which node it
means. The old name of that node must be the name that stands there; otherwise the translation stops. Written from the decision and the record's form;
the Lean text was not used (its translation goes the other way, from new to old).
python3 -B names.py EVALUATOR DOCUMENT.json OBSERVER"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.setrecursionlimit(1000000)
dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
class Node:
    __slots__ = "old new tag kids".split()          # tag: a number, "t", or (choice, count, number)
    def __init__(self, tag, kids, old, new): self.tag, self.kids, self.old, self.new = tag, kids, old, new
class Ended(Exception): pass
class Mismatch(Exception): pass
def content(n): return n.tag if isinstance(n.tag, int) else (n.tag, *map(content, n.kids))
class Shadow:
    def __init__(self, d, lines):
        self.d, self.lines, self.at, self.k, self.out = d, lines, 0, 0, []
        self.defs, self.frames, self.activation = d["program"]["definitions"], {}, 0
        decl = d["declarations"]; self.counts = {"option": 2, "order": 3, "truth": 2, **dict(decl if isinstance(decl, list) else decl.items())}
        self.nodes, roots = {}, [d["admissions"][d["offered"][0]], *d["builtin_pool"], *(s[1] for f in self.defs.values() for s in f["sites"].values() if s[0] == "literal")]
        self.roots = [self.pooled(x) for x in roots]; have = {}
        def walk(n):
            have.setdefault(content(n), n); [walk(c) for c in n.kids]
        for n in self.roots: walk(n)
        self.empty = have.get(("t",)) or Node("t", [], ["builtin", "empty-tuple"], ["builtin", "empty-tuple"])
        self.none = have.get((("option", 2, 0), ("t",))) or Node(("option", 2, 0), [self.empty], ["builtin", "none"], ["builtin", "none"])
    def pooled(self, label):
        if label not in self.nodes:
            e = self.d["pool"][label]; n = e if isinstance(e, int) else int(e[2][::-1], 2) if e[0] == "natural" else None
            if n is not None: name = ["canonical", "natural-zero"] if n == 0 else label; self.nodes[label] = Node(n, [], name, name)
            else: self.nodes[label] = Node("t" if e[0] == "tuple" else (e[1], e[2], e[3]), [self.pooled(x) for x in (e[1] if e[0] == "tuple" else [e[4]])], label, label)
        return self.nodes[label]
    # ---- one line
    def line(self):
        r = self.lines[self.at]; self.at += 1; return r
    def name(self, holder, key, node):
        if holder[key] != node.old: raise Mismatch("line %d: %s holds %r, the followed value is called %r" % (self.at, key, holder[key], node.old))
        holder[key] = node.new
    def drop(self, x):
        if isinstance(x, dict):
            x.pop("interned", None); [self.drop(v) for v in x.values()]
        elif isinstance(x, list): [self.drop(v) for v in x]
    def left(self, x, seen, way=""):
        """No old-style name may stand in a place that was not asked for."""
        if id(x) in seen: return
        if isinstance(x, dict):
            for k, v in x.items():
                if (id(x), k) not in self.done: self.left(v, seen, way + "/" + k)
        elif isinstance(x, list):
            if len(x) == 2 and x[0] == "formed" and isinstance(x[1], int): raise Mismatch("line %d: a name at %s was not translated" % (self.at, way))
            for i, v in enumerate(x):
                if (id(x), i) not in self.done: self.left(v, seen, way)
    def put(self, holder, key, node): self.name(holder, key, node); self.done.add((id(holder), key))
    def emit(self, r): self.left(r, set()); self.drop(r); self.out.append(dump(r))
    def pending(self, r):
        for m in ("pending_arguments", "pending_construction", "pending_primitives"):
            for f in r.get(m, ()):
                nodes = self.frames[f["activation"], f["definition"], f["occurrence"]]
                for key in ("completed", "contribution_reads"):
                    for c in f.get(key, ()): self.put(c, "reference", nodes[c["position"] - 1])
    def event(self, site, operands=(), form=None, chosen=None, source=None):
        """A priced event. form: None, or the tag and children of the value it makes; chosen: the node it selects. Returns the node."""
        r = self.line(); self.done = set()
        if r["kind"] != "private-event" or (r["definition"], r["occurrence"]) != site: raise Mismatch("line %d is not the event at %s" % (self.at, site))
        self.pending(r); committed = "commit" in r["terminal"]; stage = next((f for f in r["fragments"] if f["phase"] == "Stage"), None)
        node = chosen
        if form and stage: self.k += 1; node = Node(form[0], form[1], stage["reference"], ["formed", self.k])
        def walk(x, key=None):
            if isinstance(x, list):
                if key == "slots":
                    for i in range(len(x)): self.put(x, i, node.kids[i])
                elif key == "bindings":
                    for i, b in enumerate(x): self.put(b, "reference", operands[i] if operands else source[0])
                else: [walk(v) for v in x]
            elif isinstance(x, dict):
                if key == "payload_source": self.put(x, "reference", self.empty)
                elif "reference" in x: self.put(x, "reference", operands[x["position"] - 1] if "position" in x or x.get("access") else node)
                if "obtained_reference" in x: self.put(x, "obtained_reference", node)
                if isinstance(x.get("tuple"), (str, list)): self.put(x, "tuple", operands[0]); self.put(x, "index", operands[1])        # the position check of a get
                for k, v in x.items():
                    if k not in ("reference", "obtained_reference") and (id(x), k) not in self.done: walk(v, k)
        walk(r["fragments"]); walk(r.get("primitive"))
        s = r["source"]
        if source:
            self.put(s, "reference", source[0])
            for k in ("argument_reference", "subject_reference"):
                if k in s: self.put(s, k, source[1])
        for o in s.get("operands", ()): self.put(o, "reference", operands[o["position"] - 1])
        self.emit(r)
        if "stop" in r["terminal"] or not committed: raise Ended
        return node
    def structure(self, transition):
        r = self.line(); self.done = set()
        if r.get("transition") != transition: raise Mismatch("line %d: %s expected" % (self.at, transition))
        return r
    # ---- the program
    def eval(self, a, d, s, env):
        n = self.defs[d]["sites"][s]; k, site = n[0], (d, s); go = lambda x, e=env: self.eval(a, d, x, e)
        def children(xs):
            got = self.frames[a, d, s] = []
            for x in xs: got.append(go(x))
            if k == "call": self.ready = got
            return self.frames.pop((a, d, s))
        if k == "local": v, by = env[n[1]]; return self.event(site, chosen=v, source=(v, by))
        if k == "literal": v = self.pooled(n[1]); return self.event(site, chosen=v, source=(v, None))
        if k == "let":
            v = go(n[1]); r = self.structure("let-extension"); b = r.get("binding", r); self.put(b, "reference", v); self.emit(r); return go(n[2], {**env, d + "." + s: (v, v)})
        if k == "tuple": vs = children(n[1]); return self.event(site, vs, ("t", vs))
        if k == "case": vs = children([n[3]]); return self.event(site, vs, ((n[1], self.counts[n[1]], n[2]), vs))
        if k == "case_of":
            r = self.structure("analysis-enter"); self.emit(r); v = go(n[1]); r = self.structure("analysis-select"); self.put(r, "subject_reference", v)
            same = isinstance(v.tag, tuple) and v.tag[:2] == (n[2], self.counts[n[2]]); arm = next((i for i, (j, _) in enumerate(n[3]) if same and j == v.tag[2]), None)
            for x in r["accesses"]:
                self.put(x, "reference", v)
                if "obtained_reference" in x: self.put(x, "obtained_reference", v.kids[0])
            sel = r["selection"]
            if "reference" in sel: self.put(sel, "reference", self.none)
            if "binding" in sel: self.put(sel["binding"], "reference", v.kids[0]); self.put(sel["binding"], "subject_reference", v)
            self.emit(r)
            if not same: return self.none
            return go(n[4]) if arm is None else go(n[3][arm][1], {**env, "%s.%s.b%d" % (d, s, arm): (v.kids[0], v)})
        if k == "call": vs = children(n[2]); self.event(site, vs); return self.enter(n[1], vs)
        vs = children(n[2] if k == "prim" else n[1:]); x, y = vs[0], vs[-1]; numbers = isinstance(x.tag, int) and isinstance(y.tag, int); form, chosen = None, self.none
        if k == "length" and x.tag == "t": form = (len(x.kids), [])
        elif k == "get" and x.tag == "t" and isinstance(y.tag, int) and y.tag < len(x.kids): chosen = x.kids[y.tag]
        elif k == "prim" and numbers: form = {"add": lambda: (x.tag + y.tag, []), "sub": lambda: (max(x.tag - y.tag, 0), []), "compare": lambda: (("order", 3, 0 if x.tag < y.tag else 1 if x.tag == y.tag else 2), [self.empty])}[n[1]]()
        return self.event(site, vs, form, None if form else chosen)
    def fits(self, p, v, got, by):
        if p[0] == "var": got.append((p[1], (v, by))); return True
        if v.tag != (p[1], self.counts[p[1]], p[2]): return False
        return self.fits(p[3][0], v.kids[0], got, by) if p[3] else v.kids[0].tag == "t" and not v.kids[0].kids
    def enter(self, f, vs):
        self.activation += 1; a = self.activation; g = self.defs[f]
        if "root" in g: return self.eval(a, f, g["root"], {f + "." + p: (v, v) for p, v in zip(g["parameters"], vs)})
        r = self.structure("rule-selection")
        def at(x, more=0):
            v = vs[x["parameter_position"] - 1]
            for _ in range(x["payload_depth"] + more): v = v.kids[0]
            return v
        for x in r["ready_arguments"]: self.put(x, "reference", vs[x["position"] - 1])
        for t in [*r["rejected"], *([r["selected"]] if "selected" in r else [])]:
            for x in t["accesses"]:
                self.put(x, "reference", at(x))
                if "obtained_reference" in x: self.put(x, "obtained_reference", at(x, 1))
            for x in t.get("discarded_bindings", t.get("substitution", ())): self.put(x, "reference", at(x)); self.put(x, "argument_reference", vs[x["parameter_position"] - 1])
        if "failure" in r:
            for i, v in enumerate(vs): self.put(r["failure"]["argument_references"], i, v)
        self.emit(r)
        for i, u in enumerate(g["rules"]):
            got = []
            if all(self.fits(p, v, got, v) for p, v in zip(u["patterns"], vs)): return self.eval(a, f, u["body"], {"%s.r%d.%s" % (f, i, x): b for x, b in got})
        self.shown = vs; raise Ended
    def go(self):
        e = self.d["program"]["entry"]; v = self.roots[0]; self.shown = []
        try: self.event((e, "entry"), source=(v, None)); self.activation = 0; self.shown = [self.enter(e, [v])]
        except Ended: pass
        while self.lines[self.at]["kind"] != "public-projection":
            r = self.line(); self.done = set()
            for x in r.get("ready_arguments", ()): self.put(x, "reference", self.ready[x["position"] - 1])   # a refused call with rules
            self.emit(r)
        r = self.line(); self.done = set(); todo = iter(r["private_projection_accesses"])
        def walk(n):
            x = next(todo); self.put(x, "reference", n)
            for c in n.kids: x = next(todo); self.put(x, "reference", n); self.put(x, "obtained_reference", c); walk(c)
        for n in self.shown: walk(n)
        if next(todo, None) is not None or self.at != len(self.lines): raise Mismatch("more is read or written than followed")
        self.emit(r); return "".join(x + "\n" for x in self.out).encode()
def translate(raw, out):
    lines = [json.loads(l) for l in out.splitlines()]
    if not lines or lines[0]["kind"] == "pre-entry": return out          # a report holds no name of a formed value
    assert "".join(dump(r) + "\n" for r in lines).encode() == out, "not the canonical form of a record"
    return Shadow(json.loads(raw), lines).go()
if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "set")); import run
    raw = open(sys.argv[2], "rb").read().rstrip(b"\n"); sys.stdout.buffer.write(translate(raw, run.ask_evaluator(sys.argv[1], raw, sys.argv[3])[1]))
