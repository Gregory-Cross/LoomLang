"""The record of a start of a4-pair, written from the page alone (EDITION.md, MEMBERS.md, DIVISION-PRICE.md of
dot/0430 with PAGE.patch, and E3's EDITION.md where the page points there). It shares no code with an evaluator.

    python3 writer.py STARTS.jsonl OBSERVER NAME     prints one record
    write(document text, observer, choices) -> (exit, record text, facts)

The member "variant" of the choices says which page is followed: "draft", "c1" (a division that subtracts or adds, without going
back), "c2" (the size pass of a product and of a division keeps the digits) or "c12" (both). null or no such member: the
environment variable LOOM_VARIANT, else "draft".

What the owner hasn't decided is read from choices.json and used in the three places marked UNDECIDED.
facts: one row for each priced event, for show.py. A document for which this writer has no rule raises Silent."""
import json, sys, os
sys.setrecursionlimit(100000)
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
CHOICES = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "choices.json")))
OLD, SEVEN = ("add", "sub", "compare"), ("mul", "divmod", "shl", "shr", "and", "or", "xor")
ZERO, NONE, EMPTY = ["canonical", "natural-zero"], ["builtin", "none"], ["builtin", "empty-tuple"]
TOP = {"admissions", "batch", "builtin_pool", "context", "declarations", "grant", "offered", "pool", "program", "selection", "start"}
BUILTIN = {"option": 2, "order": 3, "truth": 2}

class Refused(Exception): "a document error, or the screen before entry: exit 2 and no line"
class Silent(Exception): "this writer has no rule for the document"
class Stop(Exception): pass
class Unmatched(Exception): pass

def bits(n): return max(1, n.bit_length())
def dump(o): return json.dumps(o, ensure_ascii=False, sort_keys=True, separators=(",", ":"))

VARIANTS = {"draft": (False, False), "c1": (True, False), "c2": (False, True), "c12": (True, True)}   # signed division, kept digits
def variant(choices): return VARIANTS[choices.get("variant") or os.environ.get("LOOM_VARIANT") or "draft"]

# ---- UNDECIDED 1: the steps of and, or, xor (table E4-b, column gamma)
STEPS = {"R+1": lambda R, m: R + 1, "2(m+1)": lambda R, m: 2 * (m + 1)}

class Val:
    def __init__(s, kind, name, n=0, slots=(), tag=None): s.kind, s.name, s.n, s.slots, s.tag = kind, name, n, list(slots), tag
    def h(s): return bits(s.n) if s.kind == "natural" else 1
    def header(s):
        if s.kind == "natural": return {"kind": "natural"}
        if s.kind == "tuple": return {"kind": "tuple", "arity": len(s.slots)}
        return {"kind": "case", "choice": s.tag[0], "count": s.tag[1], "alternative": s.tag[2]}
    def text(s):
        if s.kind == "natural": return str(s.n)
        if s.kind == "tuple": return "⟨" + ",".join(v.text() for v in s.slots) + "⟩"
        return f"{s.tag[0]}.{s.tag[2]}({s.slots[0].text()})"
    def shown(s): return s.n if s.kind == "natural" else s.text()

# ---- sets of widths, as the page writes them
def aset(*m): return {"kind": "set", "members": sorted(set(m))}
def ival(l, u): return {"kind": "interval", "lower": l, "upper": u}
def ends(s): return (s["members"][0], s["members"][-1]) if s["kind"] == "set" else (s.get("point", s["lower"]), s["upper"])
def image(s, C):
    f = lambda v: max(0, v - C)
    if s["kind"] == "set": return aset(*map(f, s["members"]))
    if s["kind"] == "interval": return ival(f(s["lower"]), f(s["upper"]))
    q, l, u = f(s["point"]), f(s["lower"]), f(s["upper"])
    return ival(0, u) if q == l == 0 else {"kind": "point-interval", "point": q, "lower": l, "upper": u}
def power_image(e, C):                      # 0 if 2^power + plus <= minus + C
    top = e["minus"] + C - e["plus"]
    return 0 if top > 0 and e["power"] < bits(top) and 2 ** e["power"] <= top else dict(e, minus=e["minus"] + C)

def shift_ends(b): return (0 if b == 1 else 2 ** (b - 1)), 2 ** b - 1     # least and greatest amount of width b

def widths(row, a, b):
    m = max(a, b)
    if row == "add.natural": return aset(a + 1) if a == b >= 2 else aset(m, m + 1)
    if row == "sub.natural":
        return ival(1, 1) if a < b else ival(1, max(1, a - 1)) if a == b else ival(1, a) if a == b + 1 else aset(a - 1, a)
    if row == "mul.natural": return aset(1, m) if min(a, b) == 1 else aset(a + b - 1, a + b)
    if row == "divmod.funded": return ival(a + 4, a + 4) if b == 1 else ival(max(5, a - b + 4), a + 4)
    if row == "shl.natural":
        L, U = shift_ends(b)
        if a >= 2: return ival(a + L, a + U)
        return ival(1, 2) if b == 1 else {"kind": "point-interval", "point": 1, "lower": 1 + L, "upper": 1 + U}
    if row == "shr.natural":
        if b > bits(a): return ival(1, 1)
        L, U = shift_ends(b); return ival(max(1, a - U), max(1, a - L))
    if row == "and.natural": return aset(a) if a == b else ival(1, min(a, b))
    if row == "or.natural": return aset(m)
    if row == "xor.natural": return aset(m) if a != b else ival(1, max(1, a - 1))

EXPR = {"add": "bits(left+right)", "sub": "bits(max(left-right,0))", "mul": "bits(left*right)",
        "divmod": "3+bits(quotient)+bits(remainder)", "shl": "bits(left<<right)", "shr": "bits(left>>right)",
        "and": "bits(left&right)", "or": "bits(left|right)", "xor": "bits(left^right)"}

class Row:
    """One priced event: shape is work, pair or sized."""
    def __init__(s, name, shape, w, c, quote=None, stage=None, **k):
        s.name, s.shape, s.w, s.c, s.quote, s.stage = name, shape, w, c, quote or {}, stage
        s.size = s.widths = s.check = s.primitive = None; s.far = False; s.shown = [w, None] if shape == "sized" else [w, c]
        s.__dict__.update(k)

class Run:
    def __init__(s, doc, observer, choices):
        s.d, s.obs, s.ch, s.lines, s.facts = doc, observer, choices, [], []
        s.signed, s.kept = variant(choices)
        s.ctx, s.prog = doc["context"], doc["program"]
        s.defs = s.prog["definitions"]
        s.commits = s.formed = s.acts = 0; s.spent = [0, 0]; s.last = [0, 0]; s.sample = None
        s.visits, s.avisits, s.open = {}, {}, []
        s.parg, s.pprim, s.pcon = [], [], []
        s.choicemap = dict(BUILTIN)
        if isinstance(doc.get("declarations"), dict): doc["declarations"] = list(doc["declarations"].items())     # a map says the same
        if set(doc) != TOP: raise Refused("members of the document")
        for n, c in doc["declarations"]: s.choicemap[n] = c

    # ---- the pool
    def pool(s):
        P, s.vals = s.d["pool"], {}
        def value(l, seen=()):
            if l in s.vals: return s.vals[l]
            if l not in P or l in seen: raise Refused("pool label " + str(l))
            v = P[l]
            if isinstance(v, bool): raise Refused("pool")
            if isinstance(v, int): r = Val("natural", ZERO if v == 0 else l, v)
            elif v[0] == "natural":
                if len(v[2]) != v[1] or v[1] < 1 or set(v[2]) - {"0", "1"} or (v[1] > 1 and v[2][-1] != "1"): raise Refused("digits")
                n = int(v[2][::-1], 2); r = Val("natural", ZERO if n == 0 else l, n)
            elif v[0] == "tuple": r = Val("tuple", l, slots=[value(k, (*seen, l)) for k in v[1]])
            elif v[0] == "case": r = Val("case", l, slots=[value(v[4], (*seen, l))], tag=(v[1], v[2], v[3]))
            else: raise Refused("pool form")
            s.vals[l] = r; return r
        for l in P: value(l)
        texts = [(v.kind, v.text(), json.dumps([x.tag for x in s.walk(v)])) for v in s.vals.values()]
        if len(set(texts)) != len(texts): raise Refused("two equal values in the pool")
        s.zero = any(v.kind == "natural" and v.n == 0 for v in s.vals.values())
        roots = [s.d["admissions"][h] for h in s.d["offered"] if h in s.d["admissions"]] + list(s.d["builtin_pool"])
        roots += [x[1] for f in s.defs.values() for x in f["sites"].values() if x[0] == "literal"]
        used = [x for r in roots for x in s.walk(value(r))]
        find = lambda t: next((v for v in used if t(v)), None)
        s.empty = find(lambda v: v.kind == "tuple" and not v.slots) or Val("tuple", EMPTY)
        s.none = find(lambda v: v.kind == "case" and v.tag == ("option", 2, 0) and v.slots[0].kind == "tuple" and not v.slots[0].slots) \
            or Val("case", NONE, slots=[s.empty], tag=("option", 2, 0))
        s.zeroval = Val("natural", ZERO, 0)
    def walk(s, v):
        yield v
        for x in v.slots: yield from s.walk(x)

    # ---- before entry
    def document(s):
        d, c = s.d, s.ctx
        if set(c) != {"admission", "admission_map", "build", "descriptors", "export", "program", "schedule", "scope"}: raise Refused("context")
        if c["export"] != "b" or c["scope"] != "serial-root" or set(d["grant"]) - {"W", "C"}: raise Refused("context")
        q = c["descriptors"]
        if q["profile"] != "a4-pair" or q["canonical"] != "K0" or q["hash"] != "H0": raise Refused("descriptors")
        if set(s.prog) != {"entry", "definitions"} or any(l not in d["pool"] for l in d["admissions"].values()): raise Refused("program or admissions")
        if s.prog["entry"] not in s.defs or "root" not in s.defs[s.prog["entry"]]: raise Refused("entry")
        if len(d["offered"]) != 1 or len(d["selection"]) != 3: raise Refused("offered or selection")
        if any(set(n) & set(".(),⟨⟩") for n, _ in d["declarations"]): raise Refused("a mark in the name of a choice")
        for name, f in s.defs.items():
            if set(f) not in ({"parameters", "sites", "root"}, {"parameters", "sites", "rules"}): raise Refused("members of a definition")
            q = f["parameters"]
            if len(set(q)) != len(q) or "entry" in q or "" in q or "entry" in f["sites"] or "" in f["sites"]: raise Refused("a name")
            if name == s.prog["entry"] and len(f["parameters"]) != 1: raise Refused("entry is not unary")
            ruled = "rules" in f; seen = set()
            def kids(x):
                k = x[0]
                if k == "local" or k == "literal": return []
                if k == "let": return [x[1], x[2]]
                if k == "call":
                    g = s.defs.get(x[1])
                    if g is None or len(g["parameters"]) != len(x[2]) or not x[2]: raise Refused("call")
                    return x[2]
                if k == "tuple": return x[1]
                if k == "case": return [x[3]]
                if k == "case_of": return [x[1]] + [b for _, b in x[3]] + ([x[4]] if x[4] is not None else [])
                if k == "prim":
                    if x[1] not in OLD + SEVEN or len(x[2]) != 2: raise Refused("operation")
                    return x[2][:1] if x[2][0] == x[2][1] else x[2]
                if k == "length": return [x[1]]
                if k == "get": return x[1:3]
                raise Refused("form of a site")
            def visit(o, scope):
                if o in seen or o not in f["sites"]: raise Refused("tree")
                seen.add(o); x = f["sites"][o]
                if x[0] == "local" and scope.count(x[1]) != 1: raise Refused("scope")
                if x[0] == "literal" and x[1] not in d["pool"]: raise Refused("literal")
                kk = kids(x)
                for i, k in enumerate(kk):
                    more = [f"{name}.{o}"] if x[0] == "let" and i == 1 else \
                        [f"{name}.{o}.b{i-1}"] if x[0] == "case_of" and 1 <= i <= len(x[3]) else []
                    visit(k, scope + more)
            if ruled:
                for i, r in enumerate(f["rules"]):
                    vs = []
                    def pat(p):
                        if p[0] == "var" and (not p[1] or "." in p[1]) or p[0] == "con" and len(p[3]) > 1: raise Refused("a pattern")
                        if p[0] == "var": vs.append(f"{name}.r{i}.{p[1]}")
                        else:
                            for k in p[3]: pat(k)
                    for p in r["patterns"]: pat(p)
                    visit(r["body"], sorted(set(vs)))
            else: visit(f["root"], [f"{name}.{p}" for p in f["parameters"]])
            if seen != set(f["sites"]): raise Refused("a site on no path")
        h = c["schedule"]
        if h != "no-external-interruption":
            if not isinstance(h, dict) or set(h) != {"selection", "after", "cause"} or h["after"] not in ("before-quote", "hold", "commit"): raise Refused("schedule")
            if s.kind(*h["selection"][:2]) != "priced" or h["selection"][2] < 1: raise Refused("schedule")
    def kind(s, d, o):
        if d not in s.defs: return None
        if o == "entry": return "priced" if d == s.prog["entry"] else "structural"
        x = s.defs[d]["sites"].get(o)
        return None if x is None else "structural" if x[0] in ("let", "case_of") else "priced"
    def written(s):
        """the grounds of the program and of the values that it is given (table E3-d)"""
        out = []; names = [n for n, _ in s.d["declarations"]]
        add = lambda cause, kind, more={}, **l: out.append(("admission", cause, dict(l, kind=kind), more))
        for i, n in enumerate(names):
            if n in BUILTIN: add("built-in-choice-redeclared", "declaration", {"choice": n}, declaration_position=i)
            if n in names[:i]: add("duplicate-choice-declaration", "declaration", {"choice": n}, declaration_position=i)
        many = {n for n in names if names.count(n) > 1 or n in BUILTIN}
        count = lambda n: None if n in many else s.choicemap.get(n)          # None: missing, or no one resolution
        missing = lambda n: n not in many and n not in s.choicemap
        def root(l, kind, **where):
            def go(l, path):
                v = s.vals[l]; q = s.d["pool"][l]
                if v.kind == "case":
                    more = {"alternative": v.tag[2], "catalogue_reference": l, "choice": v.tag[0], "count": v.tag[1], "path": path}
                    if v.tag[0] not in many and count(v.tag[0]) != v.tag[1]: add("choice-descriptor-outside-program", kind, more, reference=path[0], **where)
                    if v.tag[2] >= v.tag[1]: add("root-case-number-out-of-range", kind, more, reference=path[0], **where)
                for k in ([] if v.kind == "natural" else q[1] if v.kind == "tuple" else [q[4]]): go(k, path + [k])
            go(l, [l])
        for h in s.d["offered"]:
            if h in s.d["admissions"]: root(s.d["admissions"][h], "input", handle=h)
        for d, f in s.defs.items():
            for o, x in f["sites"].items():
                if x[0] == "literal": root(x[1], "literal", **s.loc(d, o))
        for l in s.d["builtin_pool"]: root(l, "builtin")
        for d, f in s.defs.items():
            for o, x in f["sites"].items():
                at = {"definition": d, "occurrence": o}
                if x[0] == "case":
                    n = count(x[1])
                    if missing(x[1]): add("undeclared-choice", "constructor", {"choice": x[1], "alternative": x[2]}, **at)
                    elif n is not None and x[2] >= n: add("case-number-out-of-range", "constructor", {"choice": x[1], "alternative": x[2], "count": n}, **at)
                if x[0] == "case_of":
                    n = count(x[2]); num = [j for j, _ in x[3]]
                    if missing(x[2]): add("undeclared-analysis-choice", "occurrence", {"choice": x[2]}, **at)
                    for i, j in enumerate(num):
                        more = dict({"choice": x[2], "position": i, "alternative": j}, **({} if n is None else {"count": n}))
                        if j in num[:i]: add("duplicate-branch-number", "occurrence", more, **at)
                        if n is not None and j >= n: add("branch-number-out-of-range", "occurrence", more, **at)
                    if n is not None and x[4] is None and len({j for j in num if j < n}) < n: add("incomplete-case-coverage", "occurrence", **at)
            if "rules" in f:
                if not f["rules"]: add("empty-rule-definition", "definition", definition=d)
                for i, r in enumerate(f["rules"]):
                    if len(r["patterns"]) != len(f["parameters"]): add("rule-head-arity", "rule-head", {"expected": len(f["parameters"]), "observed": len(r["patterns"])}, definition=d, rule=i)
                    seen = set()
                    def pat(p, pos, depth):
                        at = {"definition": d, "rule": i, "parameter_position": pos, "payload_depth": depth}
                        if p[0] == "var":
                            if p[1] in seen: add("duplicate-pattern-variable", "rule-head", {"variable": p[1]}, **at)
                            seen.add(p[1]); return
                        n = count(p[1])
                        if missing(p[1]): add("undeclared-pattern-choice", "rule-head", {"choice": p[1]}, **at)
                        elif n is not None and p[2] >= n: add("pattern-alternative-out-of-range", "rule-head", {"choice": p[1], "alternative": p[2], "count": n}, **at)
                        for k in p[3]: pat(k, pos, depth + 1)
                    for pos, p in enumerate(r["patterns"], 1): pat(p, pos, 0)
        return out
    def grounds(s):
        out = s.written()
        if set(s.d["grant"]) != {"W", "C"}: out.append(("configuration", "missing-required-grant", {"kind": "export", "export": s.ctx["export"]}, {}))
        if any(h not in s.d["admissions"] for h in s.d["offered"]):
            out.append(("admission", "unadmitted-handle", {"kind": "handle", "admission_map": s.ctx["admission_map"], "offered": s.d["offered"]}, {}))
        if s.obs == "linked-exact":
            sel = s.d["selection"]; l = {"kind": "selection", "selection": sel}
            if sel[2] == 0: out.append(("configuration", "visit-zero", l, {}))
            k = s.kind(sel[0], sel[1])
            if k is None: out.append(("configuration", "unknown-occurrence", l, {}))
            elif k == "structural": out.append(("admission", "structural-selection", l, {}))
        return out
    def screen(s):
        todo, seen = [s.prog["entry"]], set()
        while todo:
            n = todo.pop()
            if n in seen: continue
            seen.add(n); f = s.defs[n]; S = f["sites"]; roots = [f["root"]] if "root" in f else []
            for r in f.get("rules", []):
                roots.append(r["body"])
                if all(p[0] == "var" for p in r["patterns"]): break
            def end(o):
                while S[o][0] == "let": o = S[o][2]
                if S[o][0] == "case_of": raise Refused("an analysis as operand")
            def go(o):
                x = S[o]; k = x[0]
                if k == "prim":
                    for q in x[2]: end(q)
                    sub = x[2]
                elif k == "get": end(x[1]); end(x[2]); sub = x[1:3]
                elif k == "length": end(x[1]); sub = [x[1]]
                elif k == "let": sub = x[1:3]
                elif k == "call": todo.append(x[1]); sub = x[2]
                elif k == "tuple": sub = x[1]
                elif k == "case": sub = [x[3]]
                elif k == "case_of": sub = [x[1]] + [b for _, b in x[3]] + ([x[4]] if x[4] is not None else [])
                else: sub = []
                for q in sub: go(q)
            for r in roots: go(r)

    # ---- lines
    def left(s): return [s.d["grant"]["W"] - s.spent[0], s.d["grant"]["C"] - s.spent[1]]
    def loc(s, d, o): return {"definition": d, "occurrence": o, "site": f"{d}.{o}"}
    def base(s): return {"batch": s.d["batch"], "start": s.d["start"], "observer": s.obs}
    def emit(s, o): s.lines.append(dump(o))
    def context(s):
        c = dict(s.ctx, offered=s.d["offered"], selection=s.d["selection"], entry=s.prog["entry"], grant=s.d["grant"],
                 choices=s.choicemap, admitted_input=s.input.name)
        if s.zero: c["canonical_zero"] = ZERO
        cov = {n: "all-variable-head" if any(all(p[0] == "var" for p in r["patterns"]) for r in f["rules"]) else "coverage-unestablished"
               for n, f in s.defs.items() if "rules" in f}
        c["meaning_manifest"] = {"head_coverage": cov, "possible_effects": ["unmatched-call"] if "coverage-unestablished" in cov.values() else []}
        return c
    def structure(s, transition, d, o, act, **more):
        s.emit(dict(s.base(), kind="private-structure", start_context=s.sc, transition=transition, activation=act,
                    available=s.left(), committed_prefix=s.commits, **s.loc(d, o), **more))

    # ---- one priced event
    def event(s, d, o, act, kind, source, row, operands=None):
        site = f"{d}.{o}"; s.visits[site] = visit = s.visits.get(site, 0) + 1
        W, C = before = s.left(); place = s.loc(d, o); prefix = s.commits
        h = s.ctx["schedule"]; hook = h["after"] if isinstance(h, dict) and h["selection"] == [d, o, visit] else None
        r = row(W) if callable(row) else row; w, c = r.w, r.c
        sized, pair = r.shape == "sized", r.shape == "pair"
        fr, holds, released, terminal, stop, paid, phase = [], [], [], {}, None, None, "Commit"
        req, dfc = [w, c], [0, 0]
        def host(after, out):
            z = dict(place, after=after, cause=h["cause"], committed_pair=list(s.spent), committed_prefix=s.commits,
                     outstanding_at_stop=out, phase="HostStop", visit=visit)
            if after != "before-quote": z["scheduled_stage"] = {"hold": "after_full_hold", "commit": "after_commit"}[after]
            return z
        def refuse(axis, ph): return dict(place, axis=axis, limiting_scope="serial-root", phase=ph, visit=visit)
        if hook == "before-quote": stop, phase, req, dfc = host(hook, [0, 0]), "HostStop", None, None
        else:
            fr.append(dict(r.quote, phase="Quote", requested=r.shown))
            cert = r.shown == [None, None]
            if pair:
                fr.append({"phase": "PairCheck", "work_affordable": w <= W, "construction_affordable": c <= C})
                if w > W or c > C: phase = "PairCheck"; stop = refuse("work" if w > W else "construction", phase); dfc = [max(0, w - W), max(0, c - C)]
            elif cert or w > W:
                k = {"phase": "WorkCheck", "affordable": False}; phase = "WorkCheck"; stop = refuse("work", phase)
                if sized:
                    op = r.name.split(".")[0]; ref = [v.name for v in operands]
                    sym = dict(place, visit=visit, operands=ref, profile="a4-pair")
                    if cert:
                        a, b = bits(operands[0].n), bits(operands[1].n)
                        lo, hi = {"minus": 0, "plus": a, "power": b - 1}, {"minus": 1, "plus": a, "power": b}
                        S = ival(lo, hi) if a >= 2 else {"kind": "point-interval", "point": 1, "lower": lo, "upper": hi}
                        l, u, q = power_image(lo, C), power_image(hi, C), max(0, 1 - C)
                        D = ival(l, u) if a >= 2 or q == l == 0 else {"kind": "point-interval", "point": q, "lower": l, "upper": u}
                        k["work_certificate"] = {"available": W, "power": b - 1, "row": "shl.natural", "width": b, "symbolic_deficit":
                            dict(sym, W=W, price_row="shl.natural", expression="a+b+R+T+gamma-W")}
                    else: S = widths(r.name, bits(operands[0].n), bits(operands[1].n)); D = image(S, C)
                    (sl, su), (dl, du) = ends(S), ends(D)
                    one, d1 = sl if sl == su else None, dl if dl == du else None
                    k.update(size_pass="unreached", width_evidence={"possible_widths": S, "deficit_image": D, "exact_width": one, "exact_deficit": d1,
                        "minimum": dl, "classification": "sufficient" if du == 0 else "undetermined" if dl == 0 else "short",
                        "symbolic_deficit": dict(sym, C=C, price_row=r.name if op in SEVEN else op, expression=f"max(0,{EXPR[op]}-C)")})
                    req, dfc = ([None, None], [None, d1]) if cert else ([w, one], [w - W, d1])
                else: dfc = [w - W, 0]
                fr.append(k)
            else: fr.append({"phase": "WorkCheck", "affordable": True})
            if not stop and sized:
                holds.append([w, 0]); fr.append({"phase": "WorkHold", "pair": [w, 0], "unreserved": [W - w, C]})
                if not r.far: fr.append(dict({"phase": "SizePass", "construction": c, "digit_ranges": r.size}, **({"widths": r.widths} if r.widths else {})))
                if c > C:
                    phase = "ConstructionCheck"; stop = refuse("construction", phase); dfc = [0, c - C]; released.append([w, 0])
                    fr += [{"phase": phase, "affordable": False, "deficit": c - C}, {"phase": "Release", "pair": [w, 0]}]
            if not stop:
                holds.append([w, c]); fr.append(dict({"phase": "FullHold", "pair": [w, c], "unreserved": [W - w, C - c]}, **({"replaces": [w, 0]} if sized else {})))
                if hook == "hold":
                    stop = host(hook, [w, c]); phase = "HostStop"; released.append([w, c])
                    fr += [{"phase": "HostStop", "after": "hold", "cause": h["cause"], "outstanding": [w, c]}, {"phase": "Release", "pair": [w, c]}]
                else:
                    if r.check: fr.append(r.check)
                    s.commits += 1; s.spent = [s.spent[0] + w, s.spent[1] + c]; s.last = [w, c]
                    paid = dict(place, activation=1 if act is None else act, commit_ordinal=s.commits, visit=visit)
                    result, stage = r.stage()
                    fr += [dict(stage, phase="Stage"), {"phase": "Commit", "debit": [w, c], "paid_event": paid, "publication": stage}]
                    terminal["commit"] = paid
                    if s.d["selection"] == [d, o, visit]: s.sample = ([w, c], s.left())
                    if hook == "commit": stop = host(hook, [0, 0])
        if stop: terminal["stop"] = stop
        line = dict(s.base(), **place, kind="private-event", start_context=s.sc, visit=visit, activation=act, event=kind, source=source,
            initial=[s.d["grant"]["W"], s.d["grant"]["C"]], balances_before=before, requested=req, deficits=dfc, settled=s.left(),
            attempted_debit=[w, c] if paid else None, debit_attempted=bool(paid), event_debit=[w, c] if paid else [0, 0], latest_debit=s.last,
            committed_prefix_before=prefix, committed_prefix_after=s.commits, committed_pair=s.spent, fragments=fr, holds_reached=holds,
            holds_released=released, holds_consumed=[[w, c]] if paid else [], outstanding=[0, 0], held_account=[], request_prefix=[], trail_prefix=[],
            pending_arguments=s.parg, phase=phase, terminal=terminal)
        if s.pcon: line["pending_construction"] = s.pcon
        if s.pprim or hook == "before-quote": line["pending_primitives"] = s.pprim
        if hook == "before-quote": line["pending_loops"] = []
        elif r.primitive:
            route, src = r.primitive; p = {"position_check": "unreached", "route": "unreached", "result_source": "unreached"}
            if paid:
                p.update(route=route, result_source={"kind": src, "reference": result.name})
                if route == "natural-compare": del p["position_check"]
            elif phase == "HostStop" and r.name in ("add.natural", "sub.natural"): p["route"] = route
            line["primitive"] = p
        s.emit(line)
        s.facts.append({"site": site, "event": kind, "row": r.name, "w": w, "c": c, "W": W, "C": C, "phase": phase, "hook": hook, "visit": visit,
                        "act": act, "x": None if not operands else [v.shown() for v in operands], "names": None if not operands else [v.name for v in operands],
                        "cert": r.shown == [None, None], "paid": bool(paid), "line": len(s.lines) - 1})
        if stop:
            s.stopped = stop
            if kind == "call" and phase == "WorkCheck" and "rules" in s.defs[source["target"]]:
                s.structure("rule-selection", d, o, act, visit=visit, target=source["target"], phase="WorkCheck", selection="unreached",
                            ready_arguments=r.quote["prepayment"])
            raise Stop()
        return result, paid

    # ---- rows
    def name(s): s.formed += 1; return ["formed", s.formed]
    def simple(s, name, value, quote=None, stage=None):
        return Row(name, "work", 1, 0, quote, stage or (lambda: (value, {"reference": value.name})))
    def headers(s, vs, length=False):
        out = []
        for i, v in enumerate(vs, 1):
            q = {"access": "operand-header", "phase": "Quote", "position": i, "reference": v.name, "contribution": v.h(), "kind": v.kind}
            if v.kind == "natural": q["width"] = v.h()
            if length and v.kind == "tuple": q["arity"] = len(v.slots)
            out.append(q)
        return out
    def form(s, vs, tag):
        def stage():
            v = Val("case" if tag else "tuple", s.name(), slots=vs, tag=tag)
            return v, {"header": v.header(), "reference": v.name, "slots": [x.name for x in vs]}
        w = sum(v.h() for v in vs) + (2 if tag else len(vs) + 1)
        return Row("case.form" if tag else "tuple.form", "pair", w, 2 if tag else len(vs) + 1, {"arity": len(vs), "contribution_reads": s.contributions(vs)}, stage)
    def contributions(s, vs):
        return [{"access": "argument-contribution", "phase": "OperandObtained", "position": i, "reference": v.name, "contribution": v.h()} for i, v in enumerate(vs, 1)]
    def pick(s, name, route, value, w, vs, kind, accesses=(), check=None):
        st = {"accesses": list(accesses), "reference": value.name, "result_source": {"kind": kind, "reference": value.name}, "route": route}
        return Row(name, "work", w, 0, {"operand_headers": s.headers(vs, name.startswith("length"))}, lambda: (value, st), check=check)
    def length(s, v):
        if v.kind != "tuple": return s.pick("length.wrong-kind", "wrong-kind", s.none, v.h() + 1, [v], "admitted-none")
        j = len(v.slots)
        def stage():
            n = Val("natural", s.name(), j)
            return n, {"accesses": [], "arity": j, "reference": n.name, "result_source": {"kind": "arity", "reference": n.name}, "route": "tuple", "width": bits(j)}
        return Row("length.tuple", "pair", 1 + bits(j), bits(j), {"operand_headers": s.headers([v], True)}, stage)
    def get(s, t, i):
        if t.kind != "tuple" or i.kind != "natural": return s.pick("get.wrong-kind", "wrong-kind", s.none, t.h() + i.h() + 1, [t, i], "admitted-none")
        j = len(t.slots); inside = i.n < j
        look = [{"access": "index-value", "phase": "PositionCheck", "position": 2, "reference": i.name, "value": i.n}] if j and bits(i.n) <= bits(j) else []
        check = {"phase": "PositionCheck", "accesses": look, "arity": j, "in_range": inside, "index": i.name, "tuple": t.name}
        if not inside: return s.pick("get.outside", "out-of-range", s.none, t.h() + i.h() + 1, [t, i], "admitted-none", check=check)
        v = t.slots[i.n]
        return s.pick("get.inside", "in-range", v, 2 + bits(i.n), [t, i], "field-slot",
            [{"access": "field-slot", "phase": "Stage", "position": 1, "index": i.n, "reference": t.name, "obtained_reference": v.name}], check)

    def binary(s, op, X, Y):
        """The row of a binary operation, as a function of W, since a quote of shl may use W."""
        hd = {"operand_headers": s.headers([X, Y])}; new = op in SEVEN
        price = {"add": "natural_add_price", "sub": "natural_sub_price", "compare": "b8_price"}.get(op, "e4_price")
        if X.kind != "natural" or Y.kind != "natural":
            w = X.h() + Y.h() + 1; route = op + ".wrong-kind" if new else "wrong-kind"
            if op in ("add", "sub"): price = f"wrong_kind_{op}_price"
            q = dict(hd, **{price: {"R": 0, "T": 0, "alpha": w - 1, "contributions": [X.h(), Y.h()], "gamma": 1, "route": route}})
            return Row(op + ".wrong-kind", "work", w, 0, q, lambda: (s.none, {"construction": 0, "reference": s.none.name}), primitive=(route, "admitted-none"))
        x, y, a, b = X.n, Y.n, X.h(), Y.h(); m = max(a, b)
        rg = lambda pos, first, last, sweep: {"position": pos, "reference": (X, Y)[pos - 1].name, "first": first, "last": last, "sweep": sweep}
        number = lambda n, ranges: s.number(n, ranges)
        if op in ("add", "sub"):
            n = x + y if op == "add" else max(x - y, 0); R = m + 1 if op == "add" else a; p = bits(2 * (a + b + 2)); w = a + b + R + 4 * p + 2 * (m + 1)
            r = [rg(1, 0, a - 1, "column"), rg(2, 0, b - 1, "column")]
            q = dict(hd, **{price: {"R": R, "T": 4 * p, "left_width": a, "right_width": b, "m": m, "p": p, "work": w}})
            return Row(op + ".natural", "sized", w, bits(n), q, number(n, r), size=r, primitive=("natural-" + op, {"add": "constructed-sum", "sub": "constructed-difference"}[op]))
        if op == "compare":
            p = bits(2 * (a + b + 2)); g = 1 + 2 * m if a == b else 1; w = a + b + 3 + 4 * p + g
            q = dict(hd, b8_price={"R": 3, "T": 4 * p, "a": a, "b": b, "alpha": a + b, "gamma": g, "m": m, "p": p, "route": "natural-compare"})
            if a != b: wit = {"method": "width", "widths": [a, b], "digit_ranges": []}
            else:
                f = None if x == y else (x ^ y).bit_length() - 1
                wit = {"method": "digits", "first_difference": f, "digit_ranges": [rg(k, a - 1, f or 0, "compare") for k in (1, 2)]}
            def stage():
                v = Val("case", s.name(), slots=[s.empty], tag=("order", 3, 0 if x < y else 1 if x == y else 2))
                return v, {"construction": 2, "header": v.header(), "order_witness": wit, "reference": v.name, "slots": [s.empty.name],
                           "payload_source": {"kind": "admitted-empty-tuple", "reference": s.empty.name}}
            return Row("compare.same-width" if a == b else "compare.different-width", "pair", w, 2, q, stage, primitive=("natural-compare", "order-case"))
        # the seven, table E4-b
        e = {"a": a, "b": b, "alpha": a + b}; size = emit = wd = None; far = False
        def close(rowname, shape, R, p, T, g, c, stage, src, **k):
            e.update(route=rowname, R=R, p=p, T=T, gamma=g); w = a + b + R + T + g
            return Row(rowname, shape, w, c, dict(hd, e4_price=e), stage, primitive=(rowname, src), **k)
        if op == "mul":
            R = a + b; p = bits(2 * (a + b + 2)); n = x * y; c = bits(n)
            size = [rg(1, 0, a - 1, "column"), rg(2, 0, b - 1, "column")]; emit = [rg(1, 0, min(a, c) - 1, "column"), rg(2, 0, min(b, c) - 1, "column")]
            T, g = 8 * p, 2 * (a * b + R)
            if s.kept: emit = []; T = R + 8 * p; g = a * b + 2 * R        # the digits stay in T, the emission writes them in R steps
            return close("mul.natural", "sized", R, p, T, g, c, number(n, emit), "constructed-product", size=size)
        if op == "divmod":
            p = bits(2 * (a + b + 2))
            e["divisor_classification"] = {"classification": "positive" if y else "zero", "method": "validated-width" if b >= 2 else "zero-mark", "reference": Y.name}
            if y == 0:
                def stage():
                    v = Val("tuple", s.name(), slots=[s.zeroval, X])
                    return v, {"construction": 3, "header": v.header(), "reference": v.name, "slots": [ZERO, X.name], "slot_origins":
                        [{"reference": ZERO, "source": "descriptor-canonical-zero"}, {"reference": X.name, "source": "obtained-dividend"}]}
                return close("divmod.zero", "pair", 3, p, 0, 1, 3, stage, "formed-tuple")
            quo, rem = divmod(x, y); wd = {"quotient": bits(quo), "remainder": bits(rem)}; K = max(1, a - b + 1); e.update(K=K, L=min(a, b)); R = a + 4
            if a < b: ranges = [rg(1, a - 1, 0, "remainder-emission")]
            elif s.signed: ranges = [rg(1, a - 1, 0, "dividend"), rg(2, 0, b - 1, "divisor")]                      # whatever q is
            else: ranges = [rg(1, a - 1, 0, "dividend"), rg(2, b - 1, 0, "compare")] + ([rg(2, 0, b - 1, "subtract")] if quo else [])
            shown = [] if s.kept and a >= b else ranges                                  # the Stage of a division that kept its digits
            c = 3 + bits(quo) + bits(rem)
            def stage():
                nm = {k: s.name() for k in s.ch["division_names"]}            # ---- UNDECIDED 2: the order of the three names
                parts = [Val("natural", nm["quotient"], quo), Val("natural", nm["remainder"], rem)]; v = Val("tuple", nm["tuple"], slots=parts)
                return v, {"construction": c, "digit_ranges": shown, "header": v.header(), "reference": v.name, "slots": [z.name for z in parts], "widths": wd,
                    "natural_stages": [{"binary_digits": bin(z.n)[2:], "natural": z.n, "reference": z.name, "role": k, "width": bits(z.n)} for z, k in zip(parts, ("quotient", "remainder"))]}
            if a < b: return close("divmod.short", "pair", R, p, 8 * p, s.ch.get("short_steps", 1) * R, c, stage, "formed-tuple")
            B = b + 1; one = K * (B + 1 if s.signed else 3 * B + 1)                      # the K rounds of one pass
            T, g = (B + K + 8 * p, B + one + b + R) if s.kept else (B + 8 * p, 2 * B + 2 * one + 2 * b + 3)
            return close("divmod.funded", "sized", R, p, T, g, c, stage, "formed-tuple", size=ranges, widths=wd)
        if op == "shl":
            zt = [rg(1, 0, 0, "zero-test")] if a == 1 else []
            size = [rg(2, b - 1, 0, "amount")] + zt
            def row(W):
                if b >= bits(W) + 2:
                    return Row("shl.natural", "sized", None, None, dict(hd, e4_price={"a": a, "alpha": a + b, "b": b, "route": "shl.natural"}), primitive=("shl.natural", "constructed-shift"), shown=[None, None])
                R = a + 2 ** b - 1; p = bits(2 * (R + 2)); c = a + y if x else 1
                return close("shl.natural", "sized", R, p, 4 * p, b + 1 + R, c, lambda: number(x << y if x else 0, [rg(1, 0, a - 1, "copy")] if x else [])(), "constructed-shift", size=size)
            return row
        if op == "shr":
            p = bits(2 * (a + 2)); far = b > bits(a); c = 1 if far else max(1, a - y)
            emit = [rg(1, y, a - 1, "copy")] if y < a and not far else []; n = 0 if far else x >> y
            if far:
                hd["header_size"] = {"basis": "headers", "construction": 1, "size_pass": "unreached"}
                return close("shr.natural", "sized", 1, p, 4 * p, 1, 1, number(0, []), "constructed-shift", far=True)
            R = max(1, a - shift_ends(b)[0])
            return close("shr.natural", "sized", R, p, 4 * p, b + R, c, number(n, emit), "constructed-shift", size=[rg(2, b - 1, 0, "amount")])
        n = {"and": x & y, "or": x | y, "xor": x ^ y}[op]; c = bits(n); R = t = min(a, b) if op == "and" else m; p = bits(2 * (a + b + 2))
        size = [rg(k, min(t, v) - 1, c - 1, "column") for k, v in ((1, a), (2, b)) if min(t, v) >= c]
        emit = [rg(k, 0, min(c, v) - 1, "column") for k, v in ((1, a), (2, b))]
        return close(op + ".natural", "sized", R, p, 4 * p, STEPS[s.ch["bitwise_steps"]](R, m), c, number(n, emit), "constructed-bits", size=size)
    def number(s, n, ranges):
        def stage():
            v = Val("natural", s.name(), n)
            return v, {"binary_digits": bin(n)[2:], "digit_ranges": ranges, "natural": n, "reference": v.name, "width": bits(n)}
        return stage

    # ---- evaluation. A supply is (paid event, origin or None); with an origin, the payment is that of the outside subject
    @staticmethod
    def given(sup): return {"origin": sup[1]} if sup[1] else {"paid_event": sup[0]}
    def children(s, stack, frame, d, kids, act, env, sites=True, reads=False):
        got = []; f = dict(frame, activation=act, completed=[], position=0, child="")
        if reads: f["contribution_reads"] = []
        stack.append(f)
        for i, k in enumerate(kids, 1):
            f["position"], f["child"] = i, k
            v, sup = s.eval(d, k, act, env); got.append((v, sup))
            q = dict(s.given(sup), position=i, reference=v.name)
            if sites: q["site"] = s.loc(d, k)
            f["completed"] = f["completed"] + [q]
            if reads: f["contribution_reads"] = s.contributions([g[0] for g in got])
        stack.pop()
        return got, f["completed"]
    def ready(s, got): return [dict({"position": i, "reference": v.name, "paid_event": q[0]}, **({"origin": q[1]} if q[1] else {})) for i, (v, q) in enumerate(got, 1)]

    def eval(s, d, o, act, env):
        x = s.defs[d]["sites"][o]; k = x[0]; here = s.loc(d, o)
        done = lambda r: (r[0], (r[1], None))
        if k == "local":
            v, src = env[x[1]]; return done(s.event(d, o, act, "local", src, s.simple("local.read", v)))
        if k == "literal":
            v = s.vals[x[1]]; return done(s.event(d, o, act, "literal", {"literal": x[1], "reference": v.name}, s.simple("literal.read", v)))
        if k == "let":
            v, sup = s.eval(d, x[1], act, env)
            m = {"binder": f"{d}.{o}", "bound_at_prefix": s.commits, "let_site": here, "reference": v.name, **{"initializer_" + z: q for z, q in s.given(sup).items()}}
            s.structure("let-extension", d, o, act, **m)
            return s.eval(d, x[2], act, dict(env, **{f"{d}.{o}": (v, dict(m, activation=act))}))
        if k in ("tuple", "case"):
            kids = x[1] if k == "tuple" else [x[3]]
            got, ops = s.children(s.pcon, dict(here, event=k), d, kids, act, env, reads=True); vs = [g[0] for g in got]
            tag = (x[1], s.choicemap[x[1]], x[2]) if k == "case" else None
            src = {"operands": ops} if k == "tuple" else {"operands": ops, "choice": tag[0], "count": tag[1], "alternative": tag[2]}
            return done(s.event(d, o, act, k, src, s.form(vs, tag), vs))
        if k in ("prim", "length", "get"):
            kids = x[2] if k == "prim" else x[1:]; ev = x[1] if k == "prim" else k
            got, ops = s.children(s.pprim, dict(here, event=ev), d, kids, act, env); vs = [g[0] for g in got]
            row = s.binary(ev, *vs) if k == "prim" else s.length(*vs) if k == "length" else s.get(*vs)
            return done(s.event(d, o, act, ev, {"operands": ops}, row, vs))
        if k == "call": return s.call(d, o, act, env, x, here)
        if k == "case_of":
            vis = s.avisits[here["site"]] = s.avisits.get(here["site"], 0) + 1; n = s.choicemap[x[2]]
            m = {"choice": [x[2], n], "subject_prefix_before": s.commits, "subject_site": s.loc(d, x[1]), "visit": vis}
            s.structure("analysis-enter", d, o, act, **m); s.open.append((d, o, act, m))
            v, sup = s.eval(d, x[1], act, env); s.open.pop()
            org = sup[1] or sup[0]
            acc = [{"access": "subject-header", "phase": "AnalysisSelection", "reference": v.name}]; e2 = env; body = None
            if v.kind != "case" or v.tag[:2] != (x[2], n): sel = {"kind": "Q-CaseNone", "reference": s.none.name}
            else:
                i = next((i for i, (j, _) in enumerate(x[3]) if j == v.tag[2]), None)
                if i is None: body = x[4]; sel = {"kind": "else", "body": s.loc(d, body)}
                else:
                    body = x[3][i][1]; pay = v.slots[0]; bn = f"{d}.{o}.b{i}"
                    acc.append({"access": "payload-reference", "phase": "AnalysisSelection", "reference": v.name, "obtained_reference": pay.name})
                    bind = {"activation": act, "analysis_site": here, "analysis_visit": vis, "binder": bn, "bound_at_prefix": s.commits, "branch_position": i,
                            "reference": pay.name, "subject_origin": org, "subject_reference": v.name}
                    sel = {"kind": "branch", "position": i, "binding": bind, "body": s.loc(d, body)}; e2 = dict(env, **{bn: (pay, bind)})
            s.structure("analysis-select", d, o, act, accesses=acc, selection=sel, subject_header=v.header(), subject_origin=org, subject_reference=v.name, **m)
            if body is None: return s.none, (sup[0], dict(here, activation=act, origin="Q-CaseNone", visit=vis))
            return s.eval(d, body, act, e2)
        raise Refused(k)

    def call(s, d, o, act, env, x, here):
        t = x[1]; f = s.defs[t]
        got, _ = s.children(s.parg, dict(here, target=t), d, x[2], act, env, sites=False)
        ready = s.ready(got); formals = [f"{t}.{p}" for p in f["parameters"]]
        def stage():
            s.acts += 1
            return got[0][0], {"activation": s.acts, "definition": t, "bindings": [{"binder": b, "bound_by_commit": s.commits, "reference": g[0].name} for b, g in zip(formals, got)]}
        _, paid = s.event(d, o, act, "call", {"target": t, "child_sites": x[2], "formals": formals}, s.simple("call.ordinary", None, {"prepayment": ready}, stage))
        new, at = s.acts, s.commits
        if "root" in f:
            e = {b: (g[0], {"binder": b, "bound_by_commit": at, "reference": g[0].name}) for b, g in zip(formals, got)}
            return s.eval(t, f["root"], new, e)[0], (paid, None)
        common = dict(visit=paid["visit"], target=t, phase="RuleSelection", ready_arguments=ready, callee_activation=new, call_commit_ordinal=at); rejected = []
        for i, r in enumerate(f["rules"]):
            acc, sub, e, fail = [], [], {}, None
            def look(p, v, pos, depth):
                look1 = {"parameter_position": pos, "phase": "RuleSelection", "reference": v.name}
                if p[0] == "var":
                    sup = got[pos - 1][1]
                    q = {"activation": new, "argument_paid_event": sup[0], "argument_reference": got[pos - 1][0].name, "binder": f"{t}.r{i}.{p[1]}", "bound_at_prefix": at,
                         "parameter_position": pos, "payload_depth": depth, "reference": v.name, "rule": i}
                    if sup[1]: q["argument_origin"] = sup[1]
                    sub.append(q); e[q["binder"]] = (v, q); return None
                acc.append(dict(look1, access="pattern-header", header=v.header(), payload_depth=depth))
                if v.kind != "case": return {"payload_depth": depth, "reason": "non-case"}
                want = (p[1], s.choicemap[p[1]], p[2])
                if v.tag != want: return {"payload_depth": depth, "reason": "different-tag", "expected": list(want), "observed": list(v.tag)}
                pay = v.slots[0]
                acc.append(dict(look1, access="pattern-payload-reference", obtained_reference=pay.name, payload_depth=depth))
                if p[3]: return look(p[3][0], pay, pos, depth + 1)
                acc.append(dict(look1, access="empty-payload-header", header=pay.header(), payload_depth=depth + 1, reference=pay.name))
                if pay.kind != "tuple" or pay.slots: return {"payload_depth": depth + 1, "reason": "non-empty-payload"}
            for pos, (p, g) in enumerate(zip(r["patterns"], got), 1):
                fail = look(p, g[0], pos, 0)
                if fail: rejected.append({"accesses": acc, "discarded_bindings": sub, "failing_position": pos, "failure": fail, "rule": i}); break
            if not fail:
                s.structure("rule-selection", d, o, act, selection="matched", rejected=rejected, selected={"accesses": acc, "body": s.loc(t, r["body"]), "rule": i, "substitution": sub}, **common)
                return s.eval(t, r["body"], new, e)[0], (paid, None)
        s.structure("rule-selection", d, o, act, selection="unmatched", rejected=rejected, failure={"argument_references": [g[0].name for g in got], "definition": t, "held": []}, **common)
        u = Unmatched(); u.args, u.target = [g[0] for g in got], t; raise u

    # ---- the whole run
    def accesses(s, v, more):
        b = dict(phase="Projection", observer=s.obs, reference=v.name, **more)
        if v.kind == "natural": yield dict(b, access="natural-payload"); return
        yield dict(b, access="construction-header")
        for i, q in enumerate(v.slots, 1): yield dict(b, access="construction-slot", position=i, obtained_reference=q.name); yield from s.accesses(q, more)
    def go(s):
        s.pool(); s.document(); g = s.grounds()
        if len(g) > 1: raise Refused("several grounds")
        if g:
            cat, cause, locus, more = g[0]
            s.emit(dict(s.base(), kind="pre-entry", report={**more, "category": cat, "cause": cause, "detail": cause, "locus": locus, "phase": "pre-entry", "subject": {"kind": "program", "program": s.ctx["program"]}}))
            return
        s.screen(); e = s.prog["entry"]; b = f"{e}.{s.defs[e]['parameters'][0]}"
        s.input = s.vals[s.d["admissions"][s.d["offered"][0]]]; s.sc = s.context()
        P = {"public_actions": [], "later_readable_state": {}}; acc = []
        try:
            def stage(): s.acts = 1; return s.input, {"activation": 1, "definition": e, "bindings": [{"binder": b, "bound_by_commit": 1, "reference": s.input.name}]}
            s.event(e, "entry", None, "entry", {"binder": b, "handle": s.d["offered"][0], "reference": s.input.name}, s.simple("top.entry", None, None, stage))
            v, _ = s.eval(e, s.defs[e]["root"], 1, {b: (s.input, {"binder": b, "bound_by_commit": 1, "reference": s.input.name})})
            P["result"] = v.shown(); acc = list(s.accesses(v, {}))
        except Stop:
            for d, o, act, m in reversed(s.open): s.structure("analysis-subject-cut", d, o, act, stop=s.stopped, **m)
            P["stop"] = {k: s.stopped[k] for k in (("cause",) if "cause" in s.stopped else ("axis",))}
        except Unmatched as u:
            P["failure"] = {"held": [], "payload": {"arguments": [v.shown() for v in u.args], "definition": u.target}}
            acc = [q for i, v in enumerate(u.args, 1) for q in s.accesses(v, {"failure_argument": i})]
        if s.obs == "linked-exact": P["selected_debit"], P["available"] = s.sample or ([0, 0], s.left())
        s.emit(dict(s.base(), kind="public-projection", projection=P, private_projection_accesses=acc))

def nesting(text):
    d = m = 0; quoted = False
    for ch in text:
        if ch == '"': quoted = not quoted                    # no string has a backslash
        elif not quoted and ch in "[{": d += 1; m = max(m, d)
        elif not quoted and ch in "]}": d -= 1
    return m
def write(text, observer, choices=CHOICES):
    # UNDECIDED 3, a division without room: no start can bring it about, so no record depends on it ("incomplete" is the runner's word)
    try:
        if nesting(text) > 64: raise Refused("more than 64 open")          # E4-a, What the reader takes
        r = Run(json.loads(text), observer, choices); r.go()
    except Refused: return 2, "", []
    return 0, "".join(l + "\n" for l in r.lines), r.facts

if __name__ == "__main__":
    for l in open(sys.argv[1], encoding="utf-8"):
        if json.loads(l)["start"] == sys.argv[3]:
            code, text, _ = write(l, sys.argv[2]); sys.stdout.write(text); sys.exit(code)
    sys.exit("no such start")
