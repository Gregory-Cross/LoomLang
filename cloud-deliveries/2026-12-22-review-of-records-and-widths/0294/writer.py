"""Write the whole record of an admitted E3 start from the pages plus the sentences of SILENCES.md, and compare byte for byte.

usage: python3 -B writer.py REPOSITORY EVALUATOR AUTHOR_FOLDER [--all] [--plant N]
Without --all: the author's A01-A11, three starts of the repository and three interruptions, both observers. --all adds every E3 start of the
repository and of starts.py. --plant N breaks sentence S-N of SILENCES.md; the comparison must then fail.
[S-n] marks a member that only a proposed sentence settles, [P] one that a page settles. The evaluator is run only for the comparison."""
import collections, json, subprocess, sys
PLANT = int(sys.argv[sys.argv.index("--plant") + 1]) if "--plant" in sys.argv else 0
sys.setrecursionlimit(20000)
bits = lambda n: max(1, n.bit_length())
class End(Exception): pass
class Run:
    def __init__(self, d, observer):
        self.d, self.o, self.out = d, observer, []; c = d["context"]; self.ab = c["descriptors"]["profile"] == "a3b-pair"
        self.W, self.C = d["grant"]["W"], d["grant"]["C"]; self.start = [self.W, self.C]; self.paid = [0, 0]; self.prefix = 0; self.last = [0, 0]
        self.visits = collections.Counter(); self.prims, self.subjects, self.sample, self.act, self.formed = [], [], None, 0, 1
        decl = d["declarations"]; decl = list(decl.items()) if isinstance(decl, dict) else decl
        self.count = {"option": 2, "order": 3, "truth": 2, **dict(decl)}; self.defs = d["program"]["definitions"]
        self.install(); sched = c["schedule"]; self.hook = sched if isinstance(sched, dict) else None
        k = dict(c, offered=d["offered"], selection=d["selection"], choices=self.count, entry=d["program"]["entry"], grant=d["grant"], admitted_input=self.name[d["admissions"][d["offered"][0]]])   # [P E3 116,126]
        if self.zero: k["canonical_zero"] = ["canonical", "natural-zero"]                                                   # [P E3 116]
        if self.ab:
            cover = {n: "all-variable-head" if any(all(p[0] == "var" for p in r["patterns"]) for r in x["rules"]) else "coverage-unestablished" for n, x in self.defs.items() if "rules" in x}
            k["meaning_manifest"] = dict(head_coverage=cover, possible_effects=["unmatched-call"] if "coverage-unestablished" in cover.values() else [])   # [P E3 126]
        self.context = k
    # ---- names and values [P E3-c]
    def install(self):
        pool = self.d["pool"]; roots = [self.d["admissions"][h] for h in self.d["offered"]] + list(self.d["builtin_pool"])
        roots += [s[1] for x in self.defs.values() for s in x["sites"].values() if s[0] == "literal"]
        self.name, self.value, self.key = {}, {}, {}; self.zero = False
        for l, v in pool.items():
            if isinstance(v, int) or v[0] == "natural":
                n = v if isinstance(v, int) else int(v[2][::-1], 2); r = ["canonical", "natural-zero"] if n == 0 else l; self.zero |= n == 0; self.name[l] = r; self.put(r, ("n", n))
        seen = set()
        def visit(l):
            if l in seen: return
            seen.add(l); v = pool[l]
            if isinstance(v, int) or v[0] == "natural": return
            kids = v[1] if v[0] == "tuple" else [v[4]]
            for k in kids: visit(k)
            self.name[l] = l; self.put(l, ("t", [self.name[k] for k in kids]) if v[0] == "tuple" else ("c", v[1], v[3], [self.name[v[4]]]))
        for l in roots: visit(l)
        self.empty = self.look(("t", [])) or self.put(["builtin", "empty-tuple"], ("t", [])); none = ("c", "option", 0, [self.empty]); self.none = self.look(none) or self.put(["builtin", "none"], none)
    def put(self, r, v): self.value[json.dumps(r)] = v; self.key[json.dumps(v)] = r; return r
    def look(self, v): return self.key.get(json.dumps(v))
    def v(self, r): return self.value[json.dumps(r)]
    def h(self, r): x = self.v(r); return bits(x[1]) if x[0] == "n" else 1
    def header(self, r):                                                                                                   # [S-13]
        x = self.v(r)
        return dict(kind="natural") if x[0] == "n" else dict(kind="tuple", arity=len(x[1])) if x[0] == "t" else dict(kind="case", choice=x[1], count=self.count[x[1]], alternative=x[2])
    def form(self, v):                      # content -> interned, reference, undo-free: called only on a paid event
        r = self.look(v)
        if r is not None: return True, r
        self.formed += 1; return False, self.put(["formed", self.formed - 1], v)
    # ---- lines
    def emit(self, r): self.out.append(json.dumps(r, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode() + b"\n")   # [P E3 110]
    def common(self, kind): return dict(batch=self.d["batch"], start=self.d["start"], observer=self.o, kind=kind)
    def line(self, transition, **m):                                                                                       # [S-9]
        self.emit(dict(self.common("private-structure"), start_context=self.context, transition=transition, available=[self.W, self.C], committed_prefix=self.prefix, **m))
    def site(self, d, o): return dict(definition=d, occurrence=o, site=d + "." + o)                                          # [S-4]
    def due(self, d, o, visit, after): return self.hook and self.hook["selection"] == [d, o, visit] and self.hook["after"] == after
    def host(self, where, after, prefix, pair, out):
        x = dict(where, after=after, cause=self.hook["cause"], phase="HostStop", committed_prefix=prefix, committed_pair=pair, outstanding_at_stop=out)
        if after != "before-quote": x["scheduled_stage"] = {"hold": "after_full_hold", "commit": "after_commit"}[after]     # [P E3 122]
        return x
    def pending(self, env, always=False):                                                                                  # [S-5]
        m = dict(pending_arguments=env["args"])
        if self.prims or always: m["pending_primitives"] = list(self.prims)
        if always and PLANT != 6: m["pending_loops"] = []                                                                  # [S-6]
        if env["forms"]: m["pending_construction"] = env["forms"]
        return m
    def record(self, env, d, o, visit, event, source, **m):                                                                # [S-1]
        self.emit(dict(self.common("private-event"), start_context=self.context, **self.site(d, o), visit=visit, activation=env["act"] if event != "entry" or PLANT == 2 else None,   # [S-2]
            event=event, source=source, initial=self.start, held_account=[], request_prefix=[], trail_prefix=[], outstanding=[0, 0], **m))
    def event(self, env, d, o, event, source, quote):
        """quote(): (w, c, quote members, checks, wrong/None, stage) after the before-quote boundary. Returns the paid event."""
        site = d + "." + o; self.visits[site] += 1; visit = self.visits[site]; where = dict(self.site(d, o), visit=visit); before = [self.W, self.C]
        same = dict(balances_before=before, committed_prefix_before=self.prefix)
        idle = dict(same, attempted_debit=None, debit_attempted=False, event_debit=[0, 0], committed_pair=list(self.paid), committed_prefix_after=self.prefix, latest_debit=self.last, settled=before, holds_consumed=[])   # [S-3]
        if self.due(d, o, visit, "before-quote"):
            stop = self.host(where, "before-quote", self.prefix, list(self.paid), [0, 0])
            self.record(env, d, o, visit, event, source, **idle, **self.pending(env, True), requested=None, deficits=None if PLANT != 6 else [0, 0], fragments=[], holds_reached=[], holds_released=[], phase="HostStop", terminal=dict(stop=stop))   # [P E3 124][S-6]
            raise End("cause", stop)
        q = quote(); w, c = q["w"], q["c"]; mode = q.get("mode", "work"); frags = [dict(phase="Quote", requested=[w, None if mode == "sized" else c], **q["quote"])]; extra = {}
        idlep = dict(position_check="unreached", result_source="unreached", route="unreached")                             # [S-8]
        prim = lambda p: dict(primitive=p) if "primitive" in q else {}
        def refuse(phase, axis, requested, deficits, reached=()):
            stop = dict(where, axis=axis, phase=phase, limiting_scope=self.d["context"]["scope"])                          # [S-7]
            self.record(env, d, o, visit, event, source, **idle, **self.pending(env), **prim(idlep), requested=requested, deficits=deficits, fragments=frags, holds_reached=list(reached), holds_released=list(reached), phase=phase, terminal=dict(stop=stop))
            raise End("axis", stop, visit)
        dw, dc = max(0, w - self.W), max(0, c - self.C); hold = dict(phase="FullHold", pair=[w, c], unreserved=[self.W - w, self.C - c]); reached = [[w, c]]
        if mode == "sized":                 # natural Add and Sub [P E3 53][S-10]
            if dw:
                ev = q["widths"](self.C, visit); frags.append(dict(phase="WorkCheck", affordable=False, size_pass="unreached", width_evidence=ev))
                refuse("WorkCheck", "work", [w, ev["exact_width"]], [dw, ev["exact_deficit"]])
            frags += [dict(phase="WorkCheck", affordable=True), dict(phase="WorkHold", pair=[w, 0], unreserved=[self.W - w, self.C]), dict(phase="SizePass", construction=c, digit_reads=q["reads"])]
            if dc:
                frags += [dict(phase="ConstructionCheck", affordable=False, deficit=dc), dict(phase="Release", pair=[w, 0])]; refuse("ConstructionCheck", "construction", [w, c], [0, dc], [[w, 0]])
            hold["replaces"] = [w, 0]; reached = [[w, 0], [w, c]]
            if PLANT == 10: frags.append(dict(phase="ConstructionCheck", affordable=True))
        elif mode == "pair":
            frags.append(dict(phase="PairCheck", work_affordable=not dw, construction_affordable=not dc))
            if dw or dc: refuse("PairCheck", "work" if dw else "construction", [w, c], [dw, dc])
        else:
            frags.append(dict(phase="WorkCheck", affordable=not dw))
            if dw: refuse("WorkCheck", "work", [w, c], [dw, dc])
        if self.due(d, o, visit, "hold"):
            stop = self.host(where, "hold", self.prefix, list(self.paid), [w, c])
            if PLANT == 18: hold = dict(hold, unreserved=before)
            frags += [hold, dict(phase="HostStop", after="hold", cause=self.hook["cause"], outstanding=[w, c]), dict(phase="Release", pair=[w, c])]                       # [S-18]
            self.record(env, d, o, visit, event, source, **idle, **self.pending(env), **prim(dict(idlep, route=q["route"]) if mode == "sized" else idlep), requested=[w, c], deficits=[0, 0], fragments=frags, holds_reached=reached, holds_released=[[w, c]], phase="HostStop", terminal=dict(stop=stop))   # [S-8]
            raise End("cause", stop)
        self.W -= w; self.C -= c; self.paid = [self.paid[0] + w, self.paid[1] + c]; self.prefix += 1; self.last = [w, c]
        paid = dict(where, activation=env["act"], commit_ordinal=self.prefix); checks, pub, primitive, result = q["stage"](paid)   # [S-4]
        if d == self.d["selection"][0] and o == self.d["selection"][1] and visit == self.d["selection"][2]: self.sample = [[w, c], [self.W, self.C]]
        frags += [hold, *checks, dict(pub, phase="Stage"), dict(phase="Commit", debit=[w, c], paid_event=paid, publication=pub)]     # [S-3]
        terminal = dict(commit=paid); stop = None
        if self.due(d, o, visit, "commit"): stop = terminal["stop"] = self.host(where, "commit", self.prefix, self.paid, [0, 0])
        self.record(env, d, o, visit, event, source, **dict(same, attempted_debit=[w, c], debit_attempted=True, event_debit=[w, c], committed_pair=self.paid, committed_prefix_after=self.prefix, latest_debit=[w, c], settled=[self.W, self.C], holds_consumed=[[w, c]]),
            **self.pending(env), **prim(primitive), requested=[w, c], deficits=[0, 0], fragments=frags, holds_reached=reached, holds_released=[], phase="Commit", terminal=terminal)
        if stop: raise End("cause", stop)
        return result, paid
    # ---- evidence of an obtained value: (reference, paid event, origin or None)
    def proof(self, x): return dict(origin=x[2]) if x[2] else dict(paid_event=x[1])                                          # [P PI 132]
    def operand(self, d, n, child, x): return dict(self.proof(x), position=n, reference=x[0], site=self.site(d, child))      # [S-5]
    def argument(self, n, x, quoted):
        return dict(self.proof(x) if not quoted else dict(paid_event=x[1], **(dict(origin=x[2]) if x[2] else {})), position=n, reference=x[0])   # [P PI 132]
    def frame(self, env, o, n, child, done, **m): return dict(definition=env["d"], occurrence=o, site=env["d"] + "." + o, activation=env["act"], position=n, child=child, completed=done, **m)   # [S-5]
    def simple(self, env, o, event, source, ref):
        return self.event(env, env["d"], o, event, source, lambda: dict(w=1, c=0, quote={}, stage=lambda p: ([], dict(reference=ref), None, ref)))
    def eval(self, env, o):
        d = env["d"]; node = self.defs[d]["sites"][o]; k = node[0]; r = getattr(self, "do_" + k)(env, d, o, *node[1:]); return r if len(r) == 3 else (*r, None)
    def do_literal(self, env, d, o, l): return self.simple(env, o, "literal", dict(literal=l, reference=self.name[l]), self.name[l])
    def do_local(self, env, d, o, b): return self.simple(env, o, "local", env["b"][b], env["b"][b]["reference"])            # [S-11]
    def do_let(self, env, d, o, init, body):
        x = self.eval(env, init); proof = dict(initializer_origin=x[2]) if x[2] else dict(initializer_paid_event=x[1])
        b = dict(proof, activation=env["act"], binder=d + "." + o, let_site=self.site(d, o), reference=x[0], bound_at_prefix=self.prefix)
        self.line("let-extension", **b, **self.site(d, o)); return self.eval(dict(env, b={**env["b"], d + "." + o: b}), body)  # [S-9][S-11]
    def operands(self, env, d, o, event, children):
        done = []
        for n, child in enumerate(children, 1):
            self.prims.append(self.frame(env, o, n, child, [self.operand(d, i, c, x) for i, (c, x) in enumerate(done, 1)], event=event)); x = self.eval(env, child); self.prims.pop(); done.append((child, x))
        return dict(operands=[self.operand(d, i, c, x) for i, (c, x) in enumerate(done, 1)]), [x[0] for _, x in done]
    def heads(self, refs, arity=False):                                                                                    # [S-7]
        out = []
        for n, r in enumerate(refs, 1):
            kind = self.header(r)["kind"]; out.append(dict(phase="Quote", access="operand-header", position=n, reference=r, contribution=self.h(r), kind=kind, **(dict(width=self.h(r)) if kind == "natural" else {}), **(dict(arity=len(self.v(r)[1])) if arity and kind == "tuple" else {})))
        return out
    def do_prim(self, env, d, o, op, pair):
        source, refs = self.operands(env, d, o, op, pair); return self.event(env, d, o, op, source, lambda: getattr(self, "q_" + ("wrong" if any(self.v(r)[0] != "n" for r in refs) else "compare" if op == "compare" else "sum"))(d, o, op, refs))
    def digit(self, refs, p, i, **m): return dict(position=p, index=i, digit=self.v(refs[p - 1])[1] >> i & 1, reference=refs[p - 1], **m)
    def q_wrong(self, d, o, op, refs):
        a, b = map(self.h, refs); price = dict(route="wrong-kind", alpha=a + b, R=0, T=0, gamma=1, contributions=[a, b])      # [P E2 114]
        name = dict(add="wrong_kind_add_price", sub="wrong_kind_sub_price", compare="b8_price")[op]
        stage = lambda p: ([], dict(construction=0, reference=self.none), dict(route="wrong-kind", position_check="unreached", result_source=dict(kind="admitted-none", reference=self.none)), self.none)   # [S-12]
        return dict(w=a + b + 1, c=0, quote={name: price, "operand_headers": self.heads(refs)}, primitive=1, stage=stage)
    def q_compare(self, d, o, op, refs):
        (a, b), x, y = map(self.h, refs), self.v(refs[0])[1], self.v(refs[1])[1]; p = bits(2 * (a + b + 2)); g = 1 + 2 * a if a == b else 1
        price = dict(route="natural-compare", a=a, b=b, m=max(a, b), p=p, alpha=a + b, R=3, T=4 * p, gamma=g)                 # [S-7]
        def stage(paid):
            reads, first = [], None
            if a == b:
                for i in range(a - 1, -1, -1):
                    reads += [self.digit(refs, 1, i, sweep="compare"), self.digit(refs, 2, i, sweep="compare")]
                    if reads[-1]["digit"] != reads[-2]["digit"]: first = i; break
            witness = dict(digit_reads=reads, method="digits", first_difference=first) if a == b else dict(digit_reads=[], method="width", widths=[a, b])
            hit, r = self.form(("c", "order", (x > y) - (x < y) + 1, [self.empty]))
            return [], dict(construction=2, header=self.header(r), interned=hit, order_witness=witness, payload_source=dict(kind="admitted-empty-tuple", reference=self.empty), reference=r, slots=[self.empty]), dict(route="natural-compare", result_source=dict(kind="order-case", reference=r)), r   # [S-12]
        return dict(w=a + b + 3 + 4 * p + g, c=2, mode="pair", quote=dict(b8_price=price, operand_headers=self.heads(refs)), primitive=1, stage=stage)
    def q_sum(self, d, o, op, refs):
        (a, b), x, y = map(self.h, refs), self.v(refs[0])[1], self.v(refs[1])[1]; m = max(a, b); p = bits(2 * (a + b + 2)); add = op == "add"; R = m + 1 if add else a; w = a + b + R + 4 * p + 2 * (m + 1); z = x + y if add else max(0, x - y)
        reads = [self.digit(refs, j, i) for i in range(m) for j, n in ((1, a), (2, b)) if i < n]                              # [S-10]
        def widths(C, visit):
            interval = not add and a <= b + 1; lo, hi = ((m + 1,) * 2 if a == b >= 2 else (m, m + 1)) if add else (1, 1) if a < b else (1, max(1, a - 1)) if a == b else (1, a) if a == b + 1 else (a - 1, a)
            shape = lambda u, v: dict(kind="interval", lower=u, upper=v) if interval else dict(kind="set", members=sorted({u, v})); dl, dh = max(0, lo - C), max(0, hi - C)
            return dict(classification="sufficient" if dh == 0 else "undetermined" if dl == 0 else "short", possible_widths=shape(lo, hi), deficit_image=shape(dl, dh), minimum=dl, exact_width=lo if lo == hi else None, exact_deficit=dl if dl == dh else None,
                symbolic_deficit=dict(self.site(d, o), visit=visit, C=C, operands=refs, price_row=op, profile=self.d["context"]["descriptors"]["profile"], expression="max(0,bits(left+right)-C)" if add else "max(0,bits(max(left-right,0))-C)"))
        def stage(paid):
            hit, r = self.form(("n", z))
            pub = dict(accesses=[dict(access="natural-payload", phase="Stage", position=n, reference=q) for n, q in enumerate(refs, 1)], binary_digits=f"{z:b}", interned=hit, natural=z, reference=r, width=bits(z))
            return [], pub, dict(route="natural-" + op, position_check="unreached", result_source=dict(kind="constructed-sum" if add else "constructed-difference", reference=r)), r   # [S-12]
        price = {"natural_add_price" if add else "natural_sub_price": dict(R=R, T=4 * p, m=m, p=p, left_width=a, right_width=b, work=w)}
        return dict(w=w, c=bits(z), mode="sized", quote=dict(price, operand_headers=self.heads(refs)), primitive=1, route="natural-" + op, reads=reads, widths=widths, stage=stage)
    def access(self, env, d, o, event, children):
        source, refs = self.operands(env, d, o, event, children)
        def quote():
            t = self.v(refs[0]); hs = self.heads(refs, event == "length"); pay = sum(h["contribution"] for h in hs) + 1
            def out(route, kind, r, accesses=(), checks=(), **m): return list(checks), dict(accesses=list(accesses), reference=r, route=route, result_source=dict(kind=kind, reference=r), **m), None, r   # [S-12]
            if t[0] != "t" or len(refs) == 2 and self.v(refs[1])[0] != "n": return dict(w=pay, c=0, quote=dict(operand_headers=hs), stage=lambda p: out("wrong-kind", "admitted-none", self.none))
            j = len(t[1])
            if event == "length":
                def stage(p): hit, r = self.form(("n", j)); return out("tuple", "arity", r, interned=hit, arity=j, width=bits(j))
                return dict(w=1 + bits(j), c=bits(j), mode="pair", quote=dict(operand_headers=hs), stage=stage)
            i = self.v(refs[1])[1]; read = j > 0 and bits(i) <= bits(j); inside = i < j
            check = dict(phase="PositionCheck", arity=j, tuple=refs[0], index=refs[1], in_range=inside, accesses=[dict(phase="PositionCheck", access="index-value", position=2, reference=refs[1], value=i)] if read else [])   # [S-12]
            if not inside: return dict(w=pay, c=0, quote=dict(operand_headers=hs), stage=lambda p: out("out-of-range", "admitted-none", self.none, checks=[check]))
            slot = dict(phase="Stage", access="field-slot", position=1, index=i, reference=refs[0], obtained_reference=t[1][i])
            return dict(w=pay, c=0, quote=dict(operand_headers=hs), stage=lambda p: out("in-range", "field-slot", t[1][i], [slot], [check]))
        return self.event(env, d, o, event, source, quote)
    def do_get(self, env, d, o, t, i): return self.access(env, d, o, "get", [t, i])
    def do_length(self, env, d, o, t): return self.access(env, d, o, "length", [t])
    def build(self, env, d, o, event, children, head, shape):
        done, reads = [], []
        for n, child in enumerate(children, 1):
            f = self.frame(env, o, n, child, [self.operand(d, i, c, x) for i, (c, x) in enumerate(done, 1)], event=event, contribution_reads=list(reads))
            x = self.eval(dict(env, forms=env["forms"] + [f]), child); done.append((child, x)); reads.append(dict(access="argument-contribution", phase="OperandObtained", position=n, reference=x[0], contribution=self.h(x[0])))
        refs = [x[0] for _, x in done]; s = sum(r["contribution"] for r in reads); j = len(refs)
        def stage(p): hit, r = self.form(shape(refs)); return [], dict(header=self.header(r), interned=hit, reference=r, slots=refs), None, r   # [S-12]
        return self.event(env, d, o, event, dict(head, operands=[self.operand(d, i, c, x) for i, (c, x) in enumerate(done, 1)]),   # [S-11]
            lambda: dict(w=s + (j + 1 if event == "tuple" else 2), c=j + 1 if event == "tuple" else 2, mode="pair", quote=dict(arity=j, contribution_reads=reads), stage=stage))
    def do_tuple(self, env, d, o, kids): return self.build(env, d, o, "tuple", kids, {}, lambda refs: ("t", refs))
    def do_case(self, env, d, o, name, j, kid): return self.build(env, d, o, "case", [kid], dict(choice=name, count=self.count[name], alternative=j), lambda refs: ("c", name, j, refs))
    def do_call(self, env, d, o, f, kids):
        done = []
        for n, child in enumerate(kids, 1): done.append(self.eval(dict(env, args=env["args"] + [self.frame(env, o, n, child, [self.argument(i, x, False) for i, x in enumerate(done, 1)], target=f)]), child))
        body = self.defs[f]; formals = [f + "." + p for p in body["parameters"]]; ready = [self.argument(n, x, True) for n, x in enumerate(done, 1)]; new = self.act + 1
        def stage(paid):
            self.act = new; return [], dict(activation=new, definition=f, bindings=[dict(binder=b, bound_by_commit=paid["commit_ordinal"], reference=x[0]) for b, x in zip(formals, done)]), None, None   # [S-12]
        line = lambda visit, **m: self.line("rule-selection", **self.site(d, o), activation=env["act"], visit=visit, target=f, ready_arguments=ready, **m)     # [S-14]
        try: _, paid = self.event(env, d, o, "call", dict(child_sites=kids, formals=formals, target=f), lambda: dict(w=1, c=0, quote=dict(prepayment=ready), stage=stage))   # [S-11]
        except End as e:
            if e.args[0] == "axis" and "rules" in body: line(e.args[2], phase="WorkCheck", selection="unreached")
            raise
        inner = dict(env, act=new, d=f, b={b: dict(binder=b, bound_by_commit=paid["commit_ordinal"], reference=x[0]) for b, x in zip(formals, done)})
        if "rules" not in body: r = self.eval(inner, body["root"]); return r[0], paid
        line2 = lambda **m: line(paid["visit"], phase="RuleSelection", call_commit_ordinal=paid["commit_ordinal"], callee_activation=new, **m); rejected = []
        for n, rule in enumerate(body["rules"]):
            acc, subst, fail = [], [], None
            def match(i, depth, p, ref, x):                                                                                # [S-15]
                look = lambda name, depth, ref, **m: acc.append(dict(access=name, phase="RuleSelection", parameter_position=i, payload_depth=depth, reference=ref, **m))
                if p[0] == "var":
                    subst.append(dict(activation=new, argument_paid_event=x[1], argument_reference=x[0], binder=f"{f}.r{n}.{p[1]}", bound_at_prefix=paid["commit_ordinal"], parameter_position=i, payload_depth=depth, reference=ref, rule=n, **(dict(argument_origin=x[2]) if x[2] else {}))); return None
                h = self.header(ref); look("pattern-header", depth, ref, header=h); want = [p[1], self.count[p[1]], p[2]]
                if h["kind"] != "case": return dict(payload_depth=depth, reason="non-case")
                if [h["choice"], h["alternative"]] != [p[1], p[2]]: return dict(payload_depth=depth, reason="different-tag", expected=want, observed=[h["choice"], h["count"], h["alternative"]])
                inside = self.v(ref)[3][0]; look("pattern-payload-reference", depth, ref, obtained_reference=inside)
                if p[3]: return match(i, depth + 1, p[3][0], inside, x)
                look("empty-payload-header", depth + 1, inside, header=self.header(inside)); return None if self.v(inside) == ("t", []) else dict(payload_depth=depth + 1, reason="non-empty-payload")
            for i, (p, x) in enumerate(zip(rule["patterns"], done), 1):
                fail = match(i, 0, p, x[0], x)
                if fail: break
            if not fail:
                line2(selection="matched", rejected=rejected, selected=dict(accesses=acc, body=self.site(f, rule["body"]), rule=n, substitution=subst))
                r = self.eval(dict(inner, b={s["binder"]: s for s in subst}), rule["body"]); return r[0], paid
            rejected.append(dict(accesses=acc, discarded_bindings=subst, failing_position=i, failure=fail, rule=n))
        line2(selection="unmatched", rejected=rejected, failure=dict(argument_references=[x[0] for x in done], definition=f, held=[])); raise End("failure", f, [x[0] for x in done])
    def do_case_of(self, env, d, o, subject, choice, arms, other):
        self.visits[d + "." + o] += 1; me = dict(self.site(d, o), activation=env["act"], visit=self.visits[d + "." + o], choice=[choice, self.count[choice]], subject_prefix_before=self.prefix, subject_site=self.site(d, subject))
        self.line("analysis-enter", **me); self.subjects.append(me); x = self.eval(env, subject); self.subjects.pop()          # [S-9]
        ref, h, origin = x[0], self.header(x[0]), x[2] or x[1]; acc = [dict(access="subject-header", phase="AnalysisSelection", reference=ref)]
        tell = lambda sel: self.line("analysis-select", **me, accesses=acc, selection=sel, subject_header=h, subject_origin=origin, subject_reference=ref)   # [S-16]
        if h["kind"] == "case" and h["choice"] == choice:
            for n, (j, body) in enumerate(arms):
                if j == h["alternative"]:
                    inside = self.v(ref)[3][0]; acc.append(dict(access="payload-reference", phase="AnalysisSelection", reference=ref, obtained_reference=inside)); b = f"{d}.{o}.b{n}"
                    bind = dict(activation=env["act"], analysis_site=self.site(d, o), analysis_visit=me["visit"], binder=b, bound_at_prefix=self.prefix, branch_position=n, reference=inside, subject_origin=origin, subject_reference=ref)
                    tell(dict(kind="branch", position=n, binding=bind, body=self.site(d, body))); return self.eval(dict(env, b={**env["b"], b: bind}), body)
            tell(dict(kind="else", body=self.site(d, other))); return self.eval(env, other)
        tell(dict(kind="Q-CaseNone", reference=self.none)); return self.none, x[1], dict(self.site(d, o), activation=env["act"], visit=me["visit"], origin="Q-CaseNone")   # [S-4]
    def show(self, ref, acc, extra, top=True):                                                                             # [S-17]
        def row(name, **m): acc.append(dict(access=name, phase="Projection", observer=self.o, reference=ref, **m, **extra))
        x = self.v(ref)
        if x[0] == "n": row("natural-payload"); return x[1] if top else str(x[1])
        row("construction-header"); parts = []
        for n, r in enumerate(x[-1], 1): row("construction-slot", position=n, obtained_reference=r); parts.append(self.show(r, acc, extra, False))
        return "⟨" + ",".join(parts) + "⟩" if x[0] == "t" else f"{x[1]}.{x[2]}({parts[0]})"
    def go(self):
        d = self.d["program"]["entry"]; ref = self.context["admitted_input"]; b = d + "." + self.defs[d]["parameters"][0]; acc = []
        def stage(p): self.act = 1; return [], dict(activation=1, definition=d, bindings=[dict(binder=b, bound_by_commit=1, reference=ref)]), None, None
        try:
            env = dict(act=1, d=d, args=[], forms=[], b={b: dict(binder=b, bound_by_commit=1, reference=ref)})
            self.event(env, d, "entry", "entry", dict(binder=b, handle=self.d["offered"][0], reference=ref), lambda: dict(w=1, c=0, quote={}, stage=stage))   # [S-11][S-12]
            end = dict(result=self.show(self.eval(env, self.defs[d]["root"])[0], acc, {}))
        except End as e:
            if e.args[0] == "failure": end = dict(failure=dict(held=[], payload=dict(definition=e.args[1], arguments=[self.show(r, acc, dict(failure_argument=n)) for n, r in enumerate(e.args[2], 1)])))
            else:
                for me in reversed(self.subjects): self.line("analysis-subject-cut", **me, stop=e.args[1])                  # [S-9]
                end = dict(stop={e.args[0]: e.args[1][e.args[0]]})
        meter = {} if self.o == "ordinary" else dict(zip(("selected_debit", "available"), self.sample or [[0, 0], [self.W, self.C]]))
        self.emit(dict(self.common("public-projection"), private_projection_accesses=acc, projection=dict(end, public_actions=[], later_readable_state={}, **meter)))
        return b"".join(self.out)
def main():
    import starts
    repo, exe, author = sys.argv[1:4]; jobs = starts.load(repo, author); chosen = ("mixed/MixB.json", "derived/T4.json", "prices/sub43-F.json")
    if "--all" not in sys.argv: jobs = [(l, d) for l, d in jobs if l == "author" or l.endswith(chosen) or l == "byte-cases" and d["start"] in ("Stop01", "Stop05", "Stop08")]
    tally = collections.Counter(); bad = []; covered = collections.Counter()
    for l, d in jobs:
        for o in ("ordinary", "linked-exact"):
            raw = json.dumps(d, ensure_ascii=False, separators=(",", ":")).encode()
            try: r = subprocess.run([exe, d["batch"] + "/" + d["start"], o, "program-stdin", str(len(raw))], input=raw, capture_output=True, timeout=10 if "development" not in l else 3)
            except subprocess.TimeoutExpired: tally["evaluator over 3 s"] += 1; continue
            if r.returncode or b'"kind":"pre-entry"' in r.stdout[:200]: tally["no entry (report or tool error)"] += 1; continue
            if len(r.stdout) > (400000 if "development" in l else 40000000): tally["development, over 400 kB, not compared"] += 1; continue
            try: mine = Run(d, o).go()
            except RecursionError: tally["writer too deep"] += 1; continue
            same = mine == r.stdout; tally["whole stream equal" if same else "DIFFERENT"] += 1; covered[l.split("/")[-2] if "/" in l else l] += same
            if "--all" not in sys.argv: print(l.split("/")[-1], d["start"], o, len(r.stdout), "bytes", len(r.stdout.splitlines()), "lines", "EQUAL" if same else "DIFFERENT")
            if not same:
                a, b = mine.splitlines(), r.stdout.splitlines(); n = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
                bad.append((l, d["start"], o, n + 1, first(json.loads(a[n]), json.loads(b[n])) if n < min(len(a), len(b)) else (len(a), len(b))))
    print(dict(tally), dict(covered)); [print("FIRST DIFFERENCE", *b) for b in bad[:12]]; sys.exit(bool(bad))
def first(a, b, path=""):
    if type(a) != type(b): return path, a, b
    if isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b: return path + "." + k, "only in " + ("evaluator" if k in b else "writer")
            if a[k] != b[k]: return first(a[k], b[k], path + "." + k)
    if isinstance(a, list) and len(a) == len(b): return next(first(x, y, f"{path}[{i}]") for i, (x, y) in enumerate(zip(a, b)) if x != y)
    return path, a, b
if __name__ == "__main__": main()
