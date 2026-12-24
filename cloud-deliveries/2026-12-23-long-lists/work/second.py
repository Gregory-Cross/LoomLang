"""Second evaluator for edition 3 (a3a-pair, a3b-pair) with the trial form `put`
(x-put-pair).  Written from pages/ only.  One start per input line, one line out."""
import json
import sys
import threading

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

BUILTIN = {"option": 2, "order": 3, "truth": 2}
WALK = 100000            # E3-d, contract 36
RENDER_LIMIT = 400000000  # characters of an answer; beyond it the run is incomplete


class Refused(Exception):
    pass


def bad(why):
    raise Refused(why)


def need(cond, why):
    if not cond:
        raise Refused(why)


def dumps(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def bits(n):
    return n.bit_length() or 1


# ---------------------------------------------------------------- reading

def _int(s):
    if s[0] == "-":
        bad("negative number")
    return int(s)


def _no(s):
    bad("number form " + s)


def _pairs(ps):
    d = dict(ps)
    need(len(d) == len(ps), "repeated member")
    return d


def text_ok(s):
    for ch in s:
        if ch < " " or "\ud800" <= ch <= "\udfff":
            return False
    return True


def read(raw):
    try:
        doc = json.loads(raw.decode("utf-8"), parse_int=_int, parse_float=_no,
                         parse_constant=_no, object_pairs_hook=_pairs)
    except (ValueError, RecursionError) as e:
        bad("JSON: %s" % e)
    todo = [doc]
    while todo:
        x = todo.pop()
        if isinstance(x, str):
            need(text_ok(x), "character")
        elif isinstance(x, list):
            todo.extend(x)
        elif isinstance(x, dict):
            todo.extend(x.keys())
            todo.extend(x.values())
    return doc


def isnat(x):
    return isinstance(x, int) and not isinstance(x, bool)


def isstr(x):
    return isinstance(x, str)


def closed(x, names, what):
    need(isinstance(x, dict) and set(x) == set(names.split()), "members of " + what)


def lst(x, n, what):
    need(isinstance(x, list) and (n is None or len(x) == n), what)
    return x


# ---------------------------------------------------------------- the document

class Defn:
    __slots__ = ("name", "params", "sites", "root", "rules")


class Prog:
    pass


def children(node):
    """Written children in order; the pair of one prim may be one site."""
    k = node[0]
    if k in ("local", "literal"):
        return []
    if k == "let":
        return [node[1], node[2]]
    if k in ("call", "prim"):
        return node[2]
    if k == "tuple":
        return node[1]
    if k == "case":
        return [node[3]]
    if k == "case_of":
        r = [node[1]] + [b for _, b in node[3]]
        if node[4] is not None:
            r.append(node[4])
        return r
    return node[1:]          # length, get, put


def check_form(node, put_ok):
    need(isinstance(node, list) and node and isstr(node[0]), "site form")
    k = node[0]
    n = len(node)
    if k in ("local", "literal"):
        need(n == 2 and isstr(node[1]), k)
    elif k == "let":
        need(n == 3, k)
    elif k == "call":
        need(n == 3 and isstr(node[1]) and isinstance(node[2], list) and node[2], k)
    elif k == "tuple":
        need(n == 2 and isinstance(node[1], list), k)
    elif k == "case":
        need(n == 4 and isstr(node[1]) and isnat(node[2]), k)
    elif k == "case_of":
        need(n == 5 and isstr(node[2]) and isinstance(node[3], list), k)
        for br in node[3]:
            need(isinstance(br, list) and len(br) == 2 and isnat(br[0]), k)
    elif k == "prim":
        need(n == 3 and node[1] in ("add", "sub", "compare"), k)
        lst(node[2], 2, k)
    elif k == "length":
        need(n == 2, k)
    elif k == "get":
        need(n == 3, k)
    elif k == "put" and put_ok:
        need(n == 4, k)
    else:
        bad("unknown form")
    for c in children(node):
        need(isstr(c), "child name")


def head_vars(patterns):
    """(name, parameter position, depth) in order, and all constructors."""
    vs, cs = [], []
    for p in patterns:
        while True:
            if p[0] == "var":
                vs.append(p[1])
                break
            cs.append((p[1], p[2]))
            if not p[3]:
                break
            p = p[3][0]
    return vs, cs


def check_pattern(p):
    while True:
        need(isinstance(p, list) and p and p[0] in ("var", "con"), "pattern")
        if p[0] == "var":
            need(len(p) == 2 and isstr(p[1]) and p[1], "pattern variable")
            return
        need(len(p) == 4 and isstr(p[1]) and isnat(p[2]) and
             isinstance(p[3], list) and len(p[3]) <= 1, "pattern constructor")
        if not p[3]:
            return
        p = p[3][0]


def check_pool(pool):
    need(isinstance(pool, dict), "pool")
    entries, seen = {}, set()
    for lab, e in pool.items():
        if isnat(e):
            v = ("n", e)
        else:
            need(isinstance(e, list) and e and isstr(e[0]), "pool entry")
            if e[0] == "natural":
                need(len(e) == 3 and isnat(e[1]) and isstr(e[2]), "natural entry")
                s = e[2]
                need(e[1] == len(s) >= 1 and not s.strip("01") and
                     (s[-1] == "1" or s == "0"), "natural digits")
                v = ("n", int(s[::-1], 2))
            elif e[0] == "tuple":
                need(len(e) == 2 and isinstance(e[1], list), "tuple entry")
                for c in e[1]:
                    need(isstr(c) and c in pool, "pool reference")
                v = ("t",) + tuple(e[1])
            elif e[0] == "case":
                need(len(e) == 5 and isstr(e[1]) and isnat(e[2]) and isnat(e[3]) and
                     isstr(e[4]) and e[4] in pool, "case entry")
                v = ("c", e[1], e[2], e[3], e[4])
            else:
                bad("pool entry form")
        # labels have unique contents, so equal contents show at one level
        need(v not in seen, "repeated pool content")
        seen.add(v)
        entries[lab] = v
    # order with children first; a cycle is an error
    order, state = [], {}
    for lab in entries:
        if lab in state:
            continue
        state[lab] = 1
        st = [(lab, iter(kids(entries[lab])))]
        while st:
            l, it = st[-1]
            for c in it:
                s = state.get(c)
                need(s != 1, "cyclic pool")
                if s is None:
                    state[c] = 1
                    st.append((c, iter(kids(entries[c]))))
                    break
            else:
                state[l] = 2
                order.append(l)
                st.pop()
    return entries, order


def kids(e):
    return e[1:] if e[0] == "t" else e[4:] if e[0] == "c" else ()


def check_definition(name, d, put_ok):
    need(name != "", "definition name")
    need(isinstance(d, dict), "definition")
    ruled = "rules" in d
    closed(d, "parameters sites rules" if ruled else "parameters sites root", "definition")
    o = Defn()
    o.name, o.params, o.sites = name, lst(d["parameters"], None, "parameters"), d["sites"]
    o.rules = o.root = None
    need(isinstance(o.sites, dict), "sites")
    for p in o.params:
        need(isstr(p) and p and p != "entry", "parameter name")
        need(p not in o.sites, "parameter and site share a name")
    need(len(set(o.params)) == len(o.params), "parameters distinct")
    uses = {}
    for s, node in o.sites.items():
        need(s and s != "entry", "site name")
        check_form(node, put_ok)
        ch = children(node)
        if node[0] == "prim" and ch[0] == ch[1]:
            ch = ch[:1]
        for c in ch:
            need(c in o.sites, "unknown site")
            need(c not in uses, "site used twice")
            uses[c] = 1
    params = [name + "." + p for p in o.params]
    if ruled:
        o.rules = []
        roots = []
        for n, r in enumerate(lst(d["rules"], None, "rules")):
            closed(r, "patterns body", "rule")
            for p in lst(r["patterns"], None, "patterns"):
                check_pattern(p)
            need(isstr(r["body"]), "rule body")
            o.rules.append((r["patterns"], r["body"]))
            env = None
            for v in dict.fromkeys(head_vars(r["patterns"])[0]):
                env = ("%s.r%d.%s" % (name, n, v), env)
            roots.append((r["body"], env))
    else:
        need(isstr(d["root"]), "root")
        o.root = d["root"]
        env = None
        for p in params:
            env = (p, env)
        roots = [(o.root, env)]
    for r, _ in roots:
        need(r in o.sites, "unknown root")
        need(r not in uses, "root used twice")
        uses[r] = 1
    seen = set()
    todo = roots
    while todo:
        s, env = todo.pop()
        if s in seen:         # only the two equal positions of one prim
            continue
        seen.add(s)
        node = o.sites[s]
        k = node[0]
        if k == "local":
            n, e = 0, env
            while e is not None:
                n += e[0] == node[1]
                e = e[1]
            need(n == 1, "binder does not resolve")
        elif k == "let":
            todo.append((node[1], env))
            todo.append((node[2], (name + "." + s, env)))
        elif k == "case_of":
            todo.append((node[1], env))
            for n, (_, b) in enumerate(node[3]):
                todo.append((b, ("%s.%s.b%d" % (name, s, n), env)))
            if node[4] is not None:
                todo.append((node[4], env))
        else:
            for c in children(node):
                todo.append((c, env))
    need(len(seen) == len(o.sites), "site on no path")
    return o


def validate(doc):
    closed(doc, "admissions batch builtin_pool context declarations grant offered pool "
                "program selection start", "document")
    P = Prog()
    need(isstr(doc["batch"]) and isstr(doc["start"]), "batch/start")
    c = doc["context"]
    closed(c, "admission admission_map build descriptors export program schedule scope", "context")
    for m in ("admission", "admission_map", "build", "program"):
        need(isstr(c[m]), m)
    need(c["export"] == "b" and c["scope"] == "serial-root", "export/scope")
    ds = c["descriptors"]
    closed(ds, "canonical hash profile", "descriptors")
    need(ds["canonical"] == "K0" and ds["hash"] == "H0" and isstr(ds["profile"]), "descriptors")
    P.profile = ds["profile"]
    need(P.profile in ("a3a-pair", "a3b-pair", "x-put-pair"), "profile not supported here")
    g = doc["grant"]
    need(isinstance(g, dict) and set(g) <= {"W", "C"} and all(map(isnat, g.values())), "grant")
    P.grant = g
    P.entries, P.order = check_pool(doc["pool"])
    adm = doc["admissions"]
    need(isinstance(adm, dict), "admissions")
    for l in adm.values():
        need(isstr(l) and l in P.entries, "dangling admission")
    P.offered = lst(doc["offered"], 1, "offered")[0]
    need(isstr(P.offered), "offered")
    P.input = adm.get(P.offered)
    P.builtin_pool = lst(doc["builtin_pool"], None, "builtin_pool")
    for l in P.builtin_pool:
        need(isstr(l) and l in P.entries, "builtin_pool label")
    P.decls = lst(doc["declarations"], None, "declarations")
    for d in P.decls:
        need(isinstance(d, list) and len(d) == 2 and isstr(d[0]) and isnat(d[1]), "declaration")
        need(not set(d[0]) & set(".(),⟨⟩"), "mark in a choice name")
    s = lst(doc["selection"], 3, "selection")
    need(isstr(s[0]) and isstr(s[1]) and isnat(s[2]), "selection")
    pr = doc["program"]
    closed(pr, "definitions entry", "program")
    need(isinstance(pr["definitions"], dict) and isstr(pr["entry"]), "program")
    P.defs = {n: check_definition(n, d, P.profile == "x-put-pair")
              for n, d in pr["definitions"].items()}
    P.entry = pr["entry"]
    need(P.entry in P.defs, "entry")
    e = P.defs[P.entry]
    need(e.rules is None and len(e.params) == 1, "entry definition")
    P.literals = []
    for d in P.defs.values():
        for node in d.sites.values():
            if node[0] == "literal":
                need(node[1] in P.entries, "literal label")
                P.literals.append(node[1])
            elif node[0] == "call":
                need(node[1] in P.defs, "unknown definition")
                need(len(node[2]) == len(P.defs[node[1]].params), "call arity")
    sch = c["schedule"]
    P.schedule = None
    if sch != "no-external-interruption":
        closed(sch, "selection after cause", "schedule")
        t = lst(sch["selection"], 3, "schedule selection")
        need(isstr(t[0]) and isstr(t[1]) and isnat(t[2]) and t[2] >= 1, "schedule selection")
        need(sch["after"] in ("before-quote", "hold", "commit"), "schedule after")
        need(isstr(sch["cause"]), "schedule cause")
        if t[1] == "entry":
            need(t[0] == P.entry, "schedule target")
        else:
            need(t[0] in P.defs and t[1] in P.defs[t[0]].sites, "schedule target")
            need(P.defs[t[0]].sites[t[1]][0] not in ("let", "case_of"), "structural target")
        P.schedule = ((t[0], t[1]), t[2], sch["after"], sch["cause"])
    return P


# ---------------------------------------------------------------- grounds and B14

AMBIG = -1


def grounds(P):
    out = []
    if len(P.grant) < 2:
        out.append("missing-required-grant")
    if P.input is None:
        out.append("unadmitted-handle")
    res = dict(BUILTIN)
    seen = set()
    for n, cnt in P.decls:
        if n in BUILTIN:
            out.append("built-in-choice-redeclared")
        if n in seen:
            out.append("duplicate-choice-declaration")
        res[n] = AMBIG if n in res else cnt
        seen.add(n)
    P.choices = res
    # root paths, by counting over the acyclic pool
    visits, outside, ranged = {}, {}, {}
    for l in P.order:
        e = P.entries[l]
        k = kids(e)
        visits[l] = 1 + sum(visits[c] for c in k)
        outside[l] = sum(outside[c] for c in k)
        ranged[l] = sum(ranged[c] for c in k)
        if e[0] == "c":
            r = res.get(e[1])
            outside[l] += r != AMBIG and r != e[2]
            ranged[l] += e[3] >= e[2]
    roots = list(P.literals) + ([P.input] if P.input is not None else [])
    need(sum(visits[l] for l in roots) <= WALK, "walk bound")
    rooted = set()
    for start in (P.builtin_pool, roots):
        todo = list(start)
        while todo:
            l = todo.pop()
            if l not in rooted:
                rooted.add(l)
                todo.extend(kids(P.entries[l]))
        if start is P.builtin_pool:
            need(len(rooted) <= WALK, "walk bound")
    P.rooted = rooted
    for l in roots + P.builtin_pool:
        out += ["choice-descriptor-outside-program"] * min(2, outside[l])
        out += ["root-case-number-out-of-range"] * min(2, ranged[l])
    a3a = P.profile == "a3a-pair"
    for d in P.defs.values():
        for node in d.sites.values():
            if node[0] == "case":
                r = res.get(node[1])
                if r is None:
                    out.append("undeclared-choice")
                elif r != AMBIG and node[2] >= r:
                    out.append("case-number-out-of-range")
            elif node[0] == "case_of":
                if a3a:
                    out.append("missing-operation-row")
                r = res.get(node[2])
                if r is None:
                    out.append("undeclared-analysis-choice")
                got = set()
                for j, _ in node[3]:
                    if j in got:
                        out.append("duplicate-branch-number")
                    got.add(j)
                    if r is not None and r != AMBIG and j >= r:
                        out.append("branch-number-out-of-range")
                if r is not None and r != AMBIG and node[4] is None:
                    if sum(j < r for j in got) != r:
                        out.append("incomplete-case-coverage")
        if d.rules is not None:
            if a3a:
                out.append("missing-operation-row")
            if not d.rules:
                out.append("empty-rule-definition")
            for pats, _ in d.rules:
                if len(pats) != len(d.params):
                    out.append("rule-head-arity")
                vs, cs = head_vars(pats)
                out += ["duplicate-pattern-variable"] * (len(vs) - len(set(vs)))
                for n, j in cs:
                    r = res.get(n)
                    if r is None:
                        out.append("undeclared-pattern-choice")
                    elif r != AMBIG and j >= r:
                        out.append("pattern-alternative-out-of-range")
    return out


def screen(P):
    """B14: no operand of a primitive (T and I of a put) may end in an analysis."""
    live, todo = {P.entry}, [P.entry]
    while todo:
        d = P.defs[todo.pop()]
        if d.rules is None:
            st = [d.root]
        else:
            st = []
            for pats, body in d.rules:
                st.append(body)
                if all(p[0] == "var" for p in pats):
                    break
        while st:
            node = d.sites[st.pop()]
            k = node[0]
            if k == "call" and node[1] not in live:
                live.add(node[1])
                todo.append(node[1])
            ch = children(node)
            if k in ("prim", "get", "length", "put"):
                for c in ch[:2]:
                    n = d.sites[c]
                    while n[0] == "let":
                        n = d.sites[n[2]]
                    need(n[0] != "case_of", "B14")
                if k == "prim" and ch[0] == ch[1]:
                    ch = ch[:1]
            st.extend(ch)


# ---------------------------------------------------------------- values

class Val:
    """k is "n" (v a natural), "t" (v a list of Val) or "c" (v = name,count,j,payload)."""
    __slots__ = ("k", "v", "ref")

    def __init__(self, k, v, ref):
        self.k, self.v, self.ref = k, v, ref


def h(x):
    return bits(x.v) if x.k == "n" else 1


def catalogue(P):
    vals = {}
    empty = none = None
    for l in P.order:
        if l not in P.rooted:
            continue
        e = P.entries[l]
        if e[0] == "n":
            v = Val("n", e[1], l if e[1] else ["canonical", "natural-zero"])
        elif e[0] == "t":
            v = Val("t", [vals[c] for c in e[1:]], l)
            if len(e) == 1:
                empty = v
        else:
            v = Val("c", (e[1], e[2], e[3], vals[e[4]]), l)
        vals[l] = v
    if empty is None:
        empty = Val("t", [], ["builtin", "empty-tuple"])
    for l, v in vals.items():
        if v.k == "c" and v.v[:3] == ("option", 2, 0) and v.v[3] is empty:
            none = v
    if none is None:
        none = Val("c", ("option", 2, 0, empty), ["builtin", "none"])
    return vals, empty, none


class Incomplete(Exception):
    pass


def render(v):
    if v.k == "n":
        return v.v
    out, size, st = [], 0, [v]
    while st:
        x = st.pop()
        if isinstance(x, str):
            s = x
        elif x.k == "n":
            s = str(x.v)
        elif x.k == "t":
            s = "⟨"
            st.append("⟩")
            for n in range(len(x.v) - 1, -1, -1):
                st.append(x.v[n])
                if n:
                    st.append(",")
        else:
            s = "%s.%d(" % (x.v[0], x.v[2])
            st.append(")")
            st.append(x.v[3])
        out.append(s)
        size += len(s)
        if size > RENDER_LIMIT:
            raise Incomplete()
    return "".join(out)


# ---------------------------------------------------------------- the machine

def paid(p):
    """p = (definition, occurrence, visit, activation, ordinal or None for an origin)"""
    o = {"definition": p[0], "occurrence": p[1], "site": p[0] + "." + p[1],
         "visit": p[2], "activation": p[3]}
    if p[4] is None:
        o["origin"] = "Q-CaseNone"
    else:
        o["commit_ordinal"] = p[4]
    return o


def operand(n, d, child, r):
    val, prov = r
    return {"position": n, "reference": val.ref,
            "site": {"definition": d, "occurrence": child, "site": d + "." + child},
            ("origin" if prov[4] is None else "paid_event"): paid(prov)}


# indices of an operand frame; other frames are tuples that begin with "L", "A", "R"
F_KIND, F_D, F_ACT, F_ENV, F_SITE, F_CH, F_DONE, F_EVENT, F_TEXT = range(9)
PRIMS = ("add", "sub", "compare", "get", "length", "put")


def frame_text(f):
    if f[F_TEXT] is None:
        d, s, ch, done = f[F_D], f[F_SITE], f[F_CH], f[F_DONE]
        n = len(done)
        f[F_TEXT] = dumps({
            "definition": d, "occurrence": s, "site": d + "." + s,
            "activation": f[F_ACT], "position": n + 1, "child": ch[n],
            "completed": [operand(k + 1, d, ch[k], done[k]) for k in range(n)],
            "event": f[F_EVENT]})
    return f[F_TEXT]


class Stop(Exception):
    def __init__(self, member):
        self.member = member


class Machine:
    def __init__(self, P, write):
        self.P, self.write = P, write
        self.vals, self.empty, self.none = catalogue(P)
        self.W0, self.C0 = P.grant["W"], P.grant["C"]
        self.W, self.C = self.W0, self.C0
        self.commits = self.formed = self.acts = self.events = 0
        self.visits, self.avisits = {}, {}
        self.prims = []              # open frames of primitives, outermost first
        self.sch = P.schedule

    def form(self, k, v):
        self.formed += 1
        return Val(k, v, ["formed", self.formed])

    def emit(self, o, put=None):
        """put: the further members of a put line"""
        if put is not None:
            o.update(put)
        t = dumps(o)
        if put is not None and (self.prims or o["phase"] == "HostStop"
                                and not o["fragments"]):
            # raw frame texts; the member sorts between "phase..." neighbours
            fr = '"pending_primitives":[%s]' % ",".join(map(frame_text, self.prims))
            keys = sorted(list(o) + ["pending_primitives"])
            t = "{%s}" % ",".join(
                fr if k == "pending_primitives" else dumps(k) + ":" + dumps(o[k])
                for k in keys)
        self.write(("," if self.events else "") + t)
        self.events += 1

    def step(self, event, d, site, act, args, done=None):
        """One priced event. args: what the event needs. Returns (value, provenance)."""
        key = (d, site)
        visit = self.visits[key] = self.visits.get(key, 0) + 1
        W, C = self.W, self.C
        o = {"activation": act, "event": event, "site": d + "." + site, "visit": visit,
             "balances_before": [W, C], "requested": None, "deficits": None,
             "event_debit": [0, 0], "settled": [W, C], "phase": "HostStop",
             "reference": None}
        put = frs = None
        if event == "put":
            frs = []
            ch = self.P.defs[d].sites[site][1:]
            put = {"source": {"operands": [operand(n + 1, d, ch[n], done[n])
                                           for n in range(3)]},
                   "fragments": frs, "holds_reached": [], "holds_released": [],
                   "holds_consumed": [],
                   "committed_pair": [self.W0 - W, self.C0 - C],
                   "committed_prefix_after": self.commits, "terminal": None}
        sch = self.sch
        after = sch[2] if sch and sch[0] == key and sch[1] == visit else None

        def host(outstanding):
            """interruption of this event: line and end of the run"""
            if put is not None:
                s = {"after": after, "phase": "HostStop", "cause": sch[3],
                     "definition": d, "occurrence": site, "site": d + "." + site,
                     "visit": visit, "committed_prefix": self.commits,
                     "committed_pair": put["committed_pair"],
                     "outstanding_at_stop": outstanding}
                if after != "before-quote":
                    s["scheduled_stage"] = ("after_full_hold" if after == "hold"
                                            else "after_commit")
                put["terminal"] = dict(put["terminal"] or {}, stop=s)
            self.emit(o, put)
            raise Stop({"stop": {"cause": sch[3]}})

        def refuse(phase, axis, requested, deficits):
            o.update(phase=phase, requested=requested, deficits=deficits)
            if put is not None:
                put["terminal"] = {"stop": {
                    "definition": d, "occurrence": site, "site": d + "." + site,
                    "visit": visit, "axis": axis, "phase": phase,
                    "limiting_scope": "serial-root"}}
            self.emit(o, put)
            raise Stop({"stop": {"axis": axis}})

        if after == "before-quote":
            host([0, 0])

        # ---- quote.  sized: work alone is known; make() forms the result at Commit
        sized = False
        check = "WorkCheck"
        c = 0
        none = self.none
        make = lambda: none
        if event in ("entry", "call"):
            w = 1
            make = lambda: None
        elif event in ("literal", "local"):
            w = 1
            make = lambda: args
        elif event == "tuple":
            check = "PairCheck"
            j = len(args)
            w, c = sum(map(h, args)) + j + 1, j + 1
            make = lambda: self.form("t", args)
        elif event == "case":
            check = "PairCheck"
            name, alt, x = args
            w, c = h(x) + 2, 2
            make = lambda: self.form("c", (name, self.P.choices[name], alt, x))
        elif event == "length":
            t = args[0]
            if t.k == "t":
                check = "PairCheck"
                j = len(t.v)
                w, c = 1 + bits(j), bits(j)
                make = lambda: self.form("n", j)
            else:
                w = h(t) + 1
        elif event == "get":
            t, i = args
            if t.k == "t" and i.k == "n":
                w = 2 + bits(i.v)
                if i.v < len(t.v):
                    make = lambda: t.v[i.v]
            else:
                w = h(t) + h(i) + 1
        elif event == "put":
            t, i, v = args
            sized = t.k == "t" and i.k == "n"
            w = h(t) + h(i) + h(v) + 1
            q = {"phase": "Quote"}
            q["operand_headers"] = hs = []
            for n, x in enumerate(args):
                hd = {"access": "operand-header", "phase": "Quote", "position": n + 1,
                      "reference": x.ref, "contribution": h(x),
                      "kind": {"n": "natural", "t": "tuple", "c": "case"}[x.k]}
                if x.k == "n":
                    hd["width"] = bits(x.v)
                hs.append(hd)
            if sized:
                b = bits(i.v)
                w += 3 * (b + 1)
                q["put_price"] = {"index_width": b, "value_contribution": h(v), "work": w}
            q["requested"] = [w, None if sized else 0]
            frs.append(q)
        else:                                   # add, sub, compare
            x, y = args
            if x.k == "n" and y.k == "n":
                a, b = bits(x.v), bits(y.v)
                m, p = max(a, b), bits(2 * (a + b + 2))
                if event == "add":
                    sized = True
                    w = a + b + (m + 1) + 4 * p + 2 * (m + 1)
                elif event == "sub":
                    sized = True
                    w = a + b + a + 4 * p + 2 * (m + 1)
                else:
                    check = "PairCheck"
                    w, c = a + b + 3 + 4 * p + 1 + (2 * m if a == b else 0), 2
                    k = 0 if x.v < y.v else 1 if x.v == y.v else 2
                    make = lambda: self.form("c", ("order", 3, k, self.empty))
            else:
                w = h(x) + h(y) + 1

        # ---- checks
        if sized:
            if w > W:
                if put is not None:
                    frs.append({"phase": "WorkCheck", "affordable": False})
                    refuse("WorkCheck", "work", [w, None], [w - W, None])
                lo, hi = widths(event, a, b)
                dl, dh = max(0, lo - C), max(0, hi - C)
                refuse("WorkCheck", "work", [w, lo if lo == hi else None],
                       [w - W, dl if dl == dh else None])
            if put is None:
                z = x.v + y.v if event == "add" else max(x.v - y.v, 0)
                c = bits(z)
                make = lambda: self.form("n", z)
            else:
                j = len(t.v)
                far = b > bits(j)
                inr = not far and i.v <= j
                c = 1 + 3 * bits(i.v + 1) if inr else 0
                put["holds_reached"].append([w, 0])
                frs.append({"phase": "WorkCheck", "affordable": True})
                frs.append({"phase": "WorkHold", "pair": [w, 0], "unreserved": [W - w, C]})
                frs.append({"phase": "PositionCheck", "tuple": t.ref, "index": i.ref,
                            "arity": j, "in_range": inr, "construction": c,
                            "accesses": [] if far else [
                                {"access": "index-value", "phase": "PositionCheck",
                                 "position": 2, "reference": i.ref, "value": i.v}]})
            if c > C:
                if put is not None:
                    frs.append({"phase": "ConstructionCheck", "affordable": False,
                                "deficit": c - C})
                    frs.append({"phase": "Release", "pair": [w, 0]})
                    put["holds_released"].append([w, 0])
                refuse("ConstructionCheck", "construction", [w, c], [0, c - C])
        else:
            if put is not None:
                frs.append({"phase": "WorkCheck", "affordable": w <= W})
            if w > W or c > C:
                refuse(check, "work" if w > W else "construction", [w, c],
                       [max(0, w - W), max(0, c - C)])

        # ---- full hold
        o["requested"], o["deficits"] = [w, c], [0, 0]
        if put is not None:
            f = {"phase": "FullHold", "pair": [w, c], "unreserved": [W - w, C - c]}
            if sized:
                f["replaces"] = [w, 0]
            frs.append(f)
            put["holds_reached"].append([w, c])
        if after == "hold":
            if put is not None:
                frs.append({"phase": "HostStop", "after": "hold", "cause": sch[3],
                            "outstanding": [w, c]})
                frs.append({"phase": "Release", "pair": [w, c]})
                put["holds_released"].append([w, c])
            host([w, c])

        # ---- stage and commit
        if put is not None and sized and inr:
            new = list(t.v)
            new[i.v:i.v + 1] = [v]
            val = self.form("t", new)
        else:
            val = make()
        self.commits += 1
        prov = (d, site, visit, act, self.commits)
        self.W, self.C = W - w, C - c
        o.update(phase="Commit", event_debit=[w, c], settled=[W - w, C - c],
                 reference=val.ref if val is not None else None)
        if put is not None:
            if sized and inr:
                stage = {"route": "inside" if i.v < j else "end",
                         "header": {"kind": "tuple", "arity": len(val.v)},
                         "base": t.ref, "index": i.v, "placed": v.ref,
                         "reference": val.ref, "accesses": []}
            else:
                stage = {"route": "out-of-range" if sized else "wrong-kind",
                         "result_source": {"kind": "admitted-none", "reference": val.ref},
                         "reference": val.ref, "accesses": []}
            pe = paid(prov)
            frs.append(dict(stage, phase="Stage"))
            frs.append({"phase": "Commit", "debit": [w, c], "paid_event": pe,
                        "publication": stage})
            put["holds_consumed"].append([w, c])
            put["committed_pair"] = [self.W0 - self.W, self.C0 - self.C]
            put["committed_prefix_after"] = self.commits
            put["terminal"] = {"commit": pe}
        if after == "commit":
            host([0, 0])
        self.emit(o, put)
        return val, prov

    def run(self):
        """The projection."""
        proj = {"public_actions": [], "later_readable_state": {}}
        try:
            proj["result"] = render(self.evaluate())
        except Stop as s:
            proj.update(s.member)
        return proj

    def match(self, dn, args):
        """(body, environment) of the first head that fits, else None"""
        for n, (pats, body) in enumerate(dn.rules):
            env = None
            for p, x in zip(pats, args):
                while p[0] == "con":
                    if x.k != "c" or x.v[:3] != (p[1], self.P.choices[p[1]], p[2]):
                        break
                    x = x.v[3]
                    if not p[3]:
                        if x.k != "t" or x.v:
                            break
                        p = None
                        break
                    p = p[3][0]
                if p is not None:
                    if p[0] == "con":
                        break           # this head fails
                    env = ("%s.r%d.%s" % (dn.name, n, p[1]), x, env)
            else:
                return body, env
        return None

    def evaluate(self):
        P, step, prims = self.P, self.step, self.prims
        dn = P.defs[P.entry]
        d = P.entry
        x = self.vals[P.input]
        step("entry", d, "entry", None, None)
        self.acts = act = 1
        env = (d + "." + dn.params[0], x, None)
        site = dn.root
        K = []
        while True:
            # evaluate `site` of definition d in activation act
            node = P.defs[d].sites[site]
            k = node[0]
            ret = None
            if k == "literal":
                ret = step(k, d, site, act, self.vals[node[1]])
            elif k == "local":
                e = env
                while e[0] != node[1]:
                    e = e[2]
                ret = step(k, d, site, act, e[1])
            elif k == "let":
                K.append(("L", d, act, env, site, node[2]))
                site = node[1]
                continue
            elif k == "case_of":
                n = self.avisits[d, site] = self.avisits.get((d, site), 0) + 1
                K.append(("A", d, act, env, site, node, n))
                site = node[1]
                continue
            else:
                ch = children(node)
                if ch:
                    f = ["O", d, act, env, site, ch, [], node[1] if k == "prim" else k, None]
                    if f[F_EVENT] in PRIMS:
                        prims.append(f)
                    K.append(f)
                    site = ch[0]
                    continue
                ret = step(k, d, site, act, [])     # the empty tuple
            # hand `ret` on until something is to be evaluated
            while True:
                if not K:
                    return ret[0]
                f = K[-1]
                k = f[0]
                if k == "R":
                    K.pop()
                    ret = (ret[0], f[1])
                    continue
                d, act, env, site = f[1:5]
                if k == "L":
                    K.pop()
                    env = (d + "." + site, ret[0], env)
                    site = f[5]
                    break
                if k == "A":
                    K.pop()
                    node, x = f[5], ret[0]
                    if x.k == "c" and x.v[:2] == (node[2], P.choices[node[2]]):
                        for n, (j, body) in enumerate(node[3]):
                            if j == x.v[2]:
                                env = ("%s.%s.b%d" % (d, site, n), x.v[3], env)
                                site = body
                                break
                        else:
                            site = node[4]
                        break
                    ret = (self.none, (d, site, f[6], act, None))
                    continue
                done, ch = f[F_DONE], f[F_CH]
                done.append(ret)
                f[F_TEXT] = None
                if len(done) < len(ch):
                    site = ch[len(done)]
                    break
                K.pop()
                ev = f[F_EVENT]
                if ev in PRIMS:
                    prims.pop()
                args = [r[0] for r in done]
                if ev == "case":
                    node = P.defs[d].sites[site]
                    ret = step(ev, d, site, act, (node[1], node[2], args[0]))
                    continue
                ret = step(ev, d, site, act, args, done)
                if ev != "call":
                    continue
                # the call is paid: enter.  If the caller has nothing left to do, the
                # frame below already says which Commit supplies the value.
                if K and K[-1][0] != "R":
                    K.append(("R", ret[1]))
                self.acts += 1
                act = self.acts
                d = P.defs[d].sites[site][1]
                dn = P.defs[d]
                if dn.rules is None:
                    env = None
                    for p, x in zip(dn.params, args):
                        env = (d + "." + p, x, env)
                    site = dn.root
                else:
                    m = self.match(dn, args)
                    if m is None:
                        raise Stop({"failure": {"held": [], "payload": {
                            "definition": d, "arguments": [render(x) for x in args]}}})
                    site, env = m
                break


def widths(event, a, b):
    """least and greatest possible width of a sum or difference (E3-b)"""
    if event == "add":
        return (a + 1, a + 1) if a == b >= 2 else (max(a, b), max(a, b) + 1)
    if a < b:
        return 1, 1
    if a == b:
        return 1, max(1, a - 1)
    if a == b + 1:
        return 1, a
    return a - 1, a


def main():
    out = open(1, "w", encoding="utf-8", newline="\n", closefd=False, buffering=1 << 20)
    for raw in sys.stdin.buffer:
        raw = raw.rstrip(b"\r\n")
        try:
            P = validate(read(raw))
            g = grounds(P)
            need(len(g) < 2, "several grounds")
            if g:
                out.write(dumps({"report": g[0]}) + "\n")
                out.flush()
                continue
            screen(P)
        except Refused as e:
            if "--why" in sys.argv:
                sys.stderr.write("refused: %s\n" % e)
            out.write('{"refused":true}\n')
            out.flush()
            continue
        out.write('{"events":[')
        try:
            p = dumps(Machine(P, out.write).run())
        except Incomplete:
            sys.stderr.write("incomplete: the answer is too long to write\n")
            p = "null"
        out.write('],"projection":%s}\n' % p)
        out.flush()
    out.close()


if __name__ == "__main__":
    sys.setrecursionlimit(200000)       # only for the JSON reader's nesting
    threading.stack_size(512 * 1024 * 1024)
    t = threading.Thread(target=main)
    t.start()
    t.join()
