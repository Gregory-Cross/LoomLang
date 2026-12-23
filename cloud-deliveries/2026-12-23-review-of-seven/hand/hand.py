"""hand.py : writes hand/starts.jsonl and hand/expected.jsonl (whole records, both observers) from numbers worked out by hand.
Nothing is computed about an operation here: price, widths, digits, ranges and sets are typed. The script only builds the lines."""
import json, sys
from pathlib import Path
here = Path(__file__).resolve().parent
canon = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
Z = ["canonical", "natural-zero"]
# name, op, x, y, W and C left at the event, sched, row, w, c, price, size ranges, stage ranges, result, extra
# a range: (position, first, last, sweep). S: ("set",..) ("interval",lo,hi) ("point",p,lo,hi)
def P(R, T, g, p): return dict(R=R, T=T, gamma=g, p=p)
bothup = lambda s, a, b: [(1, 0, a, s), (2, 0, b, s)]
C1 = [
 ("mul-5-6","mul",5,6,82,5,None,"mul.natural",82,5,3,3,P(6,40,30,5),bothup("column",2,2),bothup("column",2,2),"11110",{}),
 ("mul-0-7","mul",0,7,60,4,None,"mul.natural",54,1,1,3,P(4,32,14,4),bothup("column",0,2),bothup("column",0,0),"0",{}),
 ("mul-3-3-C","mul",3,3,56,3,None,"mul.natural",56,4,2,2,P(4,32,16,4),bothup("column",1,1),None,None,{}),
 ("mul-1-1-hold","mul",1,1,50,9,"hold","mul.natural",42,1,1,1,P(2,32,6,4),bothup("column",0,0),None,None,{}),
 ("div-13-3","divmod",13,3,130,7,None,"divmod.funded",130,7,4,2,dict(P(8,43,73,5),K=3,L=2),
   [(1,3,0,"dividend"),(2,1,0,"compare"),(2,0,1,"subtract")],[(1,3,0,"dividend"),(2,1,0,"compare"),(2,0,1,"subtract")],("100","1"),{}),
 ("div-2-5","divmod",2,5,55,6,None,"divmod.short",55,6,2,3,dict(P(6,32,12,4),K=1,L=2),None,[(1,1,0,"remainder-emission")],("0","10"),{}),
 ("div-7-0","divmod",7,0,8,3,None,"divmod.zero",8,3,3,1,P(3,0,1,4),None,None,"zero",{}),
 ("div-7-2-W","divmod",7,2,99,5,None,"divmod.funded",100,None,3,2,dict(P(7,35,53,4),K=2,L=2),None,None,None,
   dict(S=("interval",5,7),D=("interval",0,2),cls="undetermined",min=0,ew=None,ed=None,E="3+bits(quotient)+bits(remainder)")),
 ("div-4-4-commit","divmod",4,4,200,20,"commit","divmod.funded",100,5,3,3,dict(P(7,44,43,5),K=1,L=3),
   [(1,2,0,"dividend"),(2,2,0,"compare"),(2,0,2,"subtract")],[(1,2,0,"dividend"),(2,2,0,"compare"),(2,0,2,"subtract")],("1","0"),{}),
 ("shl-5-2","shl",5,2,40,5,None,"shl.natural",40,5,3,2,P(6,20,9,5),[(2,1,0,"amount")],[(1,0,2,"copy")],"10100",{}),
 ("shl-0-3","shl",0,3,30,1,None,"shl.natural",30,1,1,2,P(4,16,7,4),[(2,1,0,"amount"),(1,0,0,"zero-test")],[],"0",{}),
 ("shl-1-4-cert","shl",1,4,1,0,None,"shl.natural",None,None,1,3,None,None,None,None,
   dict(S=("point",1,dict(minus=0,plus=1,power=2),dict(minus=1,plus=1,power=3)),D=("point",1,dict(minus=0,plus=1,power=2),dict(minus=1,plus=1,power=3)),
        cls="short",min=1,ew=None,ed=None,E="bits(left<<right)",cert=2)),
 ("shl-1-1-hold","shl",1,1,24,2,"hold","shl.natural",24,2,1,1,P(2,16,4,4),[(2,0,0,"amount"),(1,0,0,"zero-test")],None,None,{}),
 ("shl-3-1-C","shl",3,1,27,2,None,"shl.natural",27,3,2,1,P(3,16,5,4),[(2,0,0,"amount")],None,None,{}),
 ("shr-13-2","shr",13,2,28,2,None,"shr.natural",28,2,4,2,P(2,16,4,4),[(2,1,0,"amount")],[(1,2,3,"copy")],"11",{}),
 ("shr-1-2-far","shr",1,2,17,1,None,"shr.natural",17,1,1,2,P(1,12,1,3),"far",[],"0",{}),
 ("shr-255-7-W","shr",255,7,41,1,None,"shr.natural",42,None,8,3,P(4,20,7,5),None,None,None,
   dict(S=("interval",1,4),D=("interval",0,3),cls="undetermined",min=0,ew=None,ed=None,E="bits(left>>right)")),
 ("shr-6-1-before","shr",6,1,99,9,"before-quote","shr.natural",None,None,3,1,None,None,None,None,{}),
 ("shr-5-none","shr",5,None,5,0,None,"shr.wrong-kind",5,0,3,1,None,None,None,None,{}),
 ("and-12-10","and",12,10,37,4,None,"and.natural",37,4,4,4,P(4,20,5,5),[(1,3,3,"column"),(2,3,3,"column")],bothup("column",3,3),"1000",{}),
 ("and-5-2","and",5,2,26,1,None,"and.natural",26,1,3,2,P(2,16,3,4),[(1,1,0,"column"),(2,1,0,"column")],bothup("column",0,0),"0",{}),
 ("and-1-1-hold","and",1,1,21,1,"hold","and.natural",21,1,1,1,P(1,16,2,4),bothup("column",0,0),None,None,{}),
 ("or-4-1","or",4,1,27,3,None,"or.natural",27,3,3,1,P(3,16,4,4),[(1,2,2,"column")],bothup("column",2,0),"101",{}),
 ("or-4-1-C","or",4,1,27,2,None,"or.natural",27,3,3,1,P(3,16,4,4),[(1,2,2,"column")],None,None,{}),
 ("or-0-0-commit","or",0,0,21,1,"commit","or.natural",21,1,1,1,P(1,16,2,4),bothup("column",0,0),bothup("column",0,0),"0",{}),
 ("xor-6-3","xor",6,3,28,3,None,"xor.natural",28,3,3,2,P(3,16,4,4),[(1,2,2,"column")],bothup("column",2,1),"101",{}),
 ("xor-9-9","xor",9,9,37,1,None,"xor.natural",37,1,4,4,P(4,20,5,5),[(1,3,0,"column"),(2,3,0,"column")],bothup("column",0,0),"0",{}),
 ("xor-3-2-W","xor",3,2,24,0,None,"xor.natural",25,None,2,2,P(2,16,3,4),None,None,None,
   dict(S=("interval",1,1),D=("interval",1,1),cls="short",min=1,ew=1,ed=1,E="bits(left^right)")),
]
KIND = dict(mul="constructed-product", divmod="formed-tuple", shl="constructed-shift", shr="constructed-shift")
KIND["and"] = KIND["or"] = KIND["xor"] = "constructed-bits"
def shape(s):
    if s[0] == "point": return dict(kind="point-interval", point=s[1], lower=s[2], upper=s[3])
    if s[0] == "interval": return dict(kind="interval", lower=s[1], upper=s[2])
    return dict(kind="set", members=list(s[1:]))
starts, out = [], []
for (name, op, x, y, W, C, sched, row, w, c, a, b, price, size, stage, res, more) in C1:
    same = x == y                       # equal pool naturals must be one entry: the literal then names x
    pool = {"x": x}; lit = "x" if same else "y"
    if y is None: pool["y"] = ["tuple", []]
    elif not same: pool["y"] = y
    schedule = "no-external-interruption" if not sched else dict(selection=["d", "r", 1], after=sched, cause="k")
    ctx = dict(admission="A", admission_map="M", build="B", descriptors=dict(canonical="K0", hash="H0", profile="a4-pair"), export="b", program="P", schedule=schedule, scope="serial-root")
    G = [W + 3, C]
    doc = dict(admissions={"h": "x"}, batch="HAND", builtin_pool=[], context=ctx, declarations=[], grant=dict(W=G[0], C=G[1]), offered=["h"], pool=pool,
      program=dict(entry="d", definitions=dict(d=dict(parameters=["p"], root="r", sites=dict(a=["local", "d.p"], b=["literal", lit], r=["prim", op, ["a", "b"]])))), selection=["d", "r", 1], start=name)
    starts.append(canon(doc))
    rx = Z if x == 0 else "x"; ry = Z if y == 0 else rx if same else "y"
    for obs in ("ordinary", "linked-exact"):
        sc = dict(ctx, admitted_input=rx, choices=dict(option=2, order=3, truth=2), entry="d", grant=dict(W=G[0], C=G[1]), meaning_manifest=dict(head_coverage={}, possible_effects=[]), offered=["h"], selection=["d", "r", 1])
        if 0 in (x, y): sc["canonical_zero"] = Z
        place = lambda o: dict(definition="d", occurrence=o, site="d." + o)
        paid = lambda o, n: dict(place(o), activation=1, commit_ordinal=n, visit=1)
        def line(o, event, source, n, spent, latest, frags, phase, req, dfc, debit, reached, released, terminal, extra):
            zero = [0, 0]; bef = [G[0] - spent[0], G[1] - spent[1]]; d = debit or zero; tot = [spent[0] + d[0], spent[1] + d[1]]
            return dict(place(o), activation=None if event == "entry" else 1, attempted_debit=debit, balances_before=bef, batch="HAND", committed_pair=tot, committed_prefix_after=n + bool(debit), committed_prefix_before=n,
              debit_attempted=bool(debit), deficits=dfc, event=event, event_debit=d, fragments=frags, held_account=[], holds_consumed=[debit] if debit else [], holds_reached=reached, holds_released=released, initial=G,
              kind="private-event", latest_debit=debit or latest, observer=obs, outstanding=zero, pending_arguments=[], phase=phase, request_prefix=[], requested=req, settled=[bef[0] - d[0], bef[1] - d[1]], source=source,
              start=name, start_context=sc, terminal=terminal, trail_prefix=[], visit=1, **extra)
        L = []
        def read(o, event, source, n, stage_, extra):
            left = G[0] - n - 1
            pub = stage_; f = [dict(phase="Quote", requested=[1, 0]), dict(phase="WorkCheck", affordable=True), dict(phase="FullHold", pair=[1, 0], unreserved=[left, G[1]]), dict(stage_, phase="Stage"), dict(phase="Commit", debit=[1, 0], paid_event=paid(o, n + 1), publication=pub)]
            L.append(line(o, event, source, n, [n, 0], [1, 0] if n else [0, 0], f, "Commit", [1, 0], [0, 0], [1, 0], [[1, 0]], [], dict(commit=paid(o, n + 1)), extra))
        read("entry", "entry", dict(binder="d.p", handle="h", reference=rx), 0, dict(activation=1, bindings=[dict(binder="d.p", bound_by_commit=1, reference=rx)], definition="d"), {})
        frame = lambda ch, pos, done: dict(pending_primitives=[dict(activation=1, child=ch, completed=done, definition="d", event=op, occurrence="r", position=pos, site="d.r")])
        o1 = dict(position=1, reference=rx, site=place("a"), paid_event=paid("a", 2)); o2 = dict(position=2, reference=ry, site=place("b"), paid_event=paid("b", 3))
        read("a", "local", dict(binder="d.p", bound_by_commit=1, reference=rx), 1, dict(reference=rx), frame("a", 1, []))
        read("b", "literal", dict(literal=lit, reference=ry), 2, dict(reference=ry), frame("b", 2, [o1]))
        src = dict(operands=[o1, o2]); f = []; stopat = None
        def rng(l): return [dict(first=p[1], last=p[2], position=p[0], reference=rx if p[0] == 1 else ry, sweep=p[3]) for p in l]
        refused = lambda ax, ph: dict(stop=dict(place("r"), axis=ax, limiting_scope="serial-root", phase=ph, visit=1))
        host = lambda aft, tot, n, outs: dict(place("r"), after=aft, cause="k", committed_pair=tot, committed_prefix=n, outstanding_at_stop=outs, phase="HostStop", visit=1, **({} if aft == "before-quote" else dict(scheduled_stage=dict(hold="after_full_hold", commit="after_commit")[aft])))
        un = dict(position_check="unreached", result_source="unreached", route="unreached")
        ev = lambda *q, extra: L.append(line("r", op, src, 3, [3, 0], [1, 0], f, *q, extra))
        def head(pos, ref, h, tup): return dict(access="operand-header", contribution=h, kind="tuple" if tup else "natural", phase="Quote", position=pos, reference=ref, **({} if tup else dict(width=h)))
        final = None; sample = ([0, 0], [W, C])
        if sched == "before-quote":
            ev("HostStop", None, None, None, [], [], dict(stop=host("before-quote", [3, 0], 3, [0, 0])), extra=dict(pending_loops=[], pending_primitives=[])); final = dict(stop=dict(cause="k"))
        else:
            wrong = row.endswith("wrong-kind"); fl = row in ("divmod.zero", "divmod.short"); sized = not wrong and not fl
            if wrong: e4 = dict(R=0, T=0, alpha=a + b, contributions=[a, b], gamma=1, route=row)
            else:
                e4 = dict(a=a, b=b, alpha=a + b, route=row, **(price or {}))
                if op == "divmod": e4["divisor_classification"] = dict(classification="zero" if y == 0 else "positive", method="zero-mark" if b == 1 else "validated-width", reference=ry)
            q = dict(phase="Quote", e4_price=e4, operand_headers=[head(1, rx, a, False), head(2, ry, b, y is None)], requested=[w, None if sized else c])
            if size == "far": q["header_size"] = dict(basis="headers", construction=1, size_pass="unreached")
            f.append(q)
            if "S" in more:
                sym = lambda k, v, e: {k: v, "definition": "d", "expression": e, "occurrence": "r", "operands": [rx, ry], "price_row": row, "profile": "a4-pair", "site": "d.r", "visit": 1}
                wc = dict(phase="WorkCheck", affordable=False, size_pass="unreached", width_evidence=dict(classification=more["cls"], deficit_image=shape(more["D"]), exact_deficit=more["ed"], exact_width=more["ew"], minimum=more["min"],
                    possible_widths=shape(more["S"]), symbolic_deficit=sym("C", C, "max(0,%s-C)" % more["E"])))
                if "cert" in more: wc["work_certificate"] = dict(available=W, power=more["cert"], row=row, width=b, symbolic_deficit=sym("W", W, "a+b+R+T+gamma-W"))
                f.append(wc)
                ev("WorkCheck", [w, more["ew"]], [None if w is None else w - W, more["ed"]], None, [], [], refused("work", "WorkCheck"), extra=dict(primitive=un)); final = dict(stop=dict(axis="work"))
            else:
                full = dict(phase="FullHold", pair=[w, c], unreserved=[W - w, C - c]); reached = []
                if fl: f.append(dict(phase="PairCheck", construction_affordable=True, work_affordable=True))
                else: f.append(dict(phase="WorkCheck", affordable=True))
                if sized:
                    f.append(dict(phase="WorkHold", pair=[w, 0], unreserved=[W - w, C])); reached = [[w, 0]]; full["replaces"] = [w, 0]
                    if size != "far":
                        sp = dict(phase="SizePass", construction=c, digit_ranges=rng(size))
                        if op == "divmod": sp["widths"] = dict(quotient=len(res[0]), remainder=len(res[1]))
                        f.append(sp)
                if c > C:
                    f += [dict(phase="ConstructionCheck", affordable=False, deficit=c - C), dict(phase="Release", pair=[w, 0])]
                    ev("ConstructionCheck", [w, c], [0, c - C], None, reached, [[w, 0]], refused("construction", "ConstructionCheck"), extra=dict(primitive=un)); final = dict(stop=dict(axis="construction"))
                else:
                    f.append(full); reached = reached + [[w, c]]
                    if sched == "hold":
                        f += [dict(phase="HostStop", after="hold", cause="k", outstanding=[w, c]), dict(phase="Release", pair=[w, c])]
                        ev("HostStop", [w, c], [0, 0], None, reached, [[w, c]], dict(stop=host("hold", [3, 0], 3, [w, c])), extra=dict(primitive=un)); final = dict(stop=dict(cause="k"))
                    else:
                        num = lambda s: int(s, 2); tup = dict(kind="tuple", arity=2)
                        if wrong: ref = ["builtin", "none"]; st = dict(construction=0, reference=ref); kind = "admitted-none"
                        elif res == "zero": ref = ["formed", 1]; kind = "formed-tuple"; st = dict(construction=3, header=tup, reference=ref, slots=[Z, rx], slot_origins=[dict(reference=Z, source="descriptor-canonical-zero"), dict(reference=rx, source="obtained-dividend")])
                        elif op == "divmod":
                            ref = ["formed", 3]; kind = "formed-tuple"
                            st = dict(construction=c, digit_ranges=rng(stage), header=tup, reference=ref, slots=[["formed", 1], ["formed", 2]], widths=dict(quotient=len(res[0]), remainder=len(res[1])),
                              natural_stages=[dict(binary_digits=s, natural=num(s), reference=["formed", n], role=r, width=len(s)) for n, r, s in ((1, "quotient", res[0]), (2, "remainder", res[1]))])
                        else: ref = ["formed", 1]; kind = KIND[op]; st = dict(binary_digits=res, digit_ranges=rng(stage), natural=num(res), reference=ref, width=len(res))
                        f += [dict(st, phase="Stage"), dict(phase="Commit", debit=[w, c], paid_event=paid("r", 4), publication=st)]
                        term = dict(commit=paid("r", 4))
                        if sched == "commit": term["stop"] = host("commit", [3 + w, c], 4, [0, 0]); final = dict(stop=dict(cause="k"))
                        ev("Commit", [w, c], [0, 0], [w, c], reached, [], term, extra=dict(primitive=dict(position_check="unreached", result_source=dict(kind=kind, reference=ref), route=row)))
                        sample = ([w, c], [W - w, C - c])
        acc = []
        if final is None:
            go = lambda **k: acc.append(dict(k, observer=obs, phase="Projection"))
            if wrong: final = dict(result="option.0(⟨⟩)"); go(access="construction-header", reference=ref); go(access="construction-slot", obtained_reference="y", position=1, reference=ref); go(access="construction-header", reference="y")
            elif op == "divmod":
                kids = [Z, rx] if res == "zero" else [["formed", 1], ["formed", 2]]; vals = [0, x] if res == "zero" else [num(res[0]), num(res[1])]
                final = dict(result="⟨%d,%d⟩" % tuple(vals)); go(access="construction-header", reference=ref)
                for n, k in enumerate(kids): go(access="construction-slot", obtained_reference=k, position=n + 1, reference=ref); go(access="natural-payload", reference=k)
            else: final = dict(result=num(res)); go(access="natural-payload", reference=ref)
        pr = dict(final, later_readable_state={}, public_actions=[])
        if obs == "linked-exact": pr["selected_debit"], pr["available"] = sample
        L.append(dict(batch="HAND", kind="public-projection", observer=obs, private_projection_accesses=acc, projection=pr, start=name))
        out.append(canon(dict(start=name, observer=obs, record="".join(canon(l) + "\n" for l in L))))
(here / "starts.jsonl").write_text("\n".join(starts) + "\n", encoding="utf-8", newline="\n")
(here / "expected.jsonl").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
print(len(starts), "starts", len(out), "records")
