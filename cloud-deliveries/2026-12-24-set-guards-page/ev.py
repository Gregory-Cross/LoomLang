#!/usr/bin/env python3
"""A small evaluator of edition 4, written from its page (EDITION.md, MEMBERS.md, DIVISION-PRICE.md) and from the page and contract of
edition 3 where the first says so. It is made for trials of misreadings, so nearly every rule has a line of its own.

    python3 ev.py ordinary|linked-exact < document        exit 0 with the record, 2 with `refused:` on standard error"""
import json, re, sys
sys.setrecursionlimit(10**7)
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)

class Refused(Exception): pass
class Stop(Exception):
    def __init__(self, stop, public): self.stop, self.public = stop, public
class Unmatched(Exception):
    def __init__(self, target, args): self.target, self.args_ = target, args

def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
def need(ok, words="the document"):
    if not ok: raise Refused(words)
def bits(n): return n.bit_length() or 1

# ---------------------------------------------------------------- the reader
SPACE = re.compile(r"[ \t\r\n]*")
STRING = re.compile(r'"([^"\\\x00-\x1f]*)"')
NUMBER = re.compile(r"0|[1-9][0-9]*")
AFTER = re.compile(r"[0-9.eE+\-]")
OPEN = 64
BYTES = 8000000

def read(raw):
    need(len(raw) <= BYTES, "too long")
    need(not raw.startswith(b"\xef\xbb\xbf"), "a byte order mark")
    try: t = raw.decode("utf-8")
    except UnicodeDecodeError: raise Refused("no UTF-8")
    def space(i): return SPACE.match(t, i).end()
    def value(i, depth):
        c = t[i:i + 1]
        if c == '"':
            m = STRING.match(t, i); need(m, "a string")
            return m[1], m.end()
        if c == "{":
            need(depth < OPEN, "too deep")
            o = {}; i = space(i + 1)
            if t[i:i + 1] == "}": return o, i + 1
            while True:
                m = STRING.match(t, i); need(m, "a member's name")
                need(m[1] not in o, "a member twice")
                i = space(m.end()); need(t[i:i + 1] == ":", "a colon")
                o[m[1]], i = value(space(i + 1), depth + 1)
                i = space(i)
                if t[i:i + 1] == "}": return o, i + 1
                need(t[i:i + 1] == ",", "a comma"); i = space(i + 1)
        if c == "[":
            need(depth < OPEN, "too deep")
            l = []; i = space(i + 1)
            if t[i:i + 1] == "]": return l, i + 1
            while True:
                v, i = value(i, depth + 1); l.append(v); i = space(i)
                if t[i:i + 1] == "]": return l, i + 1
                need(t[i:i + 1] == ",", "a comma"); i = space(i + 1)
        if t.startswith("null", i): return None, i + 4
        m = NUMBER.match(t, i); need(m, "a value")
        need(not AFTER.match(t, m.end()), "a number")
        return int(m[0]), m.end()
    v, i = value(space(0), 0)
    need(space(i) == len(t), "something after the document")
    return v

def text(x): return isinstance(x, str)
def number(x): return isinstance(x, int)
def members(o, names, words):
    need(isinstance(o, dict), words); need(not set(names) - set(o), words + ": a member is missing"); need(not set(o) - set(names), words + ": a further member")

# ---------------------------------------------------------------- the document
class V:                                                              # a value: number, tuple or case
    __slots__ = ("kind", "n", "slots", "choice", "count", "alt", "name", "w", "shown")
    def __init__(self, kind, name, n=None, slots=(), choice=None, count=None, alt=None):
        self.kind, self.name, self.n, self.slots, self.choice, self.count, self.alt, self.shown = kind, name, n, slots, choice, count, alt, None
        self.w = bits(n) if kind == "natural" else None

BUILTIN = {"option": 2, "order": 3, "truth": 2}
MARKS = ".(),⟨⟩"
SEVEN = ("mul", "divmod", "shl", "shr", "and", "or", "xor")
PRIMS = ("add", "sub", "compare") + SEVEN
PRICED = ("literal", "local", "call", "tuple", "case", "prim", "length", "get")

class Document:
    def __init__(self, raw):
        d = self.d = read(raw)
        members(d, ("batch", "start", "context", "pool", "admissions", "offered", "builtin_pool", "grant", "declarations", "program", "selection"), "the top")
        need(text(d["batch"]) and text(d["start"]), "batch, start")
        self.context(d["context"]); self.values(d["pool"])
        need(isinstance(d["admissions"], dict) and all(text(l) and l in d["pool"] for l in d["admissions"].values()), "admissions")
        need(isinstance(d["offered"], list) and len(d["offered"]) == 1 and text(d["offered"][0]), "offered")
        need(isinstance(d["builtin_pool"], list) and all(text(l) and l in d["pool"] for l in d["builtin_pool"]), "builtin_pool")
        need(isinstance(d["grant"], dict) and not set(d["grant"]) - {"W", "C"} and all(number(x) for x in d["grant"].values()), "grant")
        decl = d["declarations"]
        need(isinstance(decl, (dict, list)), "declarations")
        if isinstance(decl, list): need(all(isinstance(p, list) and len(p) == 2 and text(p[0]) and number(p[1]) for p in decl), "declarations")
        self.decl = [tuple(p) for p in (decl.items() if isinstance(decl, dict) else decl)]
        need(all(number(c) for _, c in self.decl), "declarations")
        need(not any(m in n for n, _ in self.decl for m in MARKS), "the name of a choice")
        s = d["selection"]
        need(isinstance(s, list) and len(s) == 3 and text(s[0]) and text(s[1]) and number(s[2]), "selection")
        self.program(d["program"]); self.schedule(d["context"]["schedule"])

    def context(self, c):
        members(c, ("admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope"), "the context")
        need(all(text(c[m]) for m in ("admission", "admission_map", "build", "program")), "the context's strings")
        need(c["export"] == "b" and c["scope"] == "serial-root", "export, scope")
        members(c["descriptors"], ("canonical", "hash", "profile"), "the descriptors")
        need(c["descriptors"]["canonical"] == "K0" and c["descriptors"]["hash"] == "H0", "canonical, hash")
        self.profile = c["descriptors"]["profile"]
        need(self.profile in ("a4-pair", "a3a-pair", "a3b-pair"), "the profile")

    def schedule(self, s):
        self.sched = None
        if s == "no-external-interruption": return
        need(isinstance(s, dict), "the schedule")
        members(s, ("selection", "after", "cause"), "the schedule")
        need(s["after"] in ("before-quote", "hold", "commit") and text(s["cause"]), "the schedule")
        t = s["selection"]
        need(isinstance(t, list) and len(t) == 3 and text(t[0]) and text(t[1]) and number(t[2]), "the schedule's selection")
        need(self.standing(t[0], t[1]) == "priced", "the schedule's site")
        need(t[2] > 0, "the schedule's visit")
        self.sched = (t[0], t[1], t[2], s["after"], s["cause"])

    def standing(self, d, o):
        if d not in self.defs: return "unknown"
        if o == "entry": return "priced" if d == self.entry else "structural"
        if o not in self.defs[d]["sites"]: return "unknown"
        return "priced" if self.defs[d]["sites"][o][0] in PRICED else "structural"

    def values(self, pool):
        need(isinstance(pool, dict), "pool")
        for e in pool.values():
            if number(e): continue
            need(isinstance(e, list) and e and text(e[0]), "a value of the pool")
            if e[0] == "natural":
                need(len(e) == 3 and number(e[1]) and text(e[2]), "a number of the pool")
                need(e[2] and not set(e[2]) - set("01"), "the digits of a number")
                need(len(e[2]) == e[1], "the width of a number")
                need(e[2] == "0" or e[2][-1] == "1", "the highest digit of a number")
            elif e[0] == "tuple": need(len(e) == 2 and isinstance(e[1], list) and all(text(l) and l in pool for l in e[1]), "a tuple of the pool")
            elif e[0] == "case": need(len(e) == 5 and text(e[1]) and number(e[2]) and number(e[3]) and text(e[4]) and e[4] in pool, "a case of the pool")
            else: need(False, "a value of the pool")
        self.pool = pool; ids = {}; done = {}; path = set()
        for top in pool:
            stack = [top]
            while stack:
                l = stack[-1]
                if l in done: stack.pop(); continue
                kids = self.kids(l)
                if l not in path:
                    path.add(l)
                    for k in kids: need(k not in path or k in done, "a value contains itself")
                    stack += [k for k in kids if k not in done]
                    continue
                e = pool[l]
                key = ("n", self.num(e)) if number(e) or e[0] == "natural" else (e[0], *(e[1:4] if e[0] == "case" else ()), *(done[k] for k in kids))
                need(key not in ids, "equal contents")
                done[l] = ids[key] = len(ids); stack.pop()
        self.zero = any(self.num(e) == 0 for e in pool.values() if number(e) or e[0] == "natural")

    def kids(self, l):
        e = self.pool[l]
        return () if number(e) or e[0] == "natural" else e[1] if e[0] == "tuple" else [e[4]]
    @staticmethod
    def num(e): return e if number(e) else int(e[2][::-1], 2)

    # -------------------------------------------------------- the program
    def program(self, p):
        members(p, ("entry", "definitions"), "the program")
        self.entry, self.defs = p["entry"], p["definitions"]
        need(text(self.entry) and isinstance(self.defs, dict) and self.entry in self.defs, "the entry")
        name = lambda n: text(n) and n != "" and "." not in n
        for d, x in self.defs.items():
            need(name(d), "the name of a definition")
            need(isinstance(x, dict) and ("root" in x) != ("rules" in x), "a definition")
            members(x, ("parameters", "sites", "root" if "root" in x else "rules"), "a definition")
            need(isinstance(x["parameters"], list) and all(name(n) for n in x["parameters"]), "the parameters")
            need(len(set(x["parameters"])) == len(x["parameters"]), "two equal parameters")
            need("entry" not in x["parameters"], "a parameter called entry")
            need(isinstance(x["sites"], dict) and all(name(n) for n in x["sites"]), "the sites")
            need("entry" not in x["sites"], "a site called entry")
            need(not set(x["parameters"]) & set(x["sites"]), "a parameter with the name of a site")
        need("root" in self.defs[self.entry] and len(self.defs[self.entry]["parameters"]) == 1, "the entry's form")
        self.binders = {}
        for d, x in self.defs.items():
            seen = set()
            if "root" in x: self.tree(d, x, x["root"], [("p", d, q) for q in x["parameters"]], seen)
            else:
                need(isinstance(x["rules"], list), "the rules")
                for i, r in enumerate(x["rules"]):
                    members(r, ("patterns", "body"), "a rule")
                    need(isinstance(r["patterns"], list), "the patterns")
                    scope = []
                    for q in r["patterns"]: self.pattern(q, scope, d, i)
                    self.tree(d, x, r["body"], list(dict.fromkeys(scope)), seen)
            need(seen == set(x["sites"]), "a site on no path")

    def pattern(self, q, scope, d, i):
        while True:
            need(isinstance(q, list) and q and text(q[0]), "a pattern")
            if q[0] == "var":
                need(len(q) == 2 and text(q[1]) and q[1] != "" and "." not in q[1], "a variable")
                scope.append(("r", d, i, q[1])); return
            need(q[0] == "con" and len(q) == 4 and text(q[1]) and number(q[2]) and isinstance(q[3], list) and len(q[3]) <= 1, "a pattern")
            if not q[3]: return
            q = q[3][0]

    @staticmethod
    def spelt(b): return {"p": lambda: f"{b[1]}.{b[2]}", "l": lambda: f"{b[1]}.{b[2]}", "b": lambda: f"{b[1]}.{b[2]}.b{b[3]}", "r": lambda: f"{b[1]}.r{b[2]}.{b[3]}"}[b[0]]()

    def tree(self, d, x, root, scope, seen):
        todo = [(root, tuple(scope))]
        while todo:
            s, sc = todo.pop()
            need(text(s) and s in x["sites"], "a child that isn't there")
            need(s not in seen, "a site written twice"); seen.add(s)
            n = x["sites"][s]; need(isinstance(n, list) and n and text(n[0]), "a site"); k = n[0]
            if k == "local":
                need(len(n) == 2 and text(n[1]), "a local")
                found = [b for b in sc if self.spelt(b) == n[1]]
                need(len(found) == 1, "a local without exactly one binder"); self.binders[d, s] = found[0]
            elif k == "literal": need(len(n) == 2 and text(n[1]) and n[1] in self.pool, "a literal")
            elif k == "let":
                need(len(n) == 3, "a let"); todo += [(n[1], sc), (n[2], sc + (("l", d, s),))]
            elif k == "call":
                need(len(n) == 3 and text(n[1]) and n[1] in self.defs and isinstance(n[2], list), "a call")
                need(len(n[2]) >= 1, "a call without arguments")
                need(len(n[2]) == len(self.defs[n[1]]["parameters"]), "the arity of a call"); todo += [(c, sc) for c in n[2]]
            elif k == "tuple": need(len(n) == 2 and isinstance(n[1], list), "a tuple"); todo += [(c, sc) for c in n[1]]
            elif k == "case": need(len(n) == 4 and text(n[1]) and number(n[2]), "a case"); todo.append((n[3], sc))
            elif k == "prim":
                need(len(n) == 3 and n[1] in PRIMS and isinstance(n[2], list) and len(n[2]) == 2, "an operation")
                need(self.profile == "a4-pair" or n[1] not in SEVEN, "an operation of a4-pair")
                todo += [(c, sc) for c in (n[2][:1] if n[2][0] == n[2][1] else n[2])]
            elif k == "length": need(len(n) == 2, "a length"); todo.append((n[1], sc))
            elif k == "get": need(len(n) == 3, "a get"); todo += [(n[1], sc), (n[2], sc)]
            elif k == "case_of":
                need(len(n) == 5 and text(n[2]) and isinstance(n[3], list), "an analysis")
                todo.append((n[1], sc))
                for i, b in enumerate(n[3]):
                    need(isinstance(b, list) and len(b) == 2 and number(b[0]), "a branch"); todo.append((b[1], sc + (("b", d, s, i),)))
                if n[4] is not None: todo.append((n[4], sc))
            else: need(False, "an unknown site")

    # -------------------------------------------------------- the grounds
    def grounds(self, observer):
        d, out = self.d, []
        def ground(cat, cause, kind, locus, **extra): out.append(dict(category=cat, cause=cause, detail=cause, locus=dict(kind=kind, **locus), **extra))
        if len(d["grant"]) < 2: ground("configuration", "missing-required-grant", "export", dict(export=d["context"]["export"]))
        o, s, v = d["selection"]
        if observer == "linked-exact":
            if v == 0: ground("configuration", "visit-zero", "selection", dict(selection=d["selection"]))
            st = self.standing(o, s)
            if st == "unknown": ground("configuration", "unknown-occurrence", "selection", dict(selection=d["selection"]))
            if st == "structural": ground("admission", "structural-selection", "selection", dict(selection=d["selection"]))
        offered = d["admissions"].get(d["offered"][0])
        if offered is None: ground("admission", "unadmitted-handle", "handle", dict(admission_map=d["context"]["admission_map"], offered=d["offered"]))
        # choices
        names, times = set(), {}
        for i, (n, c) in enumerate(self.decl):
            if n in BUILTIN: ground("admission", "built-in-choice-redeclared", "declaration", dict(declaration_position=i), choice=n)
            if n in names: ground("admission", "duplicate-choice-declaration", "declaration", dict(declaration_position=i), choice=n)
            names.add(n); times[n] = times.get(n, 0) + 1
        for n in BUILTIN: times[n] = times.get(n, 0) + 1
        counts = {**dict(self.decl), **BUILTIN}
        self.counts = counts
        there = lambda n: n in times
        count = lambda n: counts[n] if times.get(n) == 1 else None                                # None: not there, or no single one
        # roots
        visits = 0
        def walk(root, kind, locus):
            nonlocal visits
            stack = [(root, (root,))]
            while stack:
                l, path = stack.pop(); visits += 1
                need(visits <= 100000, "too many visits of the pool")
                e = self.pool[l]
                if not number(e) and e[0] == "case":
                    extra = dict(alternative=e[3], catalogue_reference=l, choice=e[1], count=e[2], path=list(path))
                    if not there(e[1]) or count(e[1]) not in (None, e[2]): ground("admission", "choice-descriptor-outside-program", kind, locus, **extra)
                    if e[3] >= e[2]: ground("admission", "root-case-number-out-of-range", kind, locus, **extra)
                stack += [(k, path + (k,)) for k in reversed(self.kids(l))]
        if offered is not None: walk(offered, "input", dict(handle=d["offered"][0], reference=offered))
        for q, x in self.defs.items():
            for s, n in x["sites"].items():
                if n[0] == "literal": walk(n[1], "literal", dict(definition=q, occurrence=s, reference=n[1], site=q + "." + s))
        self.reserved(ground, there, count)
        # written tags and heads
        for q, x in self.defs.items():
            for s, n in x["sites"].items():
                if n[0] == "case":
                    if not there(n[1]): ground("admission", "undeclared-choice", "constructor", dict(definition=q, occurrence=s), choice=n[1], alternative=n[2])
                    elif count(n[1]) is not None and n[2] >= count(n[1]): ground("admission", "case-number-out-of-range", "constructor", dict(definition=q, occurrence=s), choice=n[1], alternative=n[2], count=count(n[1]))
                if n[0] == "case_of":
                    at = dict(definition=q, occurrence=s); had = set(); c = count(n[2])
                    if not there(n[2]): ground("admission", "undeclared-analysis-choice", "occurrence", at, choice=n[2])
                    for i, (j, _) in enumerate(n[3]):
                        extra = dict(choice=n[2], position=i, alternative=j, **({} if c is None else dict(count=c)))
                        if j in had: ground("admission", "duplicate-branch-number", "occurrence", at, **extra)
                        if c is not None and j >= c: ground("admission", "branch-number-out-of-range", "occurrence", at, **extra)
                        had.add(j)
                    if n[4] is None and c is not None and len([j for j in had if j < c]) < c: ground("admission", "incomplete-case-coverage", "occurrence", at)
                    if self.profile == "a3a-pair": ground("profile", "missing-operation-row", "occurrence", at, operation="analysis", profile=self.profile)
            if "rules" not in x: continue
            if not x["rules"]: ground("admission", "empty-rule-definition", "definition", dict(definition=q))
            if self.profile == "a3a-pair": ground("profile", "missing-operation-row", "definition", dict(definition=q), operation="rule-selection", profile=self.profile)
            for i, r in enumerate(x["rules"]):
                if len(r["patterns"]) != len(x["parameters"]): ground("admission", "rule-head-arity", "rule-head", dict(definition=q, rule=i), expected=len(x["parameters"]), observed=len(r["patterns"]))
                had = set()
                for pos, pat in enumerate(r["patterns"], 1):
                    depth = 0
                    while True:
                        at = dict(definition=q, rule=i, parameter_position=pos, payload_depth=depth)
                        if pat[0] == "var":
                            if pat[1] in had: ground("admission", "duplicate-pattern-variable", "rule-head", at, variable=pat[1])
                            had.add(pat[1]); break
                        if not there(pat[1]): ground("admission", "undeclared-pattern-choice", "rule-head", at, choice=pat[1])
                        elif count(pat[1]) is not None and pat[2] >= count(pat[1]): ground("admission", "pattern-alternative-out-of-range", "rule-head", at, choice=pat[1], alternative=pat[2], count=count(pat[1]))
                        if not pat[3]: break
                        pat = pat[3][0]; depth += 1
        return out

    def reserved(self, ground, there, count):
        """builtin_pool: each label counts once for the bound of 100,000, and the grounds have a bound of their own"""
        n = 0; seen = set(); stack = list(self.d["builtin_pool"])
        while stack:
            l = stack.pop()
            if l not in seen: seen.add(l); stack += self.kids(l)
        need(len(seen) <= 100000, "too many reserved labels")
        own = {}
        def bad(l):
            e = self.pool[l]
            if number(e) or e[0] != "case": return 0
            return (not there(e[1]) or count(e[1]) not in (None, e[2])) + (e[3] >= e[2])
        def total(l):
            if l not in own: own[l] = min(bad(l) + sum(total(k) for k in self.kids(l)), 100001)
            return own[l]
        def walk(l, path, root):
            nonlocal n
            if not total(l): return
            e = self.pool[l]
            if not number(e) and e[0] == "case":
                extra = dict(alternative=e[3], catalogue_reference=l, choice=e[1], count=e[2], path=list(path))
                if not there(e[1]) or count(e[1]) not in (None, e[2]): ground("admission", "choice-descriptor-outside-program", "builtin", dict(reference=root), **extra)
                if e[3] >= e[2]: ground("admission", "root-case-number-out-of-range", "builtin", dict(reference=root), **extra)
            for k in self.kids(l): walk(k, path + (k,), root)
        need(sum(total(l) for l in self.d["builtin_pool"]) <= 100000, "too many grounds")
        for l in self.d["builtin_pool"]: walk(l, (l,), l)

    # -------------------------------------------------------- the screen
    def allvars(self, r):
        return all(q[0] == "var" for q in r["patterns"]) and len({q[1] for q in r["patterns"]}) == len(r["patterns"])
    def screen(self):
        reached, todo = {self.entry}, [self.entry]
        while todo:
            q = todo.pop(); x = self.defs[q]; roots = []
            if "root" in x: roots = [x["root"]]
            else:
                for r in x["rules"]:
                    roots.append(r["body"])
                    if self.allvars(r): break
            while roots:
                n = x["sites"][roots.pop()]; k = n[0]; ops = []
                if k == "let": roots += n[1:3]
                elif k == "call":
                    roots += n[2]
                    if n[1] not in reached: reached.add(n[1]); todo.append(n[1])
                elif k == "tuple": roots += n[1]
                elif k == "case": roots.append(n[3])
                elif k == "prim": ops = n[2]
                elif k == "length": ops = [n[1]]
                elif k == "get": ops = n[1:3]
                elif k == "case_of": roots += [n[1]] + [b[1] for b in n[3]] + ([n[4]] if n[4] is not None else [])
                for c in ops:
                    roots.append(c); m = x["sites"][c]
                    while m[0] == "let": m = x["sites"][m[2]]
                    need(m[0] != "case_of", "an analysis as an operand")

# ---------------------------------------------------------------- prices, table E4-b
def h(v): return v.w if v.kind == "natural" else 1
ZERO = ["canonical", "natural-zero"]
def top(n): return max(1, n)

def price(op, x, y, W):
    """row, kind of row, the letters of the price"""
    if x.kind != "natural" or y.kind != "natural": return op + ".wrong-kind", "work", dict(R=0, T=0, gamma=1, c=0, w=h(x) + h(y) + 1)
    a, b, X, Y = x.w, y.w, x.n, y.n
    m = max(a, b)
    zero = lambda v: v.w == 1 and v.n == 0                                                  # the zero mark
    u = (1 << b) - 1
    l = 1 << (b - 1) if b > 1 else 0
    pab = bits(2 * (a + b + 2))
    q = dict(a=a, b=b)
    if op == "add":
        row, kind, R, p, g = "add.natural", "sized", m + 1, pab, 2 * (m + 1)
        T = 4 * p
        c = lambda: bits(X + Y)
        q["work"] = 1
    elif op == "sub":
        row, kind, R, p, g = "sub.natural", "sized", a, pab, 2 * (m + 1)
        T = 4 * p
        c = lambda: bits(max(X - Y, 0))
        q["work"] = 1
    elif op == "compare":
        row, kind, R, p, g = "compare", "paired", 3, pab, 1 + 2 * m if a == b else 1
        T = 4 * p
        c = lambda: 2
    elif op == "mul":
        row, kind = "mul.natural", "sized"
        R = a + b
        p = bits(2 * (a + b + 2))
        T = R + 8 * p
        g = a * b + 2 * R
        c = lambda: bits(X * Y)
    elif op == "divmod" and zero(y):
        row, kind = "divmod.zero", "paired"
        R = 3
        p = bits(2 * (a + b + 2))
        T = 0
        g = 1
        c = lambda: 3
    elif op == "divmod" and a < b:
        row, kind = "divmod.short", "paired"
        R = a + 4
        p = bits(2 * (a + b + 2))
        T = 8 * p
        g = R
        c = lambda: a + 4
        q["K"] = max(1, a - b + 1)
    elif op == "divmod":
        row, kind = "divmod.funded", "sized"
        K = max(1, a - b + 1)
        B = b + 1
        R = a + 4
        p = bits(2 * (a + b + 2))
        T = B + K + 8 * p
        g = B + K * (B + 1) + b + R
        c = lambda: 3 + bits(X // Y) + bits(X % Y)
        q["K"] = K
    elif op == "shl" and zero(x):
        row, kind = "shl.zero", "paired"
        R = 1
        p = bits(2 * (R + 2))
        T = 4 * p
        g = 1
        c = lambda: 1
    elif op == "shl":
        row, kind = "shl.natural", "sized"
        R = a + u
        p = bits(2 * (R + 2))
        T = 4 * p
        g = b + R
        c = lambda: a + Y
        if b >= bits(W) + 2: kind = "certified"
    elif op == "shr" and b <= bits(a):
        row, kind = "shr.natural", "sized"
        R = max(1, a - l)
        p = bits(2 * (a + 2))
        T = 4 * p
        g = b + R
        c = lambda: max(1, a - Y)
    elif op == "shr":
        row, kind = "shr.natural", "far"
        R = 1
        p = bits(2 * (a + 2))
        T = 4 * p
        g = 1
        c = lambda: 1
    elif op == "and":
        row, kind = "and.natural", "sized"
        R = min(a, b)
        p = bits(2 * (a + b + 2))
        T = 4 * p
        g = R + 1
        c = lambda: bits(X & Y)
    else:
        row, kind = op + ".natural", "sized"
        R = m
        p = bits(2 * (a + b + 2))
        T = 4 * p
        g = R + 1
        c = lambda: bits(X | Y if op == "or" else X ^ Y)
    q.update(m=m, R=R, p=p, T=T, gamma=g, c=c)
    q["w"] = a + b + R + T + g
    return row, kind, q

def possible(row, far, a, b):
    """S: the constructions that the widths leave possible"""
    m = max(a, b); u = (1 << b) - 1; l = 1 << (b - 1) if b > 1 else 0
    if row == "add.natural": return "set", ([a + 1] if a == b >= 2 else [m, m + 1])
    if row == "sub.natural":
        if a < b: return "interval", [1, 1]
        if a == b: return "interval", [1, max(1, a - 1)]
        if a == b + 1: return "interval", [1, a]
        return "set", [a - 1, a]
    if row == "mul.natural": return "set", ([1, m] if min(a, b) == 1 else [a + b - 1, a + b])
    if row == "divmod.funded": return "interval", ([a + 4, a + 4] if b == 1 else [max(5, a - b + 4), a + 4])
    if row == "shl.natural": return "interval", [a + l, a + u]
    if row == "shr.natural" and far: return "interval", [1, 1]
    if row == "shr.natural": return "interval", [max(1, a - u), max(1, a - l)]
    if row == "and.natural": return ("set", [a]) if a == b else ("interval", [1, min(a, b)])
    if row == "or.natural": return "set", [m]
    if row == "xor.natural": return ("set", [m]) if a != b else ("interval", [1, max(1, a - 1)])

E = {"add": "bits(left+right)", "sub": "bits(max(left-right,0))", "mul": "bits(left*right)", "divmod": "3+bits(quotient)+bits(remainder)",
     "shl": "bits(left<<right)", "shr": "bits(left>>right)", "and": "bits(left&right)", "or": "bits(left|right)", "xor": "bits(left^right)"}

def written(kind, l): return {"kind": "set", "members": sorted(set(l))} if kind == "set" else {"kind": "interval", "lower": l[0], "upper": l[1]}

def size_ranges(op, a, b, c, nx, ny):
    r = lambda pos, first, last, sweep: dict(first=first, last=last, position=pos, reference=nx if pos == 1 else ny, sweep=sweep)
    if op in ("add", "sub"): return [r(1, 0, a - 1, "column"), r(2, 0, b - 1, "column")]
    if op == "mul": return [r(1, 0, a - 1, "column"), r(2, 0, b - 1, "column")]
    if op == "divmod": return [r(1, a - 1, 0, "dividend"), r(2, 0, b - 1, "divisor")]
    if op in ("shl", "shr"): return [r(2, b - 1, 0, "amount")]
    t = min(a, b) if op == "and" else max(a, b)
    return [r(pos, min(t, v) - 1, c - 1, "column") for pos, v in ((1, a), (2, b)) if min(t, v) >= c]

def stage_ranges(op, row, kind, a, b, c, Y, nx, ny):
    r = lambda pos, first, last, sweep: dict(first=first, last=last, position=pos, reference=nx if pos == 1 else ny, sweep=sweep)
    if op in ("add", "sub"): return [r(1, 0, a - 1, "column"), r(2, 0, b - 1, "column")]
    if op == "mul" or row in ("divmod.funded", "shl.zero") or kind == "far": return []
    if row == "divmod.short": return [r(1, a - 1, 0, "remainder-emission")]
    if op == "shl": return [r(1, 0, a - 1, "copy")]
    if op == "shr": return [r(1, Y, a - 1, "copy")] if Y < a else []
    return [r(pos, 0, min(c, v) - 1, "column") for pos, v in ((1, a), (2, b))]

# ---------------------------------------------------------------- the run
class Run:
    def __init__(self, doc, observer):
        d = self.d = doc.d; self.doc, self.observer = doc, observer
        self.W, self.C = d["grant"]["W"], d["grant"]["C"]
        self.initial = [self.W, self.C]
        self.out = []; self.commits = 0; self.paid = [0, 0]; self.latest = [0, 0]; self.visits = {}; self.formed = 0; self.activations = 0
        self.p_args, self.p_prim, self.p_con = [], [], []
        self.sample = None
        self.install()
        cov = {}
        for q, x in doc.defs.items():
            if "rules" in x: cov[q] = "all-variable-head" if any(all(p[0] == "var" for p in r["patterns"]) for r in x["rules"]) else "coverage-unestablished"
        ctx = dict(d["context"])
        ctx.update(admitted_input=self.input.name, choices=doc.counts, entry=doc.entry, grant=d["grant"], offered=d["offered"], selection=d["selection"])
        if doc.zero: ctx["canonical_zero"] = ZERO
        if doc.profile != "a3a-pair": ctx["meaning_manifest"] = dict(head_coverage=cov, possible_effects=["unmatched-call"] if "coverage-unestablished" in cov.values() else [])
        self.start_context = ctx

    # -------------------------------------------------------- names of the pool
    def install(self):
        doc, d = self.doc, self.d
        used = set(); todo = [d["admissions"][d["offered"][0]]]
        todo += d["builtin_pool"]
        todo += [n[1] for x in doc.defs.values() for n in x["sites"].values() if n[0] == "literal"]
        while todo:
            l = todo.pop()
            if l not in used: used.add(l); todo += doc.kids(l)
        self.used = used
        empty = [l for l in used if doc.pool[l] == ["tuple", []]]
        none = [l for l in used if not number(doc.pool[l]) and doc.pool[l][:4] == ["case", "option", 2, 0] and doc.pool[doc.pool[l][4]] == ["tuple", []]]
        self.pool = {}
        self.empty = self.value(empty[0]) if empty else V("tuple", ["builtin", "empty-tuple"])
        self.none = self.value(none[0]) if none else V("case", ["builtin", "none"], slots=(self.empty,), choice="option", count=2, alt=0)
        self.input = self.value(d["admissions"][d["offered"][0]])
        self.standing_zero = V("natural", ZERO, n=0)
    def value(self, l):
        if l in self.pool: return self.pool[l]
        e = self.doc.pool[l]
        if number(e) or e[0] == "natural": n = self.doc.num(e); v = V("natural", ZERO if n == 0 else l, n=n)
        elif e[0] == "tuple": v = V("tuple", l, slots=tuple(self.value(k) for k in e[1]))
        else: v = V("case", l, slots=(self.value(e[4]),), choice=e[1], count=e[2], alt=e[3])
        self.pool[l] = v
        return v

    # -------------------------------------------------------- lines
    def line(self, o):
        o["batch"], o["start"], o["observer"] = self.d["batch"], self.d["start"], self.observer
        self.out.append(dump(o))
    def place(self, d, s): return dict(definition=d, occurrence=s, site=d + "." + s)
    def structure(self, d, s, act, transition, **more):
        self.line(dict(self.place(d, s), activation=act, available=[self.W, self.C], committed_prefix=self.commits, kind="private-structure", start_context=self.start_context, transition=transition, **more))
    def header(self, v):
        if v.kind == "natural": return dict(kind="natural")
        if v.kind == "tuple": return dict(kind="tuple", arity=len(v.slots))
        return dict(kind="case", choice=v.choice, count=v.count, alternative=v.alt)

    # -------------------------------------------------------- one event
    def event(self, d, s, act, name, source, quote):
        """quote() gives the kind of row, w, c, the members of the Quote, and stage(), which gives the Stage and the value"""
        at = self.place(d, s)
        visit = self.visits[d, s] = self.visits.get((d, s), 0) + 1
        W, C = before = [self.W, self.C]
        prefix = self.commits
        sc = self.doc.sched; after = sc[3] if sc and sc[:3] == (d, s, visit) else None
        o = dict(at, activation=act, attempted_debit=None, balances_before=before, committed_prefix_before=prefix, debit_attempted=False, deficits=[0, 0], event=name, event_debit=[0, 0],
                 held_account=[], holds_consumed=[], holds_reached=[], holds_released=[], initial=self.initial, kind="private-event", outstanding=[0, 0], pending_arguments=self.p_args,
                 request_prefix=[], source=source, start_context=self.start_context, trail_prefix=[], visit=visit)
        if self.p_con: o["pending_construction"] = self.p_con
        if self.p_prim: o["pending_primitives"] = self.p_prim
        frags = o["fragments"] = []
        prim = name in PRIMS
        stop = refusal = None
        def interrupted(stage, outstanding):
            return dict(at, after=after, cause=sc[4], committed_pair=list(self.paid), committed_prefix=self.commits, outstanding_at_stop=outstanding, phase="HostStop", visit=visit, **({} if stage is None else dict(scheduled_stage=stage)))
        def finish():
            o.update(committed_pair=list(self.paid), committed_prefix_after=self.commits, latest_debit=self.latest, settled=[self.W, self.C])
            self.line(o)
            if stop: raise Stop(stop, dict(cause=stop["cause"]) if "cause" in stop else dict(axis=stop["axis"]))
        if after == "before-quote":
            o.update(deficits=None, requested=None, phase="HostStop", pending_loops=[], pending_primitives=self.p_prim)
            stop = interrupted(None, [0, 0]); o["terminal"] = dict(stop=stop)
            finish()
        kind, row, w, c, q, more = quote(W, C)
        sized = kind in ("sized", "far", "certified")
        frags.append(dict(q, phase="Quote", requested=[None, None] if kind == "certified" else [w, None] if sized else [w, c]))
        def refuse(axis, phase): return dict(at, axis=axis, limiting_scope="serial-root", phase=phase, visit=visit)
        def unreached(route="unreached"):
            if prim: o["primitive"] = dict(position_check="unreached", result_source="unreached", route=route)
        failed = kind == "certified" or w > W
        if sized:
            if failed:
                ev, exact_s, exact_d = more["evidence"](W, C)
                frags.append(dict(ev, affordable=False, phase="WorkCheck", size_pass="unreached"))
                o["requested"] = [None, None] if kind == "certified" else [w, exact_s]
                o["deficits"] = [None if kind == "certified" else w - W, exact_d]
                stop = refuse("work", "WorkCheck")
            else:
                c = c()
                frags.append(dict(affordable=True, phase="WorkCheck"))
                frags.append(dict(pair=[w, 0], phase="WorkHold", unreserved=[W - w, C]))
                o["holds_reached"].append([w, 0])
                o["requested"] = [w, c]
                if kind == "sized": frags.append(dict(more["size"](c), phase="SizePass", construction=c))
                if c > C:
                    frags.append(dict(affordable=False, deficit=c - C, phase="ConstructionCheck"))
                    frags.append(dict(pair=[w, 0], phase="Release"))
                    o["holds_released"] = [[w, 0]]
                    o["deficits"] = [0, c - C]
                    stop = refuse("construction", "ConstructionCheck")
        elif kind == "paired":
            o["requested"] = [w, c]
            frags.append(dict(construction_affordable=c <= C, phase="PairCheck", work_affordable=w <= W))
            if w > W or c > C:
                o["deficits"] = [max(0, w - W), max(0, c - C)]
                stop = refuse("work" if w > W else "construction", "PairCheck")
        else:
            o["requested"] = [w, 0]
            frags.append(dict(affordable=w <= W, phase="WorkCheck"))
            if w > W:
                o["deficits"] = [w - W, 0]
                stop = refuse("work", "WorkCheck")
        if stop:
            o["phase"] = stop["phase"]; o["terminal"] = dict(stop=stop); unreached(); finish()
        o["holds_reached"].append([w, c])
        frags.append(dict(pair=[w, c], phase="FullHold", unreserved=[W - w, C - c], **(dict(replaces=[w, 0]) if sized else {})))
        if after == "hold":
            frags.append(dict(after="hold", cause=sc[4], outstanding=[w, c], phase="HostStop"))
            frags.append(dict(pair=[w, c], phase="Release"))
            o["holds_released"] = [[w, c]]
            stop = interrupted("after_full_hold", [w, c])
            o["phase"] = "HostStop"; o["terminal"] = dict(stop=stop)
            unreached("natural-" + name if row in ("add.natural", "sub.natural") else "unreached")
            finish()
        if "position" in more: frags.append(dict(more["position"], phase="PositionCheck"))
        self.commits += 1
        pay = dict(at, activation=1 if act is None else act, commit_ordinal=self.commits, visit=visit)
        stage, v, route = more["stage"](c)
        frags.append(dict(stage, phase="Stage"))
        frags.append(dict(debit=[w, c], paid_event=pay, phase="Commit", publication=stage))
        self.W, self.C = W - w, C - c
        self.paid = [self.paid[0] + w, self.paid[1] + c]; self.latest = [w, c]
        o.update(attempted_debit=[w, c], debit_attempted=True, event_debit=[w, c], holds_consumed=[[w, c]], phase="Commit", terminal=dict(commit=pay))
        if prim:
            o["primitive"] = dict(position_check="unreached", result_source=dict(kind=route[1], reference=v.name), route=route[0])
            if row == "compare": del o["primitive"]["position_check"]
        if self.sample is None and self.d["selection"] == [d, s, visit]: self.sample = ([w, c], [self.W, self.C])
        if after == "commit":
            stop = interrupted("after_commit", [0, 0]); o["terminal"]["stop"] = stop
        finish()
        return v, pay

    def name(self):
        self.formed += 1
        return ["formed", self.formed]
    def simple(self, stage, v=None): return lambda W, C: ("work", "", 1, 0, {}, dict(stage=lambda c: (stage(), v, None)))

    # -------------------------------------------------------- results are (value, payment, origin); origin only for a bare none
    def operand(self, r, pos, d, child):
        o = dict(position=pos, reference=r[0].name, site=self.place(d, child))
        if r[2]: o["origin"] = r[2]
        else: o["paid_event"] = r[1]
        return o
    def ready(self, r, pos):
        o = dict(position=pos, reference=r[0].name, paid_event=r[1])
        if r[2]: o["origin"] = r[2]
        return o
    def children(self, d, s, env, act, kids, stack, more, reads=False):
        """evaluates the operands with a frame open"""
        f = dict(self.place(d, s), activation=act, completed=[], **more)
        if reads: f["contribution_reads"] = []
        stack.append(f); got = []
        for i, k in enumerate(kids, 1):
            f["child"], f["position"] = k, i
            r = self.eval(d, k, env, act); got.append(r)
            if stack is self.p_args:
                a = dict(position=i, reference=r[0].name)
                if r[2]: a["origin"] = r[2]
                else: a["paid_event"] = r[1]
                f["completed"].append(a)
            else: f["completed"].append(self.operand(r, i, d, k))
            if reads: f["contribution_reads"].append(dict(access="argument-contribution", contribution=h(r[0]), phase="OperandObtained", position=i, reference=r[0].name))
        stack.pop()
        return got, f

    def eval(self, d, s, env, act):
        over = None                                                      # the payment of the call that this evaluation is inside of
        while True:
            n = self.doc.defs[d]["sites"][s]; k = n[0]
            if k == "let":
                r = self.eval(d, n[1], env, act)
                b = dict(activation=act, binder=d + "." + s, bound_at_prefix=self.commits, let_site=self.place(d, s), reference=r[0].name)
                if r[2]: b["initializer_origin"] = r[2]
                else: b["initializer_paid_event"] = r[1]
                self.structure(d, s, act, "let-extension", **{m: x for m, x in b.items() if m != "activation"})
                env["l", d, s] = (r[0], b); s = n[2]; continue
            if k == "case_of":
                r = self.analysis(d, s, env, act, n)
                if r[0] is None: s = r[1]; continue
                break
            if k == "call":
                v, pay, target, args, act2 = self.call(d, s, env, act, n)
                over = over or pay
                d, s, env, act = target, v, args, act2; continue
            if k == "literal":
                v = self.value(n[1])
                r = self.event(d, s, act, "literal", dict(literal=n[1], reference=v.name), self.simple(lambda: dict(reference=v.name), v)) + (None,); break
            if k == "local":
                v, src = env[self.doc.binders[d, s]]
                r = self.event(d, s, act, "local", src, self.simple(lambda: dict(reference=v.name), v)) + (None,); break
            r = getattr(self, "do_" + k)(d, s, env, act, n) + (None,); break
        return (r[0], over, None) if over else r

    def analysis(self, d, s, env, act, n):
        key = ("analysis", d, s); visit = self.visits[key] = self.visits.get(key, 0) + 1
        choice = [n[2], self.doc.counts[n[2]]]; site = self.place(d, n[1])
        four = dict(choice=choice, subject_prefix_before=self.commits, subject_site=site, visit=visit)
        self.structure(d, s, act, "analysis-enter", **four)
        try: v, pay, org = self.eval(d, n[1], env, act)
        except Stop as e:
            self.structure(d, s, act, "analysis-subject-cut", stop=e.stop, **four); raise
        origin = org or pay
        acc = [dict(access="subject-header", phase="AnalysisSelection", reference=v.name)]
        body = None
        if v.kind == "case" and [v.choice, v.count] == choice:
            i = next((i for i, b in enumerate(n[3]) if b[0] == v.alt), None)
            if i is None: body = n[4]; sel = dict(kind="else", body=self.place(d, body))
            else:
                body = n[3][i][1]; p = v.slots[0]
                acc.append(dict(access="payload-reference", obtained_reference=p.name, phase="AnalysisSelection", reference=v.name))
                b = dict(activation=act, analysis_site=self.place(d, s), analysis_visit=visit, binder=f"{d}.{s}.b{i}", bound_at_prefix=self.commits, branch_position=i, reference=p.name, subject_origin=origin, subject_reference=v.name)
                env["b", d, s, i] = (p, b)
                sel = dict(kind="branch", body=self.place(d, body), binding=b, position=i)
        else: sel = dict(kind="Q-CaseNone", reference=self.none.name)
        self.structure(d, s, act, "analysis-select", accesses=acc, selection=sel, subject_header=self.header(v), subject_origin=origin, subject_reference=v.name, **four)
        if body is not None: return None, body
        return self.none, pay, dict(self.place(d, s), activation=act, origin="Q-CaseNone", visit=visit)

    def call(self, d, s, env, act, n):
        f = n[1]; x = self.doc.defs[f]; formals = [f + "." + q for q in x["parameters"]]
        got, _ = self.children(d, s, env, act, n[2], self.p_args, dict(target=f))
        ready = [self.ready(r, i) for i, r in enumerate(got, 1)]
        new = self.activations + 1
        bind = lambda: [dict(binder=b, bound_by_commit=self.commits, reference=r[0].name) for b, r in zip(formals, got)]
        def quote(W, C): return "work", "", 1, 0, dict(prepayment=ready), dict(stage=lambda c: (dict(activation=new, bindings=bind(), definition=f), None, None))
        ruled = "rules" in x
        def selection(**more): self.structure(d, s, act, "rule-selection", ready_arguments=ready, target=f, visit=self.visits[d, s], **more)
        try: _, pay = self.event(d, s, act, "call", dict(child_sites=n[2], formals=formals, target=f), quote)
        except Stop as e:
            if ruled and "axis" in e.stop: selection(phase="WorkCheck", selection="unreached")
            raise
        self.activations = new
        if not ruled: return x["root"], pay, f, {("p", f, q): (r[0], dict(binder=b, bound_by_commit=pay["commit_ordinal"], reference=r[0].name)) for q, b, r in zip(x["parameters"], formals, got)}, new
        rejected = []
        for i, rule in enumerate(x["rules"]):
            acc, rows, vals, bad = [], [], [], None
            for pos, (pat, r) in enumerate(zip(rule["patterns"], got), 1):
                v, depth = r[0], 0
                look = lambda access, **m: acc.append(dict(access=access, parameter_position=pos, payload_depth=depth, phase="RuleSelection", reference=v.name, **m))
                while True:
                    if pat[0] == "var":
                        row = dict(activation=new, argument_paid_event=r[1], argument_reference=r[0].name, binder=f"{f}.r{i}.{pat[1]}", bound_at_prefix=self.commits, parameter_position=pos, payload_depth=depth, reference=v.name, rule=i)
                        if r[2]: row["argument_origin"] = r[2]
                        rows.append(row); vals.append((("r", f, i, pat[1]), v, row)); break
                    look("pattern-header", header=self.header(v))
                    if v.kind != "case": bad = dict(payload_depth=depth, reason="non-case"); break
                    want, seen = [pat[1], self.doc.counts[pat[1]], pat[2]], [v.choice, v.count, v.alt]
                    if want != seen: bad = dict(expected=want, observed=seen, payload_depth=depth, reason="different-tag"); break
                    look("pattern-payload-reference", obtained_reference=v.slots[0].name)
                    v = v.slots[0]; depth += 1
                    if pat[3]: pat = pat[3][0]; continue
                    look("empty-payload-header", header=self.header(v))
                    if v.kind != "tuple" or v.slots: bad = dict(payload_depth=depth, reason="non-empty-payload")
                    break
                if bad: break
            if bad: rejected.append(dict(accesses=acc, discarded_bindings=rows, failing_position=pos, failure=bad, rule=i)); continue
            selection(phase="RuleSelection", selection="matched", call_commit_ordinal=self.commits, callee_activation=new, rejected=rejected, selected=dict(accesses=acc, body=self.place(f, rule["body"]), rule=i, substitution=rows))
            return rule["body"], pay, f, {b: (v, row) for b, v, row in vals}, new
        selection(phase="RuleSelection", selection="unmatched", call_commit_ordinal=self.commits, callee_activation=new, rejected=rejected, failure=dict(argument_references=[r[0].name for r in got], definition=f, held=[]))
        raise Unmatched(f, [r[0] for r in got])

    def do_tuple(self, d, s, env, act, n):
        got, f = self.children(d, s, env, act, n[1], self.p_con, dict(event="tuple"), True)
        return self.form(d, s, act, "tuple", got, f, {}, lambda name: V("tuple", name, slots=tuple(r[0] for r in got)))
    def do_case(self, d, s, env, act, n):
        got, f = self.children(d, s, env, act, [n[3]], self.p_con, dict(event="case"), True); count = self.doc.counts[n[1]]
        return self.form(d, s, act, "case", got, f, dict(choice=n[1], count=count, alternative=n[2]), lambda name: V("case", name, slots=(got[0][0],), choice=n[1], count=count, alt=n[2]))
    def form(self, d, s, act, name, got, f, src, make):
        j = len(got)
        def stage(c):
            v = make(self.name())
            return dict(header=self.header(v), reference=v.name, slots=[x.name for x in v.slots]), v, None
        def quote(W, C):
            w = sum(h(r[0]) for r in got) + j + 1
            return "paired", "", w, j + 1, dict(arity=j, contribution_reads=f["contribution_reads"]), dict(stage=stage)
        return self.event(d, s, act, name, dict(src, operands=f["completed"]), quote)

    def heads(self, vals, arity=False):
        out = []
        for i, v in enumerate(vals, 1):
            o = dict(access="operand-header", contribution=h(v), kind=v.kind, phase="Quote", position=i, reference=v.name)
            if v.kind == "natural": o["width"] = v.w
            if arity and v.kind == "tuple": o["arity"] = len(v.slots)
            out.append(o)
        return out
    def hand(self, route, v, kind="admitted-none", acc=()): return dict(accesses=list(acc), reference=v.name, result_source=dict(kind=kind, reference=v.name), route=route), v, None

    def do_length(self, d, s, env, act, n):
        got, f = self.children(d, s, env, act, [n[1]], self.p_prim, dict(event="length")); t = got[0][0]
        def stage(c):
            v = V("natural", self.name(), n=len(t.slots))
            return dict(accesses=[], arity=v.n, reference=v.name, result_source=dict(kind="arity", reference=v.name), route="tuple", width=v.w), v, None
        def quote(W, C):
            q = dict(operand_headers=self.heads([t], True))
            if t.kind == "tuple": b = bits(len(t.slots)); return "paired", "", 1 + b, b, q, dict(stage=stage)
            return "work", "", h(t) + 1, 0, q, dict(stage=lambda c: self.hand("wrong-kind", self.none))
        return self.event(d, s, act, "length", dict(operands=f["completed"]), quote)

    def do_get(self, d, s, env, act, n):
        got, f = self.children(d, s, env, act, n[1:3], self.p_prim, dict(event="get")); t, i = got[0][0], got[1][0]
        def quote(W, C):
            q = dict(operand_headers=self.heads([t, i]))
            if t.kind != "tuple" or i.kind != "natural": return "work", "", h(t) + h(i) + 1, 0, q, dict(stage=lambda c: self.hand("wrong-kind", self.none))
            j = len(t.slots); inside = i.n < j
            acc = [dict(access="index-value", phase="PositionCheck", position=2, reference=i.name, value=i.n)] if j >= 1 and i.w <= bits(j) else []
            pos = dict(accesses=acc, arity=j, in_range=inside, index=i.name, tuple=t.name)
            def stage(c):
                if not inside: return self.hand("out-of-range", self.none)
                v = t.slots[i.n]
                return self.hand("in-range", v, "field-slot", [dict(access="field-slot", index=i.n, obtained_reference=v.name, phase="Stage", position=1, reference=t.name)])
            return "work", "", 1 + i.w + 1, 0, q, dict(position=pos, stage=stage)
        return self.event(d, s, act, "get", dict(operands=f["completed"]), quote)

    def do_prim(self, d, s, env, act, n):
        op = n[1]
        got, f = self.children(d, s, env, act, n[2], self.p_prim, dict(event=op)); x, y = got[0][0], got[1][0]
        return self.event(d, s, act, op, dict(operands=f["completed"]), lambda W, C: self.arithmetic(d, s, op, x, y, W, C))

    def arithmetic(self, d, s, op, x, y, W, C):
        row, kind, p = price(op, x, y, W)
        q = dict(operand_headers=self.heads([x, y])); old = op in ("add", "sub", "compare"); w = p["w"]
        member = {"add": "natural_add_price", "sub": "natural_sub_price", "compare": "b8_price"}.get(op, "e4_price")
        if row.endswith("wrong-kind"):
            route = "wrong-kind" if old else row
            q[{"add": "wrong_kind_add_price", "sub": "wrong_kind_sub_price"}.get(op, member)] = dict(R=0, T=0, alpha=h(x) + h(y), contributions=[h(x), h(y)], gamma=1, route=route)
            return "work", row, w, 0, q, dict(stage=lambda c: (dict(construction=0, reference=self.none.name), self.none, (route, "admitted-none")))
        a, b = p["a"], p["b"]; g = p["gamma"]
        if op in ("add", "sub"): q[member] = dict(R=p["R"], T=p["T"], left_width=a, right_width=b, m=p["m"], p=p["p"], work=w)
        elif op == "compare": q[member] = dict(R=3, T=p["T"], a=a, b=b, alpha=a + b, gamma=g, m=p["m"], p=p["p"], route="natural-compare")
        else:
            e = q[member] = dict(a=a, b=b, alpha=a + b, route=row)
            if kind != "certified": e.update(R=p["R"], T=p["T"], gamma=g, p=p["p"])
            if "K" in p: e["K"] = p["K"]
            if op == "divmod": e["divisor_classification"] = dict(classification="zero" if row == "divmod.zero" else "positive", method="validated-width" if b >= 2 else "zero-mark", reference=y.name)
        if kind == "far": q["header_size"] = dict(basis="headers", construction=1, size_pass="unreached")
        c = p["c"] if kind in ("sized", "far", "certified") else p["c"]()
        visit = self.visits[d, s]; far = kind == "far"
        def evidence(W, C):
            sym = dict(self.place(d, s), C=C, expression="max(0," + E[op] + "-C)", operands=[x.name, y.name], price_row=op if old else row, profile=self.doc.profile, visit=visit)
            kd, S = possible(row, far, a, b)
            D = [max(0, z - C) for z in S]
            cls = "sufficient" if max(D) == 0 else "short" if min(D) > 0 else "undetermined"
            exact_s = S[0] if S[0] == S[-1] else None
            exact_d = D[0] if D[0] == D[-1] else None
            sw, dw = written(kd, S), written(kd, D); least = min(D)
            more = {}
            if kind == "certified":
                ends = [dict(minus=0, plus=a, power=b - 1), dict(minus=1, plus=a, power=b)]
                sw = written("interval", ends)
                dw = written("interval", [0 if z == 0 else dict(t, minus=t["minus"] + C) for z, t in zip(D, ends)])
                least = dw["lower"]
                symw = dict(self.place(d, s), W=W, expression="a+b+R+T+gamma-W", operands=[x.name, y.name], price_row="shl.natural", profile=self.doc.profile, visit=visit)
                more["work_certificate"] = dict(available=W, power=b - 1, row="shl.natural", symbolic_deficit=symw, width=b)
            more["width_evidence"] = dict(classification=cls, deficit_image=dw, exact_deficit=exact_d, exact_width=exact_s, minimum=least, possible_widths=sw, symbolic_deficit=sym)
            return more, exact_s, exact_d
        def size(c):
            o = dict(digit_ranges=size_ranges(op, a, b, c, x.name, y.name))
            if op == "divmod": o["widths"] = dict(quotient=bits(x.n // y.n), remainder=bits(x.n % y.n))
            return o
        def number_(v): return dict(binary_digits=format(v.n, "b"), natural=v.n, reference=v.name, width=v.w)
        def stage(c):
            if op == "compare":
                alt = 0 if x.n < y.n else 1 if x.n == y.n else 2
                v = V("case", self.name(), slots=(self.empty,), choice="order", count=3, alt=alt)
                if a != b: wit = dict(digit_ranges=[], method="width", widths=[a, b])
                else:
                    first = (x.n ^ y.n).bit_length() - 1 if x.n != y.n else None
                    wit = dict(digit_ranges=[dict(first=a - 1, last=first or 0, position=i, reference=z.name, sweep="compare") for i, z in ((1, x), (2, y))], first_difference=first, method="digits")
                return dict(construction=2, header=self.header(v), order_witness=wit, payload_source=dict(kind="admitted-empty-tuple", reference=self.empty.name), reference=v.name, slots=[self.empty.name]), v, ("natural-compare", "order-case")
            if row == "divmod.zero":
                v = V("tuple", self.name(), slots=(self.standing_zero, x))
                return dict(construction=3, header=self.header(v), reference=v.name, slot_origins=[dict(reference=ZERO, source="descriptor-canonical-zero"), dict(reference=x.name, source="obtained-dividend")], slots=[ZERO, x.name]), v, (row, "formed-tuple")
            ranges = stage_ranges(op, row, kind, a, b, c, y.n, x.name, y.name)
            if op == "divmod":
                quo = V("natural", self.name(), n=x.n // y.n)
                rem = V("natural", self.name(), n=x.n % y.n)
                v = V("tuple", self.name(), slots=(quo, rem))
                return dict(construction=c, digit_ranges=ranges, header=self.header(v), natural_stages=[dict(number_(quo), role="quotient"), dict(number_(rem), role="remainder")], reference=v.name, slots=[quo.name, rem.name], widths=dict(quotient=quo.w, remainder=rem.w)), v, (row, "formed-tuple")
            v = V("natural", self.name(), n=self.result(op, x.n, y.n))
            what = {"add": "constructed-sum", "sub": "constructed-difference", "mul": "constructed-product", "shl": "constructed-shift", "shr": "constructed-shift"}.get(op, "constructed-bits")
            return dict(number_(v), digit_ranges=ranges), v, ("natural-" + op if old else row, what)
        return ("paired" if kind == "paired" else kind), row, w, c, q, dict(stage=stage, size=size, evidence=evidence)

    @staticmethod
    def result(op, x, y):
        if op == "add": return x + y
        if op == "sub": return max(x - y, 0)
        if op == "mul": return x * y
        if op == "shl": return x << y if x else 0
        if op == "shr": return x >> y
        if op == "and": return x & y
        if op == "or": return x | y
        return x ^ y

    # -------------------------------------------------------- the end
    def shown(self, v):
        if v.shown is None:
            if v.kind == "natural": v.shown = str(v.n)
            elif v.kind == "tuple": v.shown = "⟨" + ",".join(self.shown(x) for x in v.slots) + "⟩"
            else: v.shown = f"{v.choice}.{v.alt}({self.shown(v.slots[0])})"
        return v.shown
    def result_text(self, v): return v.n if v.kind == "natural" else self.shown(v)
    def accesses(self, v, more, out):
        o = lambda access, **m: out.append(dict(access=access, observer=self.observer, phase="Projection", reference=v.name, **m, **more))
        if v.kind == "natural": o("natural-payload"); return
        o("construction-header")
        for i, x in enumerate(v.slots, 1):
            o("construction-slot", obtained_reference=x.name, position=i)
            self.accesses(x, more, out)

    def go(self):
        e = self.doc.entry; x = self.doc.defs[e]; p = x["parameters"][0]; b = e + "." + p; v = self.input; acc = []
        stage = lambda: dict(activation=1, bindings=[dict(binder=b, bound_by_commit=1, reference=v.name)], definition=e)
        try:
            self.event(e, "entry", None, "entry", dict(binder=b, handle=self.d["offered"][0], reference=v.name), self.simple(stage, v))
            self.activations = 1
            r = self.eval(e, x["root"], {("p", e, p): (v, dict(binder=b, bound_by_commit=1, reference=v.name))}, 1)[0]
            end = dict(result=self.result_text(r)); self.accesses(r, {}, acc)
        except Stop as s: end = dict(stop=s.public)
        except Unmatched as f:
            end = dict(failure=dict(held=[], payload=dict(arguments=[self.result_text(a) for a in f.args_], definition=f.target)))
            for i, a in enumerate(f.args_, 1): self.accesses(a, dict(failure_argument=i), acc)
        end.update(later_readable_state={}, public_actions=[])
        if self.observer == "linked-exact": end["selected_debit"], end["available"] = self.sample or ([0, 0], [self.W, self.C])
        self.line(dict(kind="public-projection", private_projection_accesses=acc, projection=end))
        return self.out

def record(raw, observer):
    """exit and text"""
    try:
        doc = Document(raw)
        g = doc.grounds(observer)
        need(len(g) <= 1, f"{len(g)} grounds")
        if g:
            r = dict(g[0], phase="pre-entry", subject=dict(kind="program", program=doc.d["context"]["program"]))
            return 0, dump(dict(batch=doc.d["batch"], start=doc.d["start"], observer=observer, kind="pre-entry", report=r)) + "\n"
        doc.screen()
    except Refused as e: return 2, "refused: " + str(e)
    return 0, "".join(l + "\n" for l in Run(doc, observer).go())

if __name__ == "__main__":
    code, t = record(sys.stdin.buffer.read(), sys.argv[1])
    if code: print(t, file=sys.stderr)
    else: sys.stdout.buffer.write(t.encode("utf-8"))
    sys.exit(code)
