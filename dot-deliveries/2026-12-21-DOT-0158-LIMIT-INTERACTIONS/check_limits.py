#!/usr/bin/env python3
"""Card 0158: bounded source-order model vs independent closed formulas."""
import argparse
from bisect import bisect_right
from collections import Counter
import hashlib
from itertools import product
import json
from pathlib import Path
import re

BODIES = ("x", "tuple[]", "tuple[x,x]", "tuple[tuple[x],tuple[x],0]")
INPUTS = (0, 9, 10, 1000000000)
AXES = ("source_limit", "budget", "value_limit")
LABELS = ("zero", "minus_one", "exact", "plus_one")
LATER = ("identity", "reader", "checker", "entry", "body", "completion", "value_graph")
EMPTY_AT = {"definition_index": None, "expr_path": None, "source_offset": None}
MAX_EVENTS, MAX_NODES, MAX_GRAPH_BYTES = 32, 16, 4096

def invoice(a=0, r=0, t=0, w=0):
    return {"A":str(a), "R":str(r), "T":str(t), "W":str(w), "total":str(a+r+t+w)}

def site(path, offset):
    return {"definition_index":"0", "expr_path":None if path is None else [str(i) for i in path],
            "source_offset":None if offset is None else str(offset)}

def compile_form(source):
    pattern = rb"def main\[x\]="
    header = re.match(pattern, source)
    assert header
    i = header.end()
    def take(path):
        nonlocal i
        start = i
        match = re.match(rb"tuple|x|0", source[i:])
        assert match
        i += len(match[0])
        kind = match[0].decode()
        args = []
        if kind == "tuple":
            assert source[i] == 91
            i += 1
            if source[i] != 93:
                while True:
                    args.append(take(path+(len(args),)))
                    if source[i] != 44:
                        break
                    i += 1
            assert source[i] == 93
            i += 1
        return kind, path, start, args
    shape = take(())
    assert source[i:] == b"\n"
    return shape

def value_shape(body, n):
    tag, _, _, children = body
    if tag == "tuple":
        return tuple(value_shape(c, n) for c in children)
    return n if tag == "x" else 0

class GraphLimit(Exception):
    def __init__(self, stage):
        self.stage = stage

def render_graph(root, cap):
    # Queue of first seen values in DFS preorder; count each unique node and each field edge.
    ids = {}
    count = 0
    refs = 0
    def step():
        nonlocal count
        if count >= cap:
            raise GraphLimit("prepass")
        count += 1
    def visit(v):
        nonlocal refs
        if v in ids:
            return
        step()
        ids[v] = len(ids)
        assert len(ids) <= MAX_NODES
        if isinstance(v, tuple):
            for f in v:
                step()
                refs += 1
                visit(f)
    visit(root)
    chunks, size = [], 0
    def emit(fragment):
        nonlocal size
        size += len(fragment.encode("ascii"))
        if size > cap:
            raise GraphLimit("emit")
        assert size <= MAX_GRAPH_BYTES
        chunks.append(fragment)
    emit('{"root":"0","nodes":[')
    for v, i in ids.items():
        if i:
            emit(",")
        emit('{"id":')
        emit(f'"{i}"')
        if isinstance(v, int):
            emit(',"kind":"natural","decimal":"')
            emit(str(v))
            emit('"')
        else:
            emit(',"kind":"tuple","fields":[')
            for j, f in enumerate(v):
                if j:
                    emit(",")
                emit(f'"{ids[f]}"')
            emit("]")
        emit("}")
    emit("]}")
    return "".join(chunks), len(ids), refs

class Unpaid(Exception):
    def __init__(self, event):
        self.event = event

def chronological(src, sha, n, coords, mutate=None):
    s, b, v = coords
    rec = {"source_bytes":None, "source_sha256":None, "selected_index":None,
           "started":False, "used":"0", "remaining":str(b), "at":EMPTY_AT,
           "invoice":None, "value_json":None, "facts":{},
           "status":None, "code":None, "exit":None, "stage":None, "graph_failure_pass":None,
           "not_reached":list(LATER), "paid_events":0}
    def finish(stage, status, code, exit_code, **changes):
        rec.update(stage=stage,status=status,code=code,exit=exit_code,**changes)
        return rec
    def reached(step):
        assert rec["not_reached"].pop(0)==step
    if mutate == "graph_before_evaluation":
        try:
            render_graph(value_shape(compile_form(src), n), v)
        except GraphLimit as e:
            return finish("value_graph","tool_error","tool.value_limit",4,
                          graph_failure_pass=e.stage,facts={"evaluation_status":"returned"})
    if mutate == "fuel_before_source" and s < len(src) and b == 0:
        return finish("entry_payment","out_of_fuel","fuel.insufficient",2,
                      at=site(None,None),invoice=invoice(w=1),facts={"event":"entry","failed_operation_debit":"0"})
    if len(src)>s or (mutate=="source_ceiling_strict" and len(src)==s):
        return finish("source_read","tool_error","tool.source_limit",4,
                      facts={"limit":str(s),"observed_at_least":str(s+1)})
    reached("identity")
    rec.update(source_bytes=str(len(src)),source_sha256=sha)
    reached("reader")
    body = compile_form(src)
    reached("checker")
    rec["selected_index"] = "0"
    used, remaining = 0, b
    events = []
    def pay(where, at, bill):
        nonlocal used, remaining
        assert len(events)<MAX_EVENTS
        event = (where,at,bill)
        cost = int(bill["total"])
        if remaining<cost or (mutate=="fuel_ceiling_strict" and cost>0 and remaining==cost):
            if mutate=="debit_failed_event":
                used+=cost; remaining-=cost
            raise Unpaid(event)
        used+=cost; remaining-=cost
        events.append(event)
    def eval_form(form):
        tag,path,off,children = form
        at = site(path,off)
        if tag == "x":
            pay("variable",at,invoice(w=1))
            return n
        if tag == "0":
            pay("literal",at,invoice(w=1))
            return 0
        values = tuple(eval_form(q) for q in children)
        a=sum(max(1,x.bit_length()) if isinstance(x,int) else 1 for x in values)
        pay("tuple",at,invoice(a=a,r=len(values)+1))
        return values
    try:
        reached("entry")
        rec["started"] = True
        pay("entry",site(None,None),invoice(w=1))
        reached("body")
        value = eval_form(body)
        pay("return",site((),body[2]),invoice())
    except Unpaid as e:
        event, at, bill = e.event
        return finish("entry_payment" if event=="entry" else "body_payment","out_of_fuel","fuel.insufficient",2,
                      used=str(used),remaining=str(remaining),paid_events=len(events),at=at,invoice=bill,
                      facts={"event":event,"failed_operation_debit":bill["total"] if mutate=="debit_failed_event" else "0"})
    reached("completion")
    reached("value_graph")
    rec.update(used=str(used),remaining=str(remaining),paid_events=len(events))
    try:
        graph, _, _ = render_graph(value,v)
        if mutate=="value_ceiling_strict" and len(graph)==v:
            raise GraphLimit("emit")
    except GraphLimit as e:
        if mutate=="erase_completed_accounting":
            rec.update(used="0",remaining=str(b))
        if mutate=="publish_partial_value":
            full, _, _ = render_graph(value, MAX_GRAPH_BYTES)
            rec["value_json"] = full[:min(len(full)-1,v)]
        return finish("value_graph","tool_error","tool.value_limit",4,
                      graph_failure_pass=e.stage,facts={"evaluation_status":"returned"})
    return finish("returned","returned","value.returned",0,value_json=graph)

def hand_subject(body_idx,n):
    # Independent, literal offsets, ordered occurrence list, mathematical size formulas,
    # and closed-form node JSON. No parser, graph renderer, meter or record builder here.
    w=max(1,n.bit_length())
    d=len(str(n))
    S=(14,20,23,39)[body_idx]
    F=(2,2,6+2*w,15+2*w)[body_idx]
    V=(63+d,60,108+d,153+d+42*(n!=0))[body_idx]
    natural = lambda ident,value: '{"id":"%d","kind":"natural","decimal":"%d"}'%(ident,value)
    if body_idx==0:
        shape=[("variable",[],12,0,0,0,1)]
        nodes=[natural(0,n)]
        refs=0
    elif body_idx==1:
        shape=[("tuple",[],12,0,1,0,0)]
        nodes=['{"id":"0","kind":"tuple","fields":[]}']
        refs=0
    elif body_idx==2:
        shape=[("variable",[0],18,0,0,0,1),("variable",[1],20,0,0,0,1),
               ("tuple",[],12,2*w,3,0,0)]
        nodes=['{"id":"0","kind":"tuple","fields":["1","1"]}',natural(1,n)]
        refs=2
    else:
        shape=[("variable",[0,0],24,0,0,0,1),("tuple",[0],18,w,2,0,0),
               ("variable",[1,0],33,0,0,0,1),("tuple",[1],27,w,2,0,0),
               ("literal",[2],36,0,0,0,1),("tuple",[],12,3,4,0,0)]
        nodes=['{"id":"0","kind":"tuple","fields":["1","1","%d"]}'%(3 if n else 2),
               '{"id":"1","kind":"tuple","fields":["2"]}',natural(2,n)]
        if n:
            nodes.append(natural(3,0))
        refs=4
    graph = '{"root":"0","nodes":['+','.join(nodes)+']}'
    events=[("entry",None,None,0,0,0,1),*shape,("return",[],12,0,0,0,0)]
    c=[0]
    for *_,a,r,t,e in events:
        c.append(c[-1]+a+r+t+e)
    assert c[-1]==F and len(graph.encode("ascii"))==V
    assert len(events)<=MAX_EVENTS and len(nodes)<=MAX_NODES and V<=MAX_GRAPH_BYTES
    return dict(S=S,F=F,V=V,events=events,prefix=c,graph=graph,nodes=len(nodes),refs=refs)

def closed_prediction(q, sha, coords):
    s,b,v=coords
    blank=dict(definition_index=None,expr_path=None,source_offset=None)
    if s<q["S"]:
        return dict(stage="source_read",status="tool_error",code="tool.source_limit",exit=4,
                    source_bytes=None,source_sha256=None,selected_index=None,started=False,used="0",
                    remaining=str(b),at=blank,invoice=None,value_json=None,
                    facts={"limit":str(s),"observed_at_least":str(s+1)},graph_failure_pass=None,
                    not_reached=["identity","reader","checker","entry","body","completion","value_graph"],paid_events=0)
    identification=dict(source_bytes=str(q["S"]),source_sha256=sha,selected_index="0",started=True)
    if b<q["F"]:
        k=bisect_right(q["prefix"],b)-1
        event,path,off,a,r,t,w=q["events"][k]
        loc=dict(definition_index="0",expr_path=None if path is None else list(map(str,path)),
                 source_offset=None if off is None else str(off))
        bill=dict(zip(("A","R","T","W","total"),map(str,(a,r,t,w,a+r+t+w))))
        later=["completion","value_graph"]
        if k==0:
            later.insert(0,"body")
        return dict(stage="entry_payment" if k==0 else "body_payment",status="out_of_fuel",code="fuel.insufficient",exit=2,
                    **identification,used=str(q["prefix"][k]),remaining=str(b-q["prefix"][k]),
                    at=loc,invoice=bill,value_json=None,facts={"event":event,"failed_operation_debit":"0"},
                    graph_failure_pass=None,not_reached=later,paid_events=k)
    finish=dict(**identification,used=str(q["F"]),remaining=str(b-q["F"]),at=blank,invoice=None,
                not_reached=[],paid_events=len(q["events"]))
    if v<q["V"]:
        return dict(stage="value_graph",status="tool_error",code="tool.value_limit",exit=4,
                    **finish,value_json=None,facts={"evaluation_status":"returned"},
                    graph_failure_pass="prepass" if v<q["nodes"]+q["refs"] else "emit")
    return dict(stage="returned",status="returned",code="value.returned",exit=0,
                **finish,value_json=q["graph"],facts={},graph_failure_pass=None)

def changed(a, z, coords_a, coords_z, axis):
    # Project away only the top-level changed allowance. All other public fields are compared,
    # including retained accounting and cause facts; model-only metadata is explicitly excluded.
    hidden = {"stage","not_reached","paid_events","graph_failure_pass"}
    assert a.keys()==z.keys()
    assert all(x==y for i,(x,y) in enumerate(zip(coords_a,coords_z)) if i!=axis)
    return sorted(k for k in a if k not in hidden and a[k]!=z[k])

BAD = ("graph_before_evaluation","fuel_before_source","source_ceiling_strict","fuel_ceiling_strict",
       "value_ceiling_strict","debit_failed_event","erase_completed_accounting","publish_partial_value")
def run():
    subjects=[]; cells=[]; edges=[]; status=Counter(); stages=Counter()
    summary=[{"edges":0,"same":0,"changed":0,"equal_numeric":0,"fields":Counter(),
              "stages":Counter(),"remaining_down":0,"remaining_up":0} for _ in AXES]
    mutation={m:{"changed":0,"first":None} for m in BAD}
    masks={}
    for idx,n in product(range(len(BODIES)),INPUTS):
        sid=len(subjects)
        source=("def main[x]="+BODIES[idx]+"\n").encode("ascii")
        sha=hashlib.sha256(source).hexdigest()
        q=hand_subject(idx,n)
        assert len(source)==q["S"]
        generated=render_graph(value_shape(compile_form(source),n),MAX_GRAPH_BYTES)
        assert generated==(q["graph"],q["nodes"],q["refs"]), (sid,generated,q)
        thresholds=[q[m] for m in ("S","F","V")]
        subjects.append({"id":sid,"body":BODIES[idx],"input":n,"source_ascii":source.decode("ascii"),
                         "modeled_invocation":{"program":"subject.loom","entry":"main","input":str(n),
                                               "limits_vary":list(AXES)},
                         "source_sha256":sha,**q})
        table={}; limits={}
        labels=list(product(range(len(LABELS)),repeat=3))
        for g in labels:
            coords=tuple((0,threshold-1,threshold,threshold+1)[i] for i,threshold in zip(g,thresholds))
            limits[g]=coords
            a=chronological(source,sha,n,coords)
            z=closed_prediction(q,sha,coords)
            assert a==z,("first cell discrepancy",sid,g,coords,a,z)
            assert int(a["used"])+int(a["remaining"])==coords[1]
            assert (a["value_json"] is not None)==(a["exit"]==0)
            status[a["code"]]+=1
            stages[a["stage"]]+=1
            table[g]=a
            for m in BAD:
                mod=chronological(source,sha,n,coords,m)
                if mod!=z:
                    mutation[m]["changed"]+=1
                    if mutation[m]["first"] is None:
                        mutation[m]["first"]={"subject":sid,"labels":g,"numeric":coords,
                                               "changes":{k:[z[k],mod[k]] for k in z if z[k]!=mod[k]}}
            cells.append([sid,g,coords,a])
        for a in labels:
            for j in range(3):
                if a[j]==len(LABELS)-1:
                    continue
                z=list(a); z[j]+=1; z=tuple(z)
                left,right = table[a],table[z]
                aa,zz = limits[a],limits[z]
                diff=changed(left,right,aa,zz,j)
                dh=changed(closed_prediction(q,sha,aa),closed_prediction(q,sha,zz),aa,zz,j)
                assert dh==diff,("first edge discrepancy",sid,a,z,j,diff,dh)
                rec=summary[j]
                rec["edges"]+=1
                rec["same" if not diff else "changed"]+=1
                rec["equal_numeric"]+=aa[j]==zz[j]
                rec["fields"].update(diff)
                rec["stages"][left["stage"]+" -> "+right["stage"]]+=1
                rec["remaining_down"]+=int(right["remaining"])<int(left["remaining"])
                rec["remaining_up"]+=int(right["remaining"])>int(left["remaining"])
                if aa[j]==zz[j]:
                    assert left==right and not diff
                edge=[sid,a,j,z,diff]
                edges.append(edge)
                if left["exit"]!=0 and right["exit"]!=0 and left["stage"]!=right["stage"]:
                    key=left["stage"]+" -> "+right["stage"]
                    masks.setdefault(key,edge)
        # Nonadjacent endpoint witness: no selected intermediate run is suppressed.
        a,z=(2,0,0),(2,2,0)
        key="entry_payment -> value_graph (nonadjacent)"
        masks.setdefault(key,[sid,a,1,z,changed(table[a],table[z],limits[a],limits[z],1)])
    assert len(subjects)==16 and len(cells)==1024 and len(edges)==2304
    assert len({(s,g) for s,g,_,_ in cells})==len(cells)
    assert len({(s,a,j,z) for s,a,j,z,_ in edges})==len(edges)
    assert all(v["changed"]>0 for v in mutation.values())
    assert set(masks)=={"source_read -> entry_payment","source_read -> body_payment",
                        "source_read -> value_graph","entry_payment -> body_payment",
                        "body_payment -> value_graph","entry_payment -> value_graph (nonadjacent)"}
    q={"legend":{"axis_order":AXES,"label_order":LABELS,
                 "cell":["subject_id","label_indices","numeric_allowances","phase_and_output_fields"],
                 "edge":["subject_id","from_labels","varied_axis","to_labels","changed_projected_fields"],
                 "paid_events":"includes successful zero-cost return; excludes any failed event",
                 "public_graph":"value_json is exact graph fragment, not enclosing report",
                 "internal_only":["stage","not_reached","paid_events","graph_failure_pass"]},
       "capacity":{"events":MAX_EVENTS,"nodes":MAX_NODES,"graph_bytes":MAX_GRAPH_BYTES},
       "maxima":{"events":max(len(x["events"]) for x in subjects),"nodes":max(x["nodes"] for x in subjects),
                 "graph_bytes":max(x["V"] for x in subjects)},
       "subjects":subjects,"cells":cells,"edges":edges,"counts":status,"stages":stages,
       "edges_by_axis":dict(zip(AXES,summary)),"first_masks":masks,"mutations":mutation,
       "first_discrepancies":{"cells":None,"edges":None}}
    return q

def main():
    p=argparse.ArgumentParser()
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--write",type=Path); g.add_argument("--check",type=Path)
    args=p.parse_args()
    r=run()
    b=(json.dumps(r,sort_keys=True,separators=(",",":"),ensure_ascii=True)+"\n").encode("utf-8")
    if args.write:
        args.write.write_bytes(b)
    else:
        assert args.check.read_bytes()==b, "artifact differs"
    print("rows",len(r["cells"]),"edges",len(r["edges"]),"source_fail/fuel_fail/value_fail/returned",r["counts"])
    print("maxima",r["maxima"],"edge detail",r["edges_by_axis"])
    for k,v in r["mutations"].items():
        print("mutation",k,v["changed"],"first",v["first"]["subject"],v["first"]["labels"])
    print("PASS: zero natural cell or edge discrepancies.")

if __name__=="__main__":
    main()
