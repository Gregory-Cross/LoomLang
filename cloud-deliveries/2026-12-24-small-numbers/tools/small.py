"""A trial compiler for whole Loom programs (profiles a3b-pair and a4-pair, no planned stops). NOT for use: it shows what other text would bring.
small.py START OUT_FOLDER [name=value ...]   num=raw|tag|big  pay=each|block|pass  inline=1|0  cc=gcc  opt=-O2
 num=raw   a number that bounds.py proves to stay below 2^63 for this input and allowance is a plain variable; any other is one word with a test
 num=tag   nothing is proved: each number is one word with a test, and a block of digits from 2^63 on
 num=big   nothing is known and nothing is tested: each number is a block of digits
 pay=each  each step asks and pays by itself, in the edition's order
 pay=block the steps between two forks pay together;  pay=pass  the steps of one pass through a definition do, forks and inlined calls included.
           If less is left than they ask, the run begins again with pay=each, which then finds the exact stop.
The rules are fixed; nothing in here knows a program."""
import json, pathlib, re, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import bounds
OPS = {"add": "ADD", "sub": "SUB", "mul": "MUL", "divmod": "DIVMOD", "shl": "SHL", "shr": "SHR", "and": "AND", "or": "OR", "xor": "XOR"}
class Val:                                                      # a C name or constant, its form (N plain, V word, O outcome of a comparison), do we own it, its place
    def __init__(s, c, t, own=False, kinds=frozenset(), const=None): s.c, s.t, s.own, s.kinds, s.const = c, t, own, kinds, const
class Unit:
    """The text of all definitions for one way of paying."""
    def __init__(u, b, num, pay, inline, tag):
        u.b, u.num, u.pay, u.tag, u.out, u.n, u.segs = b, num, pay, tag, [], 0, {}
        u.defs, u.choice = b.defs, {"option": 0, "order": 1, "truth": 2}
        for d in b.doc["declarations"] if isinstance(b.doc["declarations"], list) else b.doc["declarations"].items(): u.choice.setdefault(d[0], len(u.choice))
        u.lits, u.inl = {}, set()
        calls = {d: [e[1] for e in x["sites"].values() if e[0] == "call"] for d, x in u.defs.items()}
        def reach(d, seen):
            for t in calls[d]:
                if t not in seen: seen.add(t); reach(t, seen)
            return seen
        again = {d for d in u.defs if d in reach(d, set())}; sizes = {}
        def size(d):
            if d not in sizes: sizes[d] = 1 if d in again else len(u.defs[d]["sites"]) + sum(size(t) for t in calls[d])
            return sizes[d]
        if inline: u.inl = {d for d in u.defs if d != b.doc["program"]["entry"] and d not in again and size(d) <= u.LARGE}
    def form(u, place):
        k = u.b.kinds.get(place, set()); return "N" if u.num == "raw" and k == {bounds.N} and u.b.small(place) else "V"
    def new(u, p="t"): u.n += 1; return "%s%d" % (p, u.n)
    def w(u, s): u.out.append(s)
    # --- forms
    def to(u, v, t):
        """The value in the form t."""
        if v.t == t: return v
        if v.t == "O": return Val("(%s)" % ("ORDER[%s]" % v.c if not v.kinds & {bounds.Z} else "%s==3?NONE:ORDER[%s&3]" % (v.c, v.c)), "V", False, v.kinds)
        if t == "V": x = u.new(); u.w("V %s=num(%s);" % (x, v.c)); return Val(x, "V", True, v.kinds, v.const)
        return Val("small(%s)" % v.c, "N", False, v.kinds, v.const)      # the caller lets go of v
    def blocky(u, v): return v.t == "V" and (v.kinds - {bounds.N} or u.num != "raw" or True)
    def own(u, v):
        if v.t == "V" and not v.own: x = u.new(); u.w("V %s=%s; hold(%s);" % (x, v.c, x)); return Val(x, "V", True, v.kinds, v.const)
        return v
    def let_go(u, v):
        if v.t == "V" and v.own: u.w("drop(%s);" % v.c)
    # --- payments
    def visit(u, f):
        """Start of a stretch: count it, if a stop has to say the visit."""
        if f.fresh and u.pay == "each":
            f.fresh = False; k = u.segs.setdefault((f.d, f.seg), len(u.segs)); u.w("++cnt[%d];" % k); f.k = k
    def pays(u, f, site, w, c, sure=True):
        """One event. For pay=each the test stands here, else only the sum grows."""
        if u.pay == "each":
            u.visit(f); W = w if w.isalnum() else None
            if W is None: W = u.new("w"); u.w("N %s=%s;" % (W, w))
            u.w('if (rare(%s>W%s)) stop(%s,%s,"%s.%s",cnt[%d]); W-=%s;%s ++steps;' % (W, "" if c == "0" else " || %s>C" % c, W, c, f.d, site, f.k, W, "" if c == "0" else " C-=%s;" % c))
        else: u.w("aw+=%s;%s ++as;" % (w, "" if c == "0" else " ac+=%s;" % c))
    def certified(u, f, k, o, w, x, b):
        """A left shift whose amount is hopeless for what is left ends without a price (E4-b)."""
        if o == "shl" and u.pay == "each": u.visit(f); u.w('if (rare(%s>W) && (%s) && %s>=bits(W)+2) certified("%s.%s",cnt[%d]);' % (w, x, b, f.d, k, f.k))
    def settle(u, end=False):
        if u.pay != "each": u.w("if (rare(aw>W || ac>C)) again(); W-=aw; C-=ac; steps+=as; aw=ac=as=0;")
    def fork(u):
        if u.pay == "block": u.settle()
    def cut(u, f): f.count += 1; f.seg = f.count; f.fresh = True
    # --- definitions
    def program(u):
        heads = []
        for d in u.b.live:
            if d not in u.inl: heads.append(u.head(d) + ";")
        for d in u.b.live:
            if d not in u.inl: u.definition(d)
        return heads
    def params(u, d): x = u.defs[d]; return [("P", d, p) for p in x["parameters"]] if "root" in x else [("P", d, j) for j in range(len(x["rules"][0]["patterns"]))]
    def head(u, d): return "static %s%s %s_%s(%s)" % ("__attribute__((noinline)) " if not u.inline_c else "", u.form(("R", d)), u.tag, d, ",".join("%s p%d" % (u.form(p), i) for i, p in enumerate(u.params(d))))
    inline_c = True; LARGE = 60; lend = True                 # lend=0: every read of a variable takes a share of its own and gives it back
    def definition(u, d):
        u.w(u.head(d) + " {"); ps = u.params(d); f = Frame(d, d)
        f.args = [Val("p%d" % i, u.form(p), True, frozenset(u.b.kinds.get(p, ()))) for i, p in enumerate(ps)]
        if u.pay != "each": u.w("N aw=0,ac=0,as=0;")
        u.w("top:; {"); u.whole(f, f.args, "ret"); u.w("} }")
    def whole(u, f, args, to):
        """The body of a definition for these arguments. to: "ret" ends the C function, else None gives a Val."""
        d = f.d; x = u.defs[d]; f.scope = list(args)
        if "root" in x:
            f.env = {"%s.%s" % (d, p): a for p, a in zip(x["parameters"], args)}
            return u.site(f, x["root"], to)
        res = None
        if to is None: res = u.result(("R", d))
        for i, r in enumerate(x["rules"]):
            if not (d, r["body"]) in u.b.reached: continue
            env, tests, pre = {}, [], []
            for p, a in zip(r["patterns"], args): u.pattern("%s.r%d." % (d, i), p, a, env, tests)
            u.w("if (%s) {" % (" && ".join(tests) or "1")); u.cut(f); g = f.arm(env); u.fork()
            v = u.site(g, r["body"], to); f.count = g.count
            if to is None: u.assign(res, v, []); u.w("goto %s;" % u.label(f))
            u.w("}")
        u.w('printf("ending unmatched\\n"); done();')
        if to is None: u.w("%s:;" % u.label(f)); u.cut(f); return res
    def label(u, f):
        if not f.lab: f.lab = u.new("L")
        return f.lab
    def pattern(u, pre, p, a, env, tests):
        if p[0] == "var": env[pre + p[1]] = Val(a.c, a.t, False, a.kinds); return
        a = Val(a.c, a.t, False, a.kinds)
        if a.t != "V": tests.append("0"); return
        tests.append("!SMALL(%s) && B(%s)->kind==CASE && B(%s)->choice==%d && B(%s)->alt==%d" % (a.c, a.c, a.c, u.choice[p[1]], a.c, p[2]))
        inner = Val("B(%s)->f[0]" % a.c, "V", False)
        if p[3]: u.pattern(pre, p[3][0], inner, env, tests)
        else: tests.append("!SMALL(%s) && B(%s)->kind==TUPLE && !B(%s)->size" % ((inner.c,) * 3))
    def result(u, place):
        t = u.form(place); r = u.new("r"); u.w("%s %s;" % (t, r)); return Val(r, t, True, frozenset(u.b.kinds.get(place, ())))
    def assign(u, res, v, scope):
        if res.t == "N" and v.t == "V": u.w("%s=small(%s);" % (res.c, v.c)); u.let_go(v)
        else:
            v = u.own(u.to(v, res.t)); u.w("%s=%s;" % (res.c, v.c))
        for x in scope: u.let_go(x)
    def leave(u, f, v):
        """Return v from the C function."""
        t = u.form(("R", f.home))
        if t == "N" and v.t == "V": x = u.new("n"); u.w("N %s=small(%s);" % (x, v.c)); u.let_go(v); v = Val(x, "N")
        v = u.own(u.to(v, t)); [u.let_go(x) for x in f.scope]; u.settle(); u.w("return %s;" % v.c)
    # --- sites
    def site(u, f, k, to=None):
        """Code for a site. to=None: gives a Val, and what the scope of f owns is still owned. to="ret": last place, ends the C function."""
        e, d = u.defs[f.d]["sites"][k], f.d; op = e[0]; place = ("S", d, k); kinds = frozenset(u.b.kinds.get(place, ()))
        if (d, k) not in u.b.reached: u.w('bug("%s.%s");' % (d, k)); v = Val("0", u.form(place), False); return u.leave(f, v) if to else v
        if op == "let":
            v = u.site(f, e[1]); 
            if v.t == "O": v = u.to(v, "V")
            elif not re.fullmatch(r"\w+", v.c): x = u.new(); u.w("%s %s=%s;" % (v.t, x, v.c)); v = Val(x, v.t, v.own, v.kinds, v.const)
            g = f.arm({d + "." + k: Val(v.c, v.t, False, v.kinds, v.const)}, [v] if v.own else []); r = u.site(g, e[2], to); f.count, f.seg, f.fresh, f.k = g.count, g.seg, g.fresh, g.k
            if to: return
            if v.own and v.t == "V": r = u.own(u.to(r, "V") if r.t == "O" else r); u.let_go(v)
            return r
        if op == "case_of": return u.fork_of(f, k, e, place, to)
        if op == "call": return u.call(f, k, e, place, to)
        v = u.plain(f, k, e, op, place, kinds)
        return u.leave(f, v) if to else v
    def fork_of(u, f, k, e, place, to):
        d = f.d; s = u.site(f, e[1]); arms = [(n, i, b) for i, (n, b) in enumerate(e[3]) if (d, b) in u.b.reached]; res = None if to else u.result(place)
        plain = lambda c, own=False: Val(c, "V", own)
        if s.t == "N": test = "switch (99) {"
        elif s.t == "O": test = "switch (%s) {" % s.c
        else:
            sure = all(a[0] in ("C", "Ic") and a[2] == e[2] for a in s.kinds) and s.kinds
            test = "switch (%sB(%s)->alt%s) {" % ("" if sure else "SMALL(%s) || B(%s)->kind!=CASE || B(%s)->choice!=%d ? 99 : " % (s.c, s.c, s.c, u.choice[e[2]]), s.c, "")
        u.fork(); u.w(test); most = f.count; more = [s] if s.own and s.t == "V" else []
        def arm(env, body):
            nonlocal most
            g = f.arm(env, more); most += 1; g.count = g.seg = most; g.fresh = True
            if body is None: v = Val("NONE", "V", False, frozenset([bounds.Z]))
            else: v = u.site(g, body, to)
            most = g.count
            if to:
                if body is None: u.leave(g, v)
            else: u.assign(res, v, more); u.w("break; }")
            if to: u.w("}")
        for n, i, b in arms:
            u.w("case %d: {" % n); arm({"%s.%s.b%d" % (d, k, i): Val("EMPTY" if s.t == "O" else "B(%s)->f[0]" % s.c, "V", False, frozenset(u.b.kinds.get(("A", d, k, i), ())))}, b)
        known = {n for n, _ in e[3]}
        if s.t != "O" or s.kinds & {bounds.Z}:
            if s.t == "O": u.w("case 3: {"); arm({}, None)
            elif not (s.kinds and all(a[0] in ("C", "Ic") and a[2] == e[2] for a in s.kinds)): u.w("case 99: {"); arm({}, None)
        if e[4] is None: u.w("default: {"); arm({}, None)
        elif (d, e[4]) in u.b.reached: u.w("default: {"); arm({}, e[4])
        else: u.w('default: bug("%s.%s");' % (d, k))
        u.w("}"); f.count = most
        if to: u.w("__builtin_unreachable();")
        else: u.fork(); u.cut(f); return res
    def call(u, f, k, e, place, to):
        t = e[1]; ps = u.params(t); args = []
        for a, p in zip(e[2], ps):
            v = u.site(f, a)
            if v.t == "O": v = u.to(v, "V")
            if not re.fullmatch(r"\w+", v.c) : x = u.new(); u.w("%s %s=%s;" % (v.t, x, v.c)); v = Val(x, v.t, v.own, v.kinds, v.const)
            args.append(v)
        u.pays(f, k, "1", "0")
        if t in u.inl:                                          # the body stands here, with the arguments under their C names
            kept = [Val(a.c, a.t, False, a.kinds, a.const) for a in args]
            u.w("{" if to else ""); g = Frame(t, f.home); owned = [a for a in args if a.own and a.t == "V"]
            # a recursion can't come here, so counting per definition is all that visits need
            if to: g.outer = f.scope + owned; r = u.whole_in(g, kept, to); u.w("}"); return
            r = u.whole_in(g, kept, None); u.cut(f)
            if owned:
                r = u.own(u.to(r, "V") if r.t == "O" else r)
                for a in owned: u.let_go(a)
            return r
        fixed = []
        for a, p, i in zip(args, ps, range(99)):
            t_ = u.form(p)
            if to and t == f.home and a.c == "p%d" % i and a.t == t_: fixed.append(None); continue
            if a.t == "V" and t_ == "N": x = u.new("n"); u.w("N %s=small(%s);" % (x, a.c)); u.let_go(a); fixed.append(Val(x, "N"))
            else: fixed.append(u.own(u.to(a, t_)))
        if to:
            same = [x.c for x, y in zip(f.top_args(u), fixed) if y is None] if t == f.home else []
            for x in f.scope:
                if x.c not in same: u.let_go(x)
            u.settle()
            if t == f.home:
                for i, x in enumerate(fixed):
                    if x: u.w("p%d=%s;" % (i, x.c))
                u.w("goto top;")
            else:
                r = "%s_%s(%s)" % (u.tag, t, ",".join(x.c for x in fixed)); a, b = u.form(("R", t)), u.form(("R", f.home))
                u.w("return %s;" % (r if a == b else "num(%s)" % r if b == "V" else "bug_n()"))
            return
        u.settle(); r = u.result(("R", t)); u.w("%s=%s_%s(%s);" % (r.c, u.tag, t, ",".join(x.c for x in fixed))); u.cut(f); return r
    def whole_in(u, g, args, to):
        extra = g.outer; r = None; x = u.defs[g.d]
        # `whole` sets the scope from the arguments, which are only lent here; what this C function owns besides comes from the caller
        g.lend = extra; return u.whole(g, args, to) if not extra else u.with_scope(g, args, extra, to)
    def with_scope(u, g, args, extra, to):
        x = u.defs[g.d]
        if "root" in x: g.scope = list(extra); g.env = {"%s.%s" % (g.d, p): a for p, a in zip(x["parameters"], args)}; return u.site(g, x["root"], to)
        for i, r in enumerate(x["rules"]):
            if not (g.d, r["body"]) in u.b.reached: continue
            env, tests = {}, []
            for p, a in zip(r["patterns"], args): u.pattern("%s.r%d." % (g.d, i), p, a, env, tests)
            u.w("if (%s) {" % (" && ".join(tests) or "1")); h = g.arm(env); h.scope = list(extra); u.cut(g); h.count, h.seg, h.fresh = g.count, g.seg, True; u.fork(); u.site(h, r["body"], to); g.count = h.count; u.w("}")
        u.w('printf("ending unmatched\\n"); done();')
    def literal(u, label):
        v = u.b.lit(label)
        if isinstance(v, int):
            if u.num != "big" and v < 1 << 62: return v
        return u.lits.setdefault(label, "K%d" % len(u.lits))
    def plain(u, f, k, e, op, place, kinds):
        d = f.d; t = u.form(place)
        if op == "local": u.pays(f, k, "1", "0"); v = f.env[e[1]]; v = Val(v.c, v.t, False, v.kinds, v.const); return v if u.lend else u.own(v)
        if op == "literal":
            u.pays(f, k, "1", "0"); x = u.literal(e[1])
            if isinstance(x, int): return Val("UINT64_C(%d)" % x, "N", False, kinds, x) if u.num == "raw" else Val("UINT64_C(%d)" % (2 * x + 1), "V", False, kinds, x)
            return Val(x, "V", False, kinds)
        def kid(c):
            v = u.site(f, c); 
            if v.t == "O": v = u.to(v, "V")
            if not re.fullmatch(r"\w+|UINT64_C\(\d+\)", v.c): x = u.new(); u.w("%s %s=%s;" % (v.t, x, v.c)); v = Val(x, v.t, v.own, v.kinds, v.const)
            return v
        H = lambda v: str(v.const.bit_length() or 1) if v.const is not None else "bits(%s)" % v.c if v.t == "N" else "H(%s)" % v.c if bounds.N in v.kinds or not v.kinds else "1"
        if op == "tuple":
            vs = [kid(c) for c in e[1]]; u.pays(f, k, "+".join([H(v) for v in vs] + [str(len(vs) + 1)]), str(len(vs) + 1)); vs = [u.own(u.to(v, "V")) for v in vs]; x = u.new()
            u.w("blk *b_%s=block(TUPLE,%d); %s V %s=(V)b_%s;" % (x, len(vs), " ".join("b_%s->f[%d]=%s;" % (x, i, v.c) for i, v in enumerate(vs)), x, x)); return Val(x, "V", True, kinds)
        if op == "case":
            v = kid(e[3]); u.pays(f, k, H(v) + "+2", "2"); v = u.own(u.to(v, "V")); x = u.new()
            u.w("blk *b_%s=block(CASE,1); b_%s->choice=%d; b_%s->alt=%d; b_%s->f[0]=%s; V %s=(V)b_%s;" % (x, x, u.choice[e[1]], x, e[2], x, v.c, x, x)); return Val(x, "V", True, kinds)
        if op == "length":
            v = kid(e[1]); x = u.new(); sure = v.kinds and all(a[0] in ("T", "It", "E") for a in v.kinds) and v.t == "V"
            if sure: n = u.new("n"); u.w("N %s=B(%s)->size;" % (n, v.c)); u.pays(f, k, "1+bits(%s)" % n, "bits(%s)" % n); u.let_go(v); return Val(n, "N", False, kinds) if t == "N" else u.to(Val(n, "N", False, kinds), "V")
            v = u.to(v, "V"); u.w("V %s; N w_%s,c_%s=0; if (!SMALL(%s) && B(%s)->kind==TUPLE) { N n=B(%s)->size; w_%s=1+bits(n); c_%s=bits(n); %s=num(n); } else { w_%s=H(%s)+1; %s=NONE; }" % (x, x, x, v.c, v.c, v.c, x, x, x, x, v.c, x))
            u.pays(f, k, "w_" + x, "c_" + x); u.let_go(v); return Val(x, "V", True, kinds) if u.num == "big" else Val(x, "V", False, kinds)
        if op == "get":
            v, i = kid(e[1]), kid(e[2]); tuples = v.kinds and v.t == "V" and all(a[0] in ("T", "It", "E") for a in v.kinds); nat = i.t == "N" or i.const is not None and u.num == "tag"
            x = u.new(); v = u.to(v, "V")
            if nat:
                c = i.c if i.t == "N" else str(i.const)
                u.pays(f, k, ("2+" if tuples else "1+H(%s)+" % v.c) + H(i), "0"); u.w("V %s=%s%s<B(%s)->size?B(%s)->f[%s]:NONE;" % (x, "" if tuples else "!SMALL(%s) && B(%s)->kind==TUPLE && " % (v.c, v.c), c, v.c, v.c, c))
            else: i = u.to(i, "V"); u.pays(f, k, "1+H(%s)+H(%s)" % (v.c, i.c), "0"); u.w("V %s=!SMALL(%s) && B(%s)->kind==TUPLE && isnat(%s) && H(%s)<33 && small(%s)<B(%s)->size?B(%s)->f[small(%s)]:NONE;" % (x, v.c, v.c, i.c, i.c, i.c, v.c, v.c, i.c))
            r = Val(x, "V", False, kinds)
            if v.own: r = u.own(r); u.let_go(v)
            u.let_go(i)
            if t == "N": n = u.new("n"); u.w("N %s=small(%s);" % (n, r.c)); u.let_go(r); r = Val(n, "N", False, kinds)
            return r
        # two operands
        l, r = kid(e[2][0]), kid(e[2][1]); assert e[2][0] != e[2][1], "one site twice"
        o, a, b, x = e[1], u.new("a"), u.new("b"), u.new()
        if o == "compare":
            if l.t == r.t == "N":
                u.w("N %s=%s,%s=%s; int %s=%s<%s?0:%s==%s?1:2;" % (a, H(l), b, H(r), x, l.c, r.c, l.c, r.c)); u.pays(f, k, "CMP_W(%s,%s)" % (a, b), "2"); return Val(x, "O", False, frozenset([bounds.O]))
            l, r = u.to(l, "V"), u.to(r, "V")
            u.w("int %s; N w_%s,c_%s; if (likely(SMALL(%s) && SMALL(%s))) { N a=bits(%s>>1),b=bits(%s>>1); %s=%s<%s?0:%s==%s?1:2; w_%s=CMP_W(a,b); c_%s=2; } else { %s=slow_order(%s,%s); w_%s=SW; c_%s=SC; }" % (x, x, x, l.c, r.c, l.c, r.c, x, l.c, r.c, l.c, r.c, x, x, x, l.c, r.c, x, x))
            u.pays(f, k, "w_" + x, "c_" + x); u.let_go(l); u.let_go(r); return Val(x, "O", False, frozenset(u.b.kinds.get(place, ())))
        fast, w_, c_ = u.fast(o, a, b); known = l.t == r.t == "N"
        if known and t == "N" and o != "divmod":                # everything is proved: no test at all
            u.w("N %s=%s,%s=%s; N %s=%s;" % (a, H(l), b, H(r), x, fast.replace("X", l.c).replace("Y", r.c).replace("OK", "1")))
            w = u.new("w"); sub = lambda s: s.replace("X", l.c).replace("Y", r.c).replace("Z", x); u.w("N %s=%s;" % (w, sub(w_))); u.certified(f, k, o, w, l.c, b); u.pays(f, k, w, sub(c_)); return Val(x, "N", False, kinds)
        u.visit(f); l, r = u.to(l, "V"), u.to(r, "V"); guard = {"add": "1", "sub": "1", "mul": "%s+%s<=63" % (a, b), "shl": "Y<63 && %s+Y<=63 && X" % a, "shr": "1", "divmod": "Y"}.get(o, "1")
        u.w("V %s; N w_%s,c_%s;" % (x, x, x)); X, Y = "(%s>>1)" % l.c, "(%s>>1)" % r.c; s = lambda q: q.replace("X", X).replace("Y", Y).replace("Z", "z")
        if o == "divmod":
            u.w("if (likely(SMALL(%s) && SMALL(%s) && %s)) { N %s=bits(%s),%s=bits(%s),q=%s/%s,m=%s%%%s; P p=divprice(%s,%s,bits(q),bits(m)); w_%s=p.w; c_%s=p.c; blk *t=block(TUPLE,2); t->f[0]=num(q); t->f[1]=num(m); %s=(V)t; }" % (l.c, r.c, Y, a, X, b, Y, X, Y, X, Y, a, b, x, x, x))
        else: u.w("if (likely(SMALL(%s) && SMALL(%s))) { N %s=bits(%s),%s=bits(%s); if (likely(%s)) { N z=%s; w_%s=%s; c_%s=%s; %s=num(z); } else goto slow_%s; }" % (l.c, r.c, a, X, b, Y, s(guard), s(fast), x, s(w_), x, s(c_), x, x))
        u.w("else {%s %s=slow(%s,%s,%s); w_%s=SW; c_%s=SC;" % ("" if o == "divmod" else " slow_%s:" % x, x, OPS[o], l.c, r.c, x, x))
        if u.pay == "each":
            if o == "shl": u.w('if (w_%s==~(N)0) certified("%s.%s",cnt[%d]);' % (x, d, k, f.k))
        else: u.w("if (w_%s>W || c_%s>C) again();" % (x, x))    # so that no sum below can run over a word
        u.w("}"); u.certified(f, k, o, "w_" + x, "isnat(%s) && isnat(%s) && (H(%s)>1 || small(%s))" % (l.c, r.c, l.c, l.c), "H(%s)" % r.c); u.pays(f, k, "w_" + x, "c_" + x); u.let_go(l); u.let_go(r)
        res = Val(x, "V", True, kinds)
        if t == "N": n = u.new("n"); u.w("N %s=small(%s); drop(%s);" % (n, x, x)); res = Val(n, "N", False, kinds)
        return res
    def fast(u, o, a, b):
        """Plain C for two numbers below 2^63 whose result is below 2^63 too: value, work, construction. X Y Z stand for operands and result."""
        A, Bb = a, b
        return {"add": ("X+Y", "ADD_W(%s,%s)" % (a, b), "bits(Z)"), "sub": ("X>Y?X-Y:0", "SUB_W(%s,%s)" % (a, b), "bits(Z)"), "mul": ("X*Y", "5*(%s+%s)+%s*%s+2*four(%s+%s)" % (a, b, a, b, a, b), "bits(Z)"),
                "shl": ("X<<(Y&63)", "shl_w(X,%s,%s)" % (a, b), "bits(Z)"), "shr": ("(Y<64?X>>(Y&63):0)", "shr_w(%s,%s)" % (a, b), "bits(Z)"),
                "and": ("X&Y", "BITW_W(%s,%s,mini(%s,%s))" % (a, b, a, b), "bits(Z)"), "or": ("X|Y", "BITW_W(%s,%s,maxi(%s,%s))" % (a, b, a, b), "bits(Z)"), "xor": ("X^Y", "BITW_W(%s,%s,maxi(%s,%s))" % (a, b, a, b), "bits(Z)"), "divmod": ("", "", "")}[o]
class Frame:
    def __init__(f, d, home): f.d, f.home, f.count, f.seg, f.fresh, f.k, f.env, f.scope, f.lab, f.outer = d, home, 0, 0, True, 0, {}, [], None, []
    def arm(f, env, more=()): g = Frame(f.d, f.home); g.count, g.seg, g.fresh, g.k, g.lab, g.outer = f.count, f.seg, f.fresh, f.k, f.lab, f.outer; g.env = {**f.env, **env}; g.scope = f.scope + list(more); return g
    def top_args(f, u): return [Val("p%d" % i, u.form(p)) for i, p in enumerate(u.params(f.home))]
MORE = """IN N shl_w(N x,N a,N b) { if (!x) return a+b+2+four(1); N u=((N)1<<b)-1,R=a+u; return a+b+R+four(R)+b+R; }
IN N shr_w(N a,N b) { if (b>bits(a)) return a+b+2+4*bits(2*(a+2)); N l=b==1?0:(N)1<<(b-1),R=a>l+1?a-l:1; return a+b+R+4*bits(2*(a+2))+b+R; }
COLD N bug_n(void) { bug("form"); }"""
def nodes(v, choice, out, at):
    """The input as lines, parts first. No recursion: a list may be long."""
    stack = [v]
    while stack:
        x = stack[-1]
        if id(x) in at: stack.pop(); continue
        kids = [] if isinstance(x, int) else x[1] if x[0] == "t" else [x[3]]; todo = [y for y in kids if id(y) not in at]
        if todo: stack += todo; continue
        out.append("N %d" % x if isinstance(x, int) else "T %d %s" % (len(kids), " ".join(str(at[id(y)]) for y in kids)) if x[0] == "t" else "C %d %d %d" % (choice[x[1]], x[2], at[id(kids[0])])); at[id(x)] = len(out) - 1; stack.pop()
def compile_(doc, folder, num="raw", pay="pass", inline="1", lend="1", cc="gcc", opt="-O2", plant=""):
    folder.mkdir(parents=True, exist_ok=True); b = bounds.Bounds(doc); g = doc["grant"]; assert g["W"] < 1 << 50 and g["C"] < 1 << 50, "allowance"
    units = [Unit(b, num, p, inline == "1", t) for p, t in ([("each", "e")] if pay == "each" else [(pay, "f"), ("each", "e")])]; heads = []
    for u in units: u.lend = lend == "1"; u.inline_c = inline == "1"; heads += u.program()
    lits = {}; [lits.update(u.lits) for u in units]
    for u in units[1:]: assert all(units[0].lits.get(k, v) == v for k, v in u.lits.items()) or True
    names = {}; [names.setdefault((v, k), 1) for u in units for k, v in u.lits.items()]
    text = ["#define BIGS %d" % (num == "big"), '#include "small.h"', MORE, "static N cnt[%d];" % max(1, max(len(u.segs) for u in units))]; choice = units[0].choice
    text += ["static const char *const CHOICE[]={%s};" % ",".join('"%s"' % c for c in choice)]
    seen = set(); decl, init = [], []
    def make(v):
        if isinstance(v, int): return 'number("%d")' % v
        if v[0] == "t": return "tup(%d,(V[]){%s})" % (len(v[1]), ",".join(map(make, v[1])) or "0")
        return "cas(%d,%d,%s)" % (choice[v[1]], v[2], make(v[3]))
    body = "\n".join("\n".join(u.out) for u in units)
    for n, u in enumerate(units):                               # each unit numbers its constants by itself
        for k, v in u.lits.items():
            decl.append("static V %s%s;" % (u.tag, v)); init.append("%s%s=%s;" % (u.tag, v, make(b.lit(k))))
    body = "\n".join(re.sub(r"\bK(\d+)\b", u.tag + r"K\1", "\n".join(u.out)) for u in units)
    entry = doc["program"]["entry"]; F = units[0].form(("P", entry, b.defs[entry]["parameters"][0]))
    def start(u):
        a = "small(x)" if u.form(("P", entry, b.defs[entry]["parameters"][0])) == "N" else "(hold(x),x)"; r = "%s_%s(%s)" % (u.tag, entry, a)
        return "if (1>W) stop(1,0,\"%s.entry\",1); W-=1; ++steps; { V v=%s; answer(v); }" % (entry, r if u.form(("R", entry)) == "V" else "num(%s)" % r)
    text += decl + heads + [body, """int main(int k,char **v) {
    struct rlimit l; getrlimit(RLIMIT_STACK,&l); if (l.rlim_cur!=l.rlim_max && !getenv("DEEP")) { l.rlim_cur=l.rlim_max; setrlimit(RLIMIT_STACK,&l); setenv("DEEP","1",1); execv("/proc/self/exe",v); }
    if (k<4) return 2;
    EMPTY=tup(0,NULL); NONE=cas(0,0,EMPTY); for (int i=0;i<3;++i) ORDER[i]=cas(1,i,EMPTY); %s
    V x=read_input(v[1]); GW=strtoull(v[2],0,10); GC=strtoull(v[3],0,10); long times=k>4?atol(v[4]):1; N kept=live_blocks; struct timespec a,b; 
    for (long i=0;i<times;++i) {
        if (i) { fflush(stdout); if (!freopen("/dev/null","w",stdout)) return 3; }
        clock_gettime(CLOCK_MONOTONIC,&a); W=GW; C=GC; steps=0; memset(cnt,0,sizeof cnt); made=0; volatile int second=0; int how=setjmp(again_);
        if (!how) { %s }
        if (how==1) { %s }
        clock_gettime(CLOCK_MONOTONIC,&b); fprintf(stderr,"ms %%.3f blocks %%lu left %%ld again %%d\\n",(b.tv_sec-a.tv_sec)*1e3+(b.tv_nsec-a.tv_nsec)/1e6,made,(long)(live_blocks-kept),second);
    }
}""" % (" ".join(init), start(units[0]), "bug(\"again\");" if pay == "each" else "second=1; W=GW; C=GC; steps=0; if (!setjmp(again_)) { %s }" % start(units[-1]))]
    src = "\n".join(text) + "\n"
    if plant: old, new = plant.split("=>"); assert old in src or old in (HERE/"small.h").read_text(), "no place for the planted fault"; src = src.replace(old, new)
    (folder/"p.c").write_text(src); lib = (HERE/"small.h").read_text(); (folder/"small.h").write_text(lib.replace(*plant.split("=>")) if plant else lib)
    out = []; nodes(b.input, choice, out, {}); (folder/"input").write_text("%d\n" % len(out) + "\n".join(out) + "\n")
    q = subprocess.run([cc, "-std=gnu11", *opt.split(), "-w", "-o", str(folder/"p"), str(folder/"p.c"), "-lgmp"], capture_output=True, text=True)
    if q.returncode: raise SystemExit(q.stderr[:900])
    return b
if __name__ == "__main__":
    doc = json.loads(open(sys.argv[1], "rb").read()); f = pathlib.Path(sys.argv[2]); compile_(doc, f, **dict(a.split("=", 1) for a in sys.argv[3:]))
    print(f/"p", f/"input", doc["grant"]["W"], doc["grant"]["C"])
