#!/usr/bin/env python3
"""Standalone source-order/threshold-table author experiment; no Loom import or faults."""
import argparse
import collections as co
import hashlib
import itertools as it
import json
from pathlib import Path

PIN = "554bea9417426cbcedfb2d0117e2b274058d5a66"
PANEL = ((0, 0), (7, 0), (7, 1), (1, 7), (1073741823, 1), (1073741824, 1073741824))
OPS = ("add", "sub", "mul")
BUDGET_LABELS = ("P-1", "P", "C-1", "C", "C+1")
CUTS = ("quote_entry", "quote_ready", "callback_entry", "number_ready", "lookup_done")
ERRORS = {"Out_of_memory": "tool.host_memory", "Stack_overflow": "tool.host_stack"}
MUTATIONS = ("refund", "fault_as_fuel", "early_charge", "unpaid_lookup", "every_lookup_inserts", "later_cut_after_stop")
STRUCTURAL = {"A": 0, "R": 0, "T": 0, "W": 1, "total": 1}
PHASE_CUT = ("quote.enter", "quote.ready", "callback.enter", "arithmetic.ready", "lookup.ready")
NOWHERE = {"definition_index": None, "expr_path": None, "source_offset": None}


def first_quote(op, x, k):
    a, b = (max(1, v.bit_length()) for v in (x, k))
    if op == "add":
        r, w = max(a, b) + 1, max(a, b)
    elif op == "sub":
        r, w = a, max(a, b)
    elif op == "mul":
        r, w = a+b, a*b
    else:
        raise ValueError(op)
    return dict(A=a+b, R=r, T=0, W=w, total=a+b+r+w)


def table_calculation(op, x, k):
    def width(n):
        place, length = 2, 1
        while n >= place:
            place *= 2
            length += 1
        return length
    a, b = width(x), width(k)
    r, w, n = {
        "add": (max(a, b)+1, max(a, b), x+k),
        "sub": (a, max(a, b), x-k if x >= k else 0),
        "mul": (a+b, a*b, x*k),
    }[op]
    return dict(zip(("A", "R", "T", "W", "total"), (a+b, r, 0, w, sum((a,b,r,w))))), n


def source_for(op, k):
    return "def main[x]=" + op + "[x," + str(k) + "]"


def site_for(event, op):
    if event == "entry":
        path, at = None, None
    elif event == "variable":
        path, at = [0], 13+len(op)
    elif event == "literal":
        path, at = [1], 15+len(op)
    elif event in OPS:
        path, at = [], 12
    else:
        return NOWHERE.copy()
    return {"definition_index": 0, "expr_path": path, "source_offset": at}


def graph(n):
    return {"root":"0","nodes":[{"id":"0","kind":"natural","decimal":str(n)}]}


def explicit(s, budget, injected, cut, mutate=None):
    op, x, k = s
    used = 0
    values = {x, k}
    initial = len(values)
    # Builtin none is a distinct constructor, always present.
    steps = ["entry.attempt"]
    counts = dict(quoted=0, callback_entries=0, computations=0, lookups=0)
    reached = []
    class Halt(Exception):
        pass
    status, cause, phase = None, None, "evaluate"
    invoice, at, failed_debit, failure, got = None, NOWHERE.copy(), None, None, None

    def pay(event, bill):
        nonlocal status, cause, used, invoice, at, failed_debit, failure
        total = bill["total"]
        if budget-used < total:
            if event in OPS and mutate == "unpaid_lookup":
                counts["lookups"] += 1
                steps.append("wrong.unpaid_lookup")
            if mutate == "later_cut_after_stop" and injected is not None:
                # The planted transition ignores both the terminal latch and
                # reachability, raising the later scheduled tool error instead.
                status, cause, failure = "tool_error", ERRORS[injected], injected
                steps.append("wrong.later_cut_after_stop")
                raise Halt
            status, cause, invoice, at = "out_of_fuel", "fuel.insufficient", bill, site_for(event, op)
            failed_debit, failure = 0, event
            steps.append("unpaid." + event)
            raise Halt
        used += total
        steps.append("paid." + event)

    def boundary(i):
        nonlocal status, cause, used, failure, failed_debit, at, invoice
        name = CUTS[i]
        reached.append(name)
        steps.append(PHASE_CUT[i])
        if cut == name:
            if mutate == "refund" and i > 1:
                used -= q["total"]
            failure = injected
            status, cause = "tool_error", ERRORS[injected]
            if mutate == "fault_as_fuel":
                status, cause, failure, failed_debit = "out_of_fuel", "fuel.insufficient", op, 0
                invoice, at = first_quote(op,x,k), site_for(op,op)
            steps.append("exception." + injected)
            raise Halt

    try:
        for stage in ("entry", "variable", "literal"):
            pay(stage, STRUCTURAL)
        # An early-charge model is wrong even where it fails before quote entry.
        if mutate == "early_charge":
            pay(op, first_quote(op,x,k))
        boundary(0)
        q = first_quote(op, x, k)
        counts["quoted"] += 1
        boundary(1)
        if mutate != "early_charge":
            pay(op, q)
        counts["callback_entries"] += 1
        boundary(2)
        if op == "add":
            number = x + k
        elif op == "sub":
            number = max(0, x-k)
        else:
            number = x*k
        counts["computations"] += 1
        boundary(3)
        counts["lookups"] += 1
        if mutate == "every_lookup_inserts" and number in values:
            values.add(-1)
        values.add(number)
        boundary(4)
        steps.append("callback.return")
        steps.append("return.free")
        phase = "report"
        steps.append("evaluate.return")
        status, cause, got = "returned", "value.returned", graph(number)
    except Halt:
        pass
    facts = {}
    if status == "tool_error":
        facts = {"phase": phase}
    if status == "out_of_fuel":
        facts = {"event": failure, "failed_operation_debit": str(failed_debit)}
    public = {
        "status": status, "code": cause, "exit": {"returned": 0, "out_of_fuel": 2, "tool_error": 4}[status],
        "started": True, "budget": budget, "used": used, "remaining": budget-used,
        "failed_debit": failed_debit, "at": at, "invoice": invoice, "facts": facts, "value": got,
    }
    internal = dict(phase=phase, terminal=failure, reached=reached, transitions=steps,
                    nodes_initial=1+initial, nodes_final=1+len(values), content_delta=len(values)-initial,
                    **counts)
    return {"public": public, "internal": internal}


def table(s, budget, fault, cut):
    # No mutable balance, exceptions, interner, pay helper, or explicit-machine
    # steps drive these cases. The table classifies from cumulative endpoints.
    op, x, k = s
    q, n = table_calculation(*s)
    c = 3+q["total"]
    j = CUTS.index(cut) if fault is not None else 5
    prefix = ["entry.attempt", "paid.entry", "paid.variable"]
    stem = prefix + ["paid.literal"]
    after_quote = stem + ["quote.enter","quote.ready"]
    paid = after_quote+["paid."+op,"callback.enter","arithmetic.ready","lookup.ready"]
    at, invoice, end, failed_debit = NOWHERE.copy(), None, None, None
    value, facts, phase = None, {}, "evaluate"
    if budget < 3:
        row, used, trace, count = "fuel", 2, prefix+["unpaid.literal"], 0
        end, invoice = "literal", dict(A=0,R=0,T=0,W=1,total=1)
        # Source has one ASCII definition, byte offsets: "=op[x,K]".
        at = dict(definition_index=0,expr_path=[1],source_offset=source_for(op,k).index(",")+1)
        visible = 0
    elif j < 2:
        row, used, trace, count = "host", 3, after_quote[:5+j], j
        end, visible = fault, 1+j
    elif budget < c:
        row, used, trace, count = "fuel", 3, after_quote+["unpaid."+op], 1
        end, invoice, visible = op, q, 2
        at = dict(definition_index=0,expr_path=[],source_offset=source_for(op,k).index("=")+1)
    elif j < 5:
        row, used, count = "host", c, 1
        # paid indexes: six through quote, then pay at 6, callback at 7, number
        # at 8, and lookup at 9; include the relevant boundary.
        trace = paid[:8+j-2]
        end, visible = fault, j+1
    else:
        row, used, trace, count = "ok", c, paid+["callback.return","return.free","evaluate.return"], 1
        phase, visible = "report", 5
        value = dict(root="0", nodes=[dict(id="0",kind="natural",decimal=str(n))])
    if row == "host":
        trace = trace + ["exception."+fault]
        status, code, exit_code = "tool_error", ERRORS[fault], 4
        facts = dict(phase="evaluate")
    elif row == "fuel":
        status, code, exit_code, failed_debit = "out_of_fuel", "fuel.insufficient", 2, 0
        facts = dict(event=end, failed_operation_debit="0")
    else:
        status, code, exit_code = "returned", "value.returned", 0
    start = 2+int(x != k)
    delta = int(visible == 5 and n not in (x,k))
    internal = dict(phase=phase,terminal=end,reached=list(CUTS[:visible]),transitions=trace,
                    quoted=count,callback_entries=int(visible>=3),computations=int(visible>=4),
                    lookups=int(visible==5),nodes_initial=start,nodes_final=start+delta,content_delta=delta)
    public = dict(status=status,code=code,exit=exit_code,started=True,budget=budget,used=used,
                  remaining=budget-used,failed_debit=failed_debit,at=at,invoice=invoice,facts=facts,value=value)
    return {"public": public, "internal": internal}


def serialize(v):
    return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=True)


def main_data():
    fixtures, rows, mutation_witnesses, classifications = [], [], {}, co.Counter()
    public_groups, internal_groups = {}, {}
    adjacencies, reach = [], co.Counter()
    ops_stats, maxima, evidence = {}, [0,0], {}
    for op, case in it.product(OPS, PANEL):
        case_ix, (x,k) = PANEL.index(case), case
        s = (op,x,k)
        source = source_for(op,k)
        q, n = table_calculation(*s)
        assert q == first_quote(*s)
        c = 3+q["total"]
        label = f"{op}-{case_ix+1}"
        budgets = (2,3,c-1,c,c+1)
        fixtures.append(dict(subject=label,op=op,x=str(x),literal=str(k),source=source,
                             source_bytes=len(source.encode("ascii")),source_sha256=hashlib.sha256(source.encode("ascii")).hexdigest(),
                             result=str(n),fresh_result=n not in (x,k),P=3,C=c,invoice=q,budgets=dict(zip(BUDGET_LABELS,budgets)),
                             initially_interned_naturals=[str(i) for i in sorted({x,k})],builtin_none_present=True))
        ops_stats[op] = ops_stats.get(op,0)+int(n not in (x,k))
        for bl,b in zip(BUDGET_LABELS,budgets):
            pgrp, igrp = {}, {}
            for f,j in it.chain(((None,None),),it.product(ERRORS,CUTS)):
                name = f"{label}/{bl}/{f or 'baseline'}/{j or 'none'}"
                got = explicit(s,b,f,j)
                expected=table(s,b,f,j)
                if got != expected:
                    raise AssertionError((name,got,expected))
                pub,internal=got["public"],got["internal"]
                assert pub["used"]+pub["remaining"] == b and 0 <= pub["used"] <= b
                assert 0 <= internal["content_delta"] <= 1
                assert len(internal["transitions"]) <= 24 and internal["nodes_final"] <= 16
                assert (pub["failed_debit"] == 0) == (pub["status"]=="out_of_fuel")
                if f:
                    reached = j in internal["reached"]
                    assert reached == (pub["status"]=="tool_error")
                    reach[j+(".reached" if reached else ".not_reached")] += 1
                else:
                    reached = None
                row = dict(id=name,subject=label,budget_label=bl,injection=f,cut=j,cut_reached=reached,**got)
                rows.append(row); evidence[name] = row
                classifications[pub["status"]] += 1
                classifications["lookups"] += internal["lookups"]
                classifications["delta"] += internal["content_delta"]
                classifications["computations"] += internal["computations"]
                classifications["callbacks"] += internal["callback_entries"]
                maxima[0]=max(maxima[0],len(internal["transitions"]))
                maxima[1]=max(maxima[1],internal["nodes_final"])
                pgrp.setdefault(serialize(pub),[]).append(name)
                igrp.setdefault(serialize(internal),[]).append(name)
                for variant in MUTATIONS:
                    alter=explicit(s,b,f,j,variant)
                    if got != alter:
                        if variant not in mutation_witnesses:
                            mutation_witnesses[variant] = dict(first=name,normal=got,altered=alter,detected=0,public_detected=0)
                        mutation_witnesses[variant]["detected"] += 1
                        mutation_witnesses[variant]["public_detected"] += int(pub!=alter["public"])
            pair=label+"/"+bl
            public_groups[pair]=list(pgrp.values())
            internal_groups[pair]=list(igrp.values())
            for f,i in it.product(ERRORS,range(4)):
                a=evidence[f"{pair}/{f}/{CUTS[i]}"]
                z=evidence[f"{pair}/{f}/{CUTS[i+1]}"]
                if a["cut_reached"] and z["cut_reached"]:
                    class_="both_reached"
                elif a["cut_reached"] or z["cut_reached"]:
                    class_="one_reached"
                else:
                    class_="neither_reached"
                keys=("quoted","callback_entries","computations","lookups","content_delta")
                first=next((key for key in keys if a["internal"][key]!=z["internal"][key]),None)
                adjacencies.append(dict(earlier=a["id"],later=z["id"],adjacent=list(CUTS[i:i+2]),class_=class_,
                                         public_equal=a["public"]==z["public"],first_internal_frontier=first))
    assert len(rows)==990 and len(adjacencies)==720
    assert dict(classifications)==dict(out_of_fuel=450,tool_error=504,returned=36,lookups=108,delta=54,computations=180,callbacks=252)
    assert ops_stats=={"add":4,"sub":4,"mul":1}
    assert set(mutation_witnesses)==set(MUTATIONS)
    for r in adjacencies:
        earlier=evidence[r["earlier"]]
        later=evidence[r["later"]]
        if r["class_"] == "both_reached":
            assert r["public_equal"] == (r["adjacent"]!=["quote_ready","callback_entry"])
        elif r["class_"] == "one_reached":
            assert not r["public_equal"] and earlier["public"]["status"]=="tool_error" and later["public"]["status"]=="out_of_fuel"
        else:
            assert r["public_equal"]
    around = co.Counter((r["class_"],str(r["public_equal"]).lower()) for r in adjacencies)
    summary=dict(subjects=len(fixtures),labelled_paths=len(rows),terminal_and_work_counts=dict(classifications),
                 cut_reach=dict(reach),fresh_result_subjects=ops_stats,
                 max_transitions=maxima[0],max_nodes=maxima[1],adjacencies=len(adjacencies),
                 adjacent_breakdown={a+"|public_equal="+b:n for (a,b),n in around.items()},
                 public_groups=sum(map(len,public_groups.values())),internal_groups=sum(map(len,internal_groups.values())),
                 mutation_comparisons=len(rows)*len(MUTATIONS),mutations_detected=len(mutation_witnesses))
    return dict(pin=PIN, assumptions=["admitted sole unary declaration", "fresh store has builtin none and only interned operand naturals",
                                    "instrumentation abstract, no real exception injection", "reporting succeeds and no value limit is crossed"],
                public_projection="Within one subject and budget; fixed source, input, entry and tool-identity fields not duplicated; accounting and invoice values are numeric here and decimal strings in native report.",
                summary=summary,fixtures=fixtures,paths=rows,public_equivalence_classes=public_groups,
                model_state_classes=internal_groups,adjacent_cut_comparisons=adjacencies,mutations=mutation_witnesses)


def main():
    p=argparse.ArgumentParser()
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--emit",type=Path)
    mode.add_argument("--check",type=Path)
    a=p.parse_args()
    v=main_data()
    raw=(serialize(v)+"\n").encode("ascii")
    if a.emit:
        a.emit.write_bytes(raw)
    else:
        assert a.check.read_bytes()==raw
    print(serialize(v["summary"]))
    print("mutations "+serialize({name:[v["detected"],v["public_detected"],v["first"]] for name,v in v["mutations"].items()}))
    print("CUTS.json "+hashlib.sha256(raw).hexdigest()+" "+str(len(raw))+" bytes")


if __name__=="__main__":
    main()
