"""Bounded evidence mutations keyed to DEMANDS.tsv (one edit per case).

Selector guards describe what was reached. Field spellings are *author writer*
model spellings, not inferred missing REF serialization. A guarded absence
(e.g. no matcher at a scheduled stop) is exercised by a synthetic insertion
only if the frozen reached antecedent is present.
"""
from mutation_audit import (
    Edit, MISSING, Plant, at, committed, effect, fragment, get, is_refused, private_records,
    record_field, stop_after, walk, wire,
)


plants = []


def plant(d, title, why, make, *, suffix=""):
    n = d if isinstance(d, str) else d[0]
    plants.append(Plant(n.replace("E", "M", 1)+suffix,
                        (d,) if isinstance(d, str) else tuple(d), title, why, make))


def drop(_):
    return MISSING


def inc(v):
    return v + 1


def reverse(v):
    return list(reversed(v))


def false_or_none(v):
    return not v if type(v) is bool else None


def bad_pair(v):
    return [v[0] + 1, v[1]]


def wrong_axis(v):
    return "construction" if v == "work" else "work"


def labels(r):
    return [f.get("kind") if isinstance(f, dict) else f for f in r.get("fragments", ())]


def op(r, *names):
    return r.get("event") in names or r.get("operation") in names


def scope_bool(r):
    return bool(r.get("terminal"))


def choose(test, paths, xform, why, *, allow_missing=False):
    """First applicable explicit model path. Reject unconfirmed selector fields."""
    def propose(case):
        for prefix, r in private_records(case["run"]):
            if not test(r):
                continue
            for path in paths:
                value = get(r, path)
                if value is not MISSING or allow_missing and get(r, path[:-1]) is not MISSING:
                    out = xform(value)
                    yield Edit(prefix + path, out, why)
                    break
    return propose


def nested(test, keys, xform, why, predicate=lambda value, owner: True):
    """Search for a field name in an already proved reached record, never an unrelated row."""
    def propose(case):
        for prefix, r in private_records(case["run"]):
            if test(r):
                for path, v in walk(r):
                    if path and path[-1] in keys and predicate(v, get(r, path[:-1])):
                        yield Edit(prefix + path, xform(v), why)
                        break
    return propose


def on_fragment(test, name, edit, why):
    def propose(case):
        for prefix, r in private_records(case["run"]):
            if test(r):
                for i, f in enumerate(r.get("fragments", ())):
                    if isinstance(f, dict) and f.get("kind") == name:
                        path, new = edit(f)
                        yield Edit(prefix+("fragments",i)+path, new, why)
                        break
    return propose


def stage_path(r):
    for i, x in enumerate(r.get("fragments", ())):
        if isinstance(x,dict) and x.get("kind") == "Stage":
            return ("fragments", i)
    return None


def map_value(r):
    for k, v in walk(r):
        if k and k[-1] == "value":
            yield k, v


def events(run):
    return list(private_records(run))


def finding(case, why, r, i, *, mutation=None):
    """Single private-stream delta with a compact origin cited in the reach guard."""
    rs = case["run"]["records"]
    if mutation is None:
        mutation = [*rs[:i], *rs[i+1:]]
    return Edit(("records",),mutation,why+f'; anchor {r.get("site","-")}/{r.get("visit","-")}',i)


def closed_by_before_or_cut(r):
    return stop_after(r) is not None or is_refused(r) or r.get("event") == "failure"


def leaf_record(r):
    return op(r,"entry","top-entry","top.entry","literal","literal.read","local","local.read")


def work_pair_short(r):
    return is_refused(r) and "PairCheck" in labels(r) and r.get("deficits",r.get("deficit")) not in (None,[0,0])


def compare(r):
    return r.get("event")=="primitive" and r.get("row","").startswith("compare.")


def form(r):
    return op(r, "tuple", "tuple.form", "tuple-formation", "case", "case.form", "case-formation")


def is_tuple(r):
    return op(r,"tuple","tuple.form","tuple-formation")


def is_case(r):
    return op(r,"case","case.form","case-formation")


def is_call(r):
    return op(r,"call","ordinary-call","call.ordinary")


def ruled_target(case,r):
    offer = case["offer"]
    program=offer["program"]["definitions"]
    d,n = r.get("definition"),r.get("occurrence")
    node=program.get(d,{}).get("sites",{}).get(n)
    if not isinstance(node,list) or len(node)<2 or node[0]!="call":
        return False
    return "rules" in program.get(node[1],{})


# E01–E18: work checks, provenance and paired refusals.
plant("E01","change one work-only read debit","E3:39,40,46 and LITERAL:25–37",
      choose(lambda r: leaf_record(r) and committed(r),[("event_debit",)],bad_pair,
             "priced entry or read actually committed"))
for suffix, name in (("b","local"),("c","literal")):
    plant("E01",f"change one paid {name} debit","E3:39,40,46",
          choose(lambda r,n=name:op(r,n) and committed(r),[("event_debit",)],bad_pair,
                 f"priced {name} has its own Commit separate from entry"), suffix=suffix)
plant("E02","drop the resolved local binder","E3:40; LOCAL:25–37",
      nested(lambda r: op(r,"local","local.read"),{"binder","binding","resolved_binder"},drop,
             "a reached local recognized its resolved binder"))
plant("E03","drop one literal catalogue label","E3:39,59; LITERAL:25–37",
      nested(lambda r: op(r,"literal"),{"pool_label"},drop,
             "reached literal has a recorded pooled-label/reference field"))

def premature_parent(case, *, field_two=False):
    program=case["offer"]["program"]["definitions"]
    rs=case["run"]["records"]
    for path,r in private_records(case["run"]):
        if not closed_by_before_or_cut(r):
            continue
        d,n=r.get("definition"),r.get("occurrence")
        for par,node in program.get(d,{}).get("sites",{}).items():
            if not isinstance(node,list) or not node:
                continue
            if node[0]=="tuple": children=node[1]
            elif node[0]=="call": children=node[2]
            elif node[0]=="prim": children=node[2]
            elif node[0]=="case": children=[node[3]]
            elif node[0]=="get": children=node[1:3]
            else: continue
            if n not in children or field_two and children.index(n)!=1:
                continue
            if any(q.get("definition")==d and q.get("occurrence")==par and
                   q.get("activation")==r.get("activation") for q in rs if q.get("kind")=="private-event"):
                continue
            fake={**r,"occurrence":par,"site":d+"."+par,"event":node[0],
                  "requested":None,"event_debit":[0,0],"fragments":[],"terminal":{}}
            return finding(case, f'child {children.index(n)+1} of {d}.{par} stopped; parent not reached',
                           r,path[1],mutation=[*rs[:path[1]+1],fake,*rs[path[1]+1:]])

def premature(case):
    r=premature_parent(case,field_two=True)
    if r: yield r

def drop_second_visit(case):
    seen={}
    for pre,r in private_records(case["run"]):
        if r.get("kind")!="private-event":
            continue
        key=tuple(r.get(field) for field in ("site","activation"))
        if key in seen and r.get("visit")!=seen[key]:
            yield Edit(pre+("visit",),seen[key],
                       "the same priced occurrence is actually reached again in this activation")
        seen.setdefault(key,r.get("visit"))

def wrong_activation(case):
    sites={}
    for prefix,r in private_records(case["run"]):
        s=r.get("site"); a=r.get("activation"); v=r.get("visit")
        if not s or type(a) is not int or type(v) is not int: continue
        if s in sites and sites[s][0]!=a:
            olda,oldvisit=sites[s]
            yield Edit(prefix+("activation",),olda,
                       f"site {s} reached in distinct activation {a}, earlier activation {olda} visit {oldvisit}")
        sites.setdefault(s,(a,v))

plant("E04","count arrival as parent event reach","E3:25,49,128; OUTCOME:3,18",premature)
plant("E04","lose second priced reach at one written primitive child","E3:15,25,49; OUTCOME:18",
      drop_second_visit,suffix="b")
plant("E05","reuse old activation at repeated site","E3:67,69,71,128",wrong_activation)
plant("E06","reverse ordered returned position vector","E3:25,49",
      nested(lambda r: form(r) or compare(r) or is_call(r),
             {"obtained_positions"},
             reverse,"a reached vector contains two written positions",
             lambda v,owner: isinstance(v,list) and len(v)>1))
plant("E06","deduplicate repeated value positions despite separate suppliers","E3:25,49",
      nested(lambda r: form(r) or compare(r) or is_call(r),{"obtained_positions"},
             lambda v:list({wire(x["reference"]):x for x in v}.values()),
             "same logical reference reached twice, with two position records",
             lambda v,o:isinstance(v,list) and len({wire(x["reference"]) for x in v})<len(v)),suffix="b")

def pending_field(case, name, key, change, why, *, present=True, stopped=True):
    for prefix,r in private_records(case["run"]):
        if stopped and not closed_by_before_or_cut(r):
            continue
        for fi,fr in enumerate(r.get(name,())):
            if (name == "pending_operands" and fr.get("kind")!="primitive") or (
                fr.get("await",0)<2 or not fr.get("positions")):
                continue
            first=fr["positions"][0]
            if (key in first)!=present:
                continue
            out=change(first.get(key,MISSING))
            yield Edit(prefix+(name,fi,"positions",0,key),out,why)
            break

plant("E07","quote parent despite the stopped operand","E3:25,43,49,69",premature)
plant("E08","drop obtained formation origin before later child stops","E3:49,63,65",
      lambda c:pending_field(c,"pending_construction","origin",drop,
             "earlier obtained field stays in pending construction at child stop"))
plant("E09","remove saved field contribution","E3:49,63",
      lambda c:pending_field(c,"pending_construction","contribution",drop,
             "received field retained its amount header before second child stopped"))

def before_binary_header(case):
    for prefix,r in private_records(case["run"]):
        if stop_after(r)=="before-quote" and r.get("event")=="primitive" and "fragments" in r:
            yield Edit(prefix+("fragments",), [*r["fragments"],{"kind":"OperandHeader","position":1}],
                       "scheduled before Quote after binary arguments; quote-time headers are not reached")

plant("E10","record binary header pre-Quote","E3:49",before_binary_header)
plant("E11","fabricate saved binary contribution on child stop","E3:49",
      lambda c:pending_field(c,"pending_operands","contribution",lambda _:{"amount":1},
             "obtained binary operand origin exists, but amount is unpriced before Quote",present=False))

plant("E12","erase known construction deficit on work failure","E3:51,118; COMPARE:23",
      nested(lambda r: compare(r) and is_refused(r),{"construction_deficit"},lambda _:0,
             "Compare refusal has both positive work and construction deficits",
             lambda v,o: v>0 and o.get("work_deficit",0)>0))
plant("E13","make construction primary when work is short too","E3:51; TUPLE:15,45–47",
      nested(lambda r: is_refused(r) and any(f.get("kind")=="PairCheck" and f.get("work_affordable") is False
                    and f.get("construction_affordable") is False for f in r["fragments"]),
             {"axis","primary"},wrong_axis, "both axes are short and PairCheck refusal is primary work",
             lambda v,o: v=="work"))
plant("E14","omit construction_affordable on work refusal","E3:51,118",
      on_fragment(lambda r: is_refused(r), "PairCheck",
                  lambda f:(("construction_affordable",),drop(None)) if "construction_affordable" in f else (("kind",),f["kind"]),
                  "refused paired check was reached, and its independent construction-affordability field matters"))
plant("E15","use PairCheck on a WorkCheck read when charge stays fixed","E3:51,118",
      on_fragment(lambda r:op(r,"local","literal"),"WorkCheck",lambda f:(("kind",),"PairCheck"),
                  "reached source-selected work-only check; no numeric debit change"))
plant("E16","insert a FullHold after a terminal failed PairCheck","E3:51,55",
      record_field(lambda r: compare(r) and is_refused(r),("fragments",),
                   lambda xs:[*xs,{"kind":"FullHold","pair":[0,0]}],
                   "terminal failed Compare check has no full hold"))
plant("E17","keep old Hold name on a tuple's full reserve","E3:118",
      on_fragment(is_tuple,"FullHold",lambda f:(("kind",),"Hold"),
                  "an applicable full hold was emitted for a tuple"))
plant("E18","insert replaces on FullHold","E3:118",
      on_fragment(lambda r: is_tuple(r) or leaf_record(r),"FullHold",lambda f:(("replaces",),None),
                  "event_with_check full hold is present and may not have replaces"))

# E19–E29: sized work, staging, interning and comparison witnesses.
def has_work_hold(r):
    return "WorkHold" in labels(r)

def remove_named_fragment(r,key):
    return [x for x in r if not isinstance(x,dict) or x.get("kind")!=key]

plant("E19","erase WorkHold from funded sized trace","E3:53,55",
      record_field(has_work_hold,("fragments",),lambda v:remove_named_fragment(v,"WorkHold"),
                   "sized arithmetic has a reached funded WorkHold"))
plant("E20","replace work-refused result widths with a false exact singleton","E3:53",
      nested(lambda r: is_refused(r) and r.get("row") in ("add.natural","sub.natural"),
             {"construction_deficit_range"},lambda v:[v[0],v[0]],
             "work-only refusal before sizing has a non-singleton possible construction-deficit enclosure",
             lambda v,o:isinstance(v,list) and len(v)==2 and v[0]!=v[1]))
plant("E21","omit work reservation release on sized construction refusal","E3:53,55",
      record_field(lambda r: is_refused(r) and has_work_hold(r) and
                         bool(set(labels(r)).intersection(("Release","ReleaseWork"))),("fragments",),
                   lambda xs:[x for x in xs if x.get("kind") not in ("Release","ReleaseWork")],
                   "sizing was funded, construction was refused, work hold must be released"))
plant("E22","drop one staged ordered tuple slot","E3:47; TUPLE:9,41–51",
      nested(lambda r:is_tuple(r) and committed(r),{"slots","fields","ordered_slots"},
             lambda v:v[:-1],"nonempty tuple stages at least one slot",
             lambda v,o:isinstance(v,list) and bool(v)))
plant("E23","drop staged case payload slot","E3:27,59; CASE:41–49",
      nested(lambda r:is_case(r) and committed(r),{"payload","payload_ref","payload_slot","slots"},drop,
             "case formation commits a resolved tag and its one payload slot"))

def wrongly_distinguish_none(case):
    for prefix,r in private_records(case["run"]):
        if not (form(r) or compare(r) or op(r,"add","sub","get","length")):
            continue
        for path,o in walk(r):
            if isinstance(o,dict) and "builtin_none" not in o and (
               o.get("kind")=="case" or o.get("value_kind")=="case" or o.get("type")=="case"):
                # Header has the contribution field; a staged result tag is not a header check.
                if any(k in o for k in ("h","contribution","amount","width")) or "contribution_headers" in path or "headers" in path:
                    yield Edit(prefix+path+("builtin_none",), True,
                               "reached a mixed case contribution header, not merely a case result")
                    break

plant("E24","add builtin_none to mixed case header","E3:49,118",wrongly_distinguish_none)

def hit(r):
    return any(path and path[-1]=="interned" and x is True for path,x in walk(r))

plant("E25","skip Stage on interned formation","E3:47,55,59",
      record_field(lambda r:form(r) and committed(r) and hit(r) and stage_path(r) is not None,
                   ("fragments",),lambda xs:remove_named_fragment(xs,"Stage"),
                   "second equal-content formation actually hit, charged and reached Stage"))
plant("E26","erase formation hit's interned bit","E3:59",
      nested(lambda r:form(r) and committed(r),{"interned"},drop,
             "interned true on formed hit; durable name reused",lambda v,o:v is True))
plant("E26","replace formed name on a repeat paid hit","E3:59",
      nested(lambda r:is_tuple(r) and committed(r),{"reference"},lambda v:[v[0],v[1]+1],
             "a second equal tuple reused the earlier paid formation name",
             lambda v,o:o.get("interned") is True and isinstance(v,list) and len(v)==2 and v[0]=="formed"),suffix="b")

def wrong_ordinal(case):
    for pre,r in private_records(case["run"]):
        if form(r) and committed(r) and not hit(r):
            for k,v in walk(r):
                if (isinstance(v,list) and len(v)==2 and
                    v[0]=="formed" and type(v[1]) is int):
                    yield Edit(pre+k+(1,), v[1]+1,
                               "fresh formation committed and a durable formed ordinal exists")
                    break

plant("E27","advance fresh formed ordinal by one","E3:59",wrong_ordinal)
plant("E28","reverse or extend same-width digit examination","E3:30–31,49; COMPARE:23",
      nested(lambda r:r.get("row")=="compare.same-width" and committed(r), {"digit_inspection"},
             lambda v:reverse(v) if len(v)>1 else [*v,[0,0,0]],
             "equal-width comparison actually scanned digits under hold",
             lambda v,o:type(v) is list and len(v)>0))
plant("E29","read a digit on width-only Compare","E3:30,49",
      nested(lambda r:r.get("row")=="compare.different-width" and committed(r), {"digit_inspection"},
             lambda v:[[0,0,0]],"unequal-width compare reaches zero digit access",lambda v,o:v==[]))

# E30–E47: structural publication, bindings and matching.
def reorder_let(case):
    rs=case["run"]["records"]
    for prefix,r in private_records(case["run"]):
        i=prefix[1]
        if op(r,"let-extension") and i and committed(rs[i-1]):
            yield finding(case,"let extension followed its paid initializer in same activation",r,i,
                          mutation=[*rs[:i-1],r,rs[i-1],*rs[i+1:]])

plant("E30","publish let extension before initializer commits","E3:38,67; LET:17–32",reorder_let)

def unmatched(_):
    if False:
        yield None

plant("E31","move structural owner before a hypothetical failed send","E3:67; REFERENCE:14–16",
      unmatched)

plant("E32","reuse supplying Commit across two call positions","E3:26,65; CALL:25–33",
      nested(is_call,{"ordered_assignments"},lambda v:[v[0],{**v[1],"paid_event":v[0]["paid_event"]},*v[2:]],
             "one reached Quote assigns two genuinely different supplying commits",
             lambda v,o:isinstance(v,list) and len(v)>=2 and v[0]["paid_event"]!=v[1]["paid_event"]))

def alter_call_origin(case,inner=False):
    rs=case["run"]["records"]
    for pre,r in private_records(case["run"]):
        if not is_call(r):
            continue
        for fi,frag in enumerate(r["fragments"]):
            if frag.get("kind")!="Quote":
                continue
            for j,a in enumerate(frag.get("ordered_assignments",())):
                path=pre+("fragments",fi,"ordered_assignments",j)
                if not inner:
                    if a.get("origin",{}).get("kind")=="Q-CaseNone" and a["origin"]!=a["producer"]:
                        yield Edit(path+("origin",),a["producer"],
                            f'bare none produced structurally at {a["origin"]["site"]}; payment belongs to {a["producer"]["site"]}')
                    continue
                paid=a["paid_event"]
                for rr in rs[:pre[1]]:
                    term=rr.get("terminal",{}).get("commit",{})
                    if not is_call(rr) or term.get("ord")!=paid:
                        continue
                    body=next((b for b in reversed(rs[:pre[1]]) if b.get("definition")==term.get("callee")
                        and b.get("activation")==term.get("next_activation")
                        and b.get("terminal",{}).get("commit",{}).get("ord",0)>paid),None)
                    if body is not None:
                        yield Edit(path+("paid_event",),body["terminal"]["commit"]["ord"],
                            f'actual caller-site {a["producer"]["site"]} ord {paid}; distinct callee-body {body["site"]} was also paid')

plant("E33","copy paid supplier into actual structural origin","E3:65; REFERENCE:19",alter_call_origin)
plant("E34","substitute the inner body Commit for caller-site origin","E3:26,43,65",
      lambda c:alter_call_origin(c,inner=True))

def analysis_select(r):
    return op(r,"analysis-select","analysis.select")


def analysis_enter(r):
    return op(r,"analysis-enter","analysis.enter")


def analysis_cut(r):
    return op(r,"analysis-subject-cut","analysis-cut","analysis.cut")


def suppress_select(case):
    for pre,r in private_records(case["run"]):
        if analysis_select(r):
            if any(analysis_enter(z) and all(z.get(k)==r.get(k) for k in ("site","activation","visit"))
                   for z in case["run"]["records"][:pre[1]]):
                yield finding(case,"same site/visit/activation observed both enter and select",r,pre[1])

plant("E35","suppress select after matching enter","E3:67; ANALYSIS:51–76",suppress_select)
plant("E36","rename only the analysis visit in close/remove evidence","E3:67,128",
      record_field(lambda r:analysis_select(r) or analysis_cut(r),("visit",),inc,
                   "an actual close/select identity came from a reached enter"))

def case_branch(r):
    for k,v in walk(r):
        if k and k[-1] in ("selection","branch","route","selection_kind","disposition","case"):
            if isinstance(v,str):
                return v.lower()
    return ""

plant("E37","replace selected written-arm position","E3:67; ANALYSIS:51–76",
      nested(analysis_select,{"written_position","branch_position","selected_position","arm_position","arm","position"},
             inc,"mapped analysis chose an actual written binding position",
             lambda v,o:type(v) is int and v>=0))
plant("E38","fabricate payload read on else branch","E3:67",
      record_field(lambda r:analysis_select(r) and case_branch(r) in ("else","unmapped","fallback"),
                   ("slot_reads",),lambda _: [0],
                   "same declared choice, unmapped ordinal chose else",missing_sound=True))
plant("E39","route outside subject to else instead of bare none","E3:67",
      nested(analysis_select,{"selection"},
             lambda _:"else","outside subject path reached, no else branch should fire",
             lambda v,o:v=="Q-CaseNone"))

def reorder_selection(case):
    rs=case["run"]["records"]
    for pre,r in private_records(case["run"]):
        i=pre[1]
        if analysis_select(r) and i+1<len(rs) and leaf_record(rs[i+1]):
            yield finding(case,"selected body starts a priced read after the source analysis select",r,i,
                          mutation=[*rs[:i],rs[i+1],r,*rs[i+2:]])

plant("E40","publish selection after first consequent effect","E3:67",reorder_selection)

def match(r):
    return op(r,"rule-selection","rule-selection-unreached","match.heads","match.unmatched")


def failure(r):
    if match(r):
        return any(isinstance(v,str) and v in ("unmatched","failure")
                   for k,v in walk(r) if k and k[-1] in ("status","outcome","selection","branch","result","disposition"))
    return op(r,"unmatched","failure")


plant("E41","falsify the zero-based attempted head index","E3:69; MATCH:21–38",
      nested(match,{"rule"},inc,
             "a paid invocation's tried-rule ordinal is recorded from the written rule order",
             lambda v,o:type(v) is int and "tests" in o))
plant("E41","write zero-based parameter_position for a rule test","E3:69; MATCH:7–13",
      nested(match,{"parameter_position"},lambda v:v-1,
             "reached matcher record has a one-based parameter position",
             lambda v,o:type(v) is int and v>=1),suffix="b")
plant("E41","miscount root payload depth in a reached pattern test","E3:69; MATCH:7–13",
      nested(match,{"payload_depth"},inc,
             "reached head test records zero-based payload depth",
             lambda v,o:type(v) is int),suffix="c")
plant("E42","claim payload descent on tag-mismatched head","E3:69; MATCH:7–13",
      nested(match,{"slot_reads"},lambda v:[0],
             "a ruled head was rejected on kind/tag before descent",
             lambda v,o:isinstance(o,dict) and (
                 o.get("kind")=="constructor" and not v and o.get("expected")!=o.get("actual"))))
plant("E43","omit evidence of discarded tentative bindings","E3:69; MATCH:15–38",
      nested(match,{"discarded","discarded_substitution","discarded_bindings","tentative","tentative_bindings"},
             drop,"mismatched earlier rule created tentative bindings then discarded them",
             lambda v,o: bool(v)))

def wrong_empty_pattern(case):
    for pre,r in private_records(case["run"]):
        if not (match(r) and r.get("selection")=="matched"):
            continue
        for f in r.get("rejected",()):
            for t in f.get("tests",()):
                if t.get("actual")==t.get("expected") and t.get("slot_reads")==[0] and t.get("kind")=="constructor":
                    choices=case["offer"]["program"]["definitions"][r["callee"]]["rules"]
                    pattern=choices[f["rule"]]["patterns"][t["parameter_position"]-1]
                    if pattern[0]=="con" and not pattern[3]:
                        yield Edit(pre+("rule",),f["rule"],
                           "same tag was read at the earlier rule, but that zero-child pattern did not match a nonempty payload")

plant("E42","accept earlier zero-child rule even with nonempty payload","E3:69; MATCH:7–13",
      wrong_empty_pattern,suffix="b")
plant("E44","collapse equal-valued unmatched arguments","E3:69; UNMATCHED:9–17",
      nested(failure,{"arguments","argument_values","refs","payload_arguments"},
             lambda v:list({wire(x["reference"]):x for x in v}.values()),
             "unmatched failure retained two equal arguments from distinct positions",
             lambda v,o:isinstance(v,list) and all(isinstance(x,dict) and "reference" in x for x in v)
               and len({wire(x["reference"]) for x in v})<len(v)))

def fake_failure_cut(case):
    rs=case["run"]["records"]
    for pre,r in private_records(case["run"]):
        if not failure(r):continue
        i=pre[1]
        open_={}
        for z in rs[:i]:
            if analysis_enter(z):open_[z.get("site"),z.get("visit"),z.get("activation")]=z
            elif analysis_select(z) or analysis_cut(z):open_.pop((z.get("site"),z.get("visit"),z.get("activation")),None)
        if open_:
            event={**next(reversed(open_.values())), "event":"analysis-subject-cut"}
            yield finding(case,"unmatched failure followed an enter still open; failure is not an allowance cut",
                          r,i,mutation=[*rs[:i+1],event,*rs[i+1:]])

plant("E45","emit subject cut for unmatched failure","E3:69; UNMATCHED:15–20",fake_failure_cut)

def manifest(case,key,change,reason):
    for path,v in walk(case["run"]):
        if path and path[-1]==key and isinstance(get(case["run"], path[:-1]),dict):
            if "meaning_manifest" in path:
                yield Edit(path,change(v),reason)
                return

plant("E46","add plain definition to ruled-only head coverage","E3:126",
      lambda c:manifest(c,"head_coverage",lambda x:{**x,"d":"all-variable-head"},
                        "a3b manifest head_coverage reached"))
plant("E46","label all-variable ruled head unestablished","E3:126",
      lambda c:(Edit(x.path,{**get(c["run"],x.path),k:"coverage-unestablished"},
                 "at least one ruled definition has an actual all-variable head")
          for x in manifest(c,"head_coverage",lambda v:v,"a3b manifest") for k,v in
          get(c["run"],x.path).items() if v=="all-variable-head"),suffix="b")
plant("E47","invert unmatched-call effect membership","E3:126",
      lambda c:manifest(c,"possible_effects",lambda x:[] if x else ["unmatched-call"],
                        "a3b manifest possible_effects reached"))
plant("E47","add an unbound guard member to the manifest","E3:126",
      lambda c:(Edit(x.path[:-1]+("guards",),[],"a3b unguarded manifest present")
          for x in manifest(c,"possible_effects",lambda v:v,"a3b manifest")),suffix="b")

# E48–E61: schedule stops, held/committed state, and open-subject identities.
def shifted_schedule_target(case):
    select=case["offer"].get("selection")
    for pre,r in private_records(case["run"]):
        s=get(r,("terminal","stop"))
        if s is MISSING or not select or [s.get("definition"),s.get("occurrence"),s.get("visit")]==select:
            continue
        if s["site"]!=".".join(select[:2]):
            path,val="site",".".join(select[:2])
        else:
            path,val="visit",select[2]
        yield Edit(pre+("terminal","stop",path),val,"observer selection and scheduled stop differ in reached facts")

plant("E48","echo observer site as scheduled stop target","E3:120",shifted_schedule_target)

before=lambda r:stop_after(r)=="before-quote"
hold=lambda r:stop_after(r)=="hold"
commit_stop=lambda r:stop_after(r)=="commit"
any_stop=lambda r:stop_after(r) in ("before-quote","hold","commit")

def stop_field(d, suffix, test, field, xform, why, allow_missing=False):
    plant(d,why,"E3:120–124",record_field(test,("terminal","stop",field),xform,why,
          missing_sound=allow_missing),suffix=suffix)


def event_field(d,suffix,test,field,xform,why,allow_missing=False):
    plant(d,why,"E3:118–128",record_field(test,(field,),xform,why,
          missing_sound=allow_missing),suffix=suffix)


stop_field("E49","a",before,"scheduled_stage",lambda _ :None,
           "add scheduled_stage=null at before-quote, where key is absent",True)
event_field("E49","b",before,"request_prefix",lambda _: [{"kind":"Quote"}],
            "invent request_prefix before Quote")
event_field("E49","c",before,"fragments",lambda _: [{"kind":"Quote"}],
            "invent Quote fragment at before-quote stop")
event_field("E49","d",before,"holds",lambda _: [[1,0]],
            "invent hold before Quote")
event_field("E49","e",before,"event_debit",bad_pair,
            "debit unperformed before-quote attempt")
event_field("E49","f",lambda r:before(r) and is_call(r),"ordered_assignments",lambda _:[{}],
            "record call assignment before Quote",True)
event_field("E50","a",before,"requested",drop,"omit required explicit null requested")
event_field("E50","b",before,"attempted_debit",drop,"omit required explicit null attempted_debit")
event_field("E50","c",before,"debit_attempted",lambda _:True,"claim debit attempted before Quote")

plant("E50","erase saved pending state before Quote","E3:124",
      nested(before,{"pending_operands","pending_construction","pending_arguments","pending_frames","pending"},
             drop,"before-quote record has a nonempty pending carrier",lambda v,o:bool(v)),suffix="d")
stop_field("E51","a",hold,"scheduled_stage",lambda _:"after_commit",
           "label after-full-hold stop as after Commit")
event_field("E51","b",hold,"fragments",lambda xs:[*xs,{"kind":"Stage"}],
            "stage despite scheduled hold stop")
plant("E51","add impossible Commit to terminal at hold stop","E3:122,124",
      record_field(hold,("terminal","commit"),lambda _:{}, "hold-stop terminal must exclude Commit",
                   missing_sound=True),suffix="c")
stop_field("E52","a",hold,"outstanding_at_stop",lambda _:[0,0],
           "snapshot after cleanup instead of held pair")
plant("E52","duplicate final Release at hold stop","E3:124",
      record_field(lambda r:hold(r) and fragment(r,"Release"),("fragments",),
                   lambda xs:[*xs,next(x for x in xs if x.get("kind")=="Release")],
                   "actual release fragment of the final held pair exists"),suffix="b")
plant("E52","replace one final Release pair by partial work reservation","E3:124",
      on_fragment(hold,"Release",
                  lambda x:(("pair",),[x["pair"][0],0]) if isinstance(x.get("pair"),list)
                  else (("kind",),"ReleaseWork"),
                  "held pair should be released as one exact final reservation"),suffix="c")
plant("E53","leave residual outstanding pair after hold cleanup","E3:124",
      nested(hold,{"outstanding","residual","outstanding_final","final_outstanding"},
             lambda v:[1,0],"final account after release has zero residual reservation",
             lambda v,o:v==[0,0]))
stop_field("E54","a",commit_stop,"scheduled_stage",lambda _:"after_full_hold",
           "label after-commit stop as after-full-hold")

def split_stop(case):
    rs=case["run"]["records"]
    for pre,r in private_records(case["run"]):
        if commit_stop(r) and committed(r):
            i=pre[1]
            left={**r,"terminal":{"commit":r["terminal"]["commit"]}}
            right={**r,"event_debit":[0,0],"terminal":{"stop":r["terminal"]["stop"]}}
            yield finding(case,"commit and stop require one sibling terminal, not two lines",r,i,
                          mutation=[*rs[:i],left,right,*rs[i+1:]])

plant("E54","split sibling stop into its own record","E3:122,124",split_stop,suffix="b")
plant("E55","overwrite or delete preserved Commit","E3:122,124",
      record_field(lambda r:commit_stop(r) and committed(r),("terminal","commit"),lambda _:{},
                   "real paid Commit sibling must remain unchanged"),suffix="a")
event_field("E55","b",commit_stop,"event_debit",lambda _:[0,0],
            "erase already published debit after Commit")
stop_field("E55","c",commit_stop,"outstanding_at_stop",lambda _:[1,0],
           "recreate outstanding reservation after Commit")

for i,(f,change) in enumerate((("after",lambda _:"hold-invalid"),("phase",lambda _:"PairCheck"),
                                ("cause",lambda _:"other"),("site",lambda _:"d.other"),
                                ("definition",lambda _:"other"),("occurrence",lambda _:"other"),
                                ("visit",inc))):
    stop_field("E56",chr(ord("a")+i),any_stop,f,change,"corrupt scheduled stop "+f)
stop_field("E57","a",any_stop,"committed_prefix",inc,"count a non-Commit as paid")
stop_field("E57","b",any_stop,"committed_pair",bad_pair,"falsify exact committed pair")

def fake_matcher(case):
    rs=case["run"]["records"]
    for pre,r in private_records(case["run"]):
        i=pre[1]
        if any_stop(r) and is_call(r) and ruled_target(case,r):
            if any(match(x) for x in rs[i+1:]):
                continue
            z={"kind":"private-structure","event":"rule-selection","status":"unreached",
               **{k:r[k] for k in ("site","visit","activation") if k in r}}
            yield finding(case,"ruled target was scheduled-stopped after priced event reach; no matcher allowed",
                          r,i,mutation=[*rs[:i+1],z,*rs[i+1:]])

plant("E58","emit fake matcher on scheduled ruled-call stop","E3:122",fake_matcher)

def suppress_unreached(case):
    rs=case["run"]["records"]
    for pre,r in private_records(case["run"]):
        i=pre[1]
        if match(r) and ("unreached" in str(r.get("event")) or any(v=="unreached" for _,v in walk(r))):
            if i and is_call(rs[i-1]) and is_refused(rs[i-1]):
                yield finding(case,"explicit unreached matcher record follows ruled WorkCheck refusal",r,i)

plant("E59","suppress refusal's unreached matcher","E3:69,122",suppress_unreached)

plant("E60","mis-pair one cut with wrong activation","E3:128",
      record_field(analysis_cut,("activation",),inc,"reached subject cut has a live activation"),suffix="a")

def cut_mutation(case,reverse_order=False):
    rs=case["run"]["records"]
    ids=[i for i,r in enumerate(rs) if analysis_cut(r)]
    if not ids or reverse_order and len(ids)<2:
        return
    i=ids[0]
    if reverse_order:
        j=ids[1]; m=list(rs); m[i],m[j]=m[j],m[i]
    else:
        m=[*rs[:i],*rs[i+1:]]
    yield finding(case, "frozen trace contains "+str(len(ids))+" reached subject-cut record(s)",rs[i],i,mutation=m)

plant("E60","lose an open subject cut","E3:128",cut_mutation,suffix="b")
plant("E60","emit first two subject cuts outside-in","E3:128",
      lambda c:cut_mutation(c,reverse_order=True),suffix="c")

def cut_closed(case):
    rs=case["run"]["records"]
    done=[z for z in rs if analysis_select(z)]
    n=next((i for i,z in enumerate(rs) if analysis_cut(z)),None)
    if done and n is not None:
        z={**done[-1],"event":"analysis-subject-cut"}
        yield finding(case,"already selected subject does not belong to the remaining open stack",
                      done[-1],rs.index(done[-1]),mutation=[*rs[:n],z,*rs[n:]])

def truncate_after_exact_stop(case):
    rs=case["run"]["records"]
    n=next((i for i,z in enumerate(rs) if any_stop(z)),None)
    if n is not None and analysis_cut(rs[-1]):
        yield finding(case,"the scheduled stop row itself is unchanged; prefix omits final required cut",
                rs[n],n,mutation=rs[:-1])

plant("E60","emit a cut for an already selected subject","E3:128",cut_closed,suffix="d")
plant("E61","truncate one required cut while preserving matching Stop","E3:128; REFERENCE:16",
      truncate_after_exact_stop)
