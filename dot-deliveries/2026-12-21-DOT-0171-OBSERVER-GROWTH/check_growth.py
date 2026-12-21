#!/usr/bin/env python3
"""Standalone finite observer model. Does not import or run any Loom code."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
from pathlib import Path

PIN = "0f6015e48b41d4b4fd397a8b2576f6c147934bb1"
WIDTHS = (2, 3, 4)
INPUTS = (0, 1234567890)
THRESHOLDS = (1024, 65536, 1048576)
CAPS = {"occurrences_per_expanded_root": 10000, "bytes_per_rendered_sample": 200000,
        "nodes_per_graph": 128}
def blob(x):
    return json.dumps(x, separators=(",", ":"), ensure_ascii=True).encode("ascii")
def dcount(x):
    return len(str(x))
def packet(x):
    return (json.dumps(x, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode("ascii")
def digest(x):
    return hashlib.sha256(x).hexdigest()

def formula(w, d, n):
    """Independent closed lengths, summed over levels rather than unfolding nodes."""
    b, ell = max(1, n.bit_length()), dcount(n)
    S = sum(dcount(i) for i in range(1, d+1))
    gs = 63 + ell + d*(36+3*w) + (w+1)*S
    # At distance j from the root, exactly w**j occurrences.
    def lengths(i):
        leaves = w**i
        occ = (w**(i+1)-1)//(w-1)
        return occ, 2*(occ-leaves) + (ell+1)*leaves + occ-1
    occ, text = lengths(d)
    log = sum(lengths(i)[1] for i in range(1,d+1))
    cost = [0 if d == 0 else w*(b+d-1), (w+1)*d, 0, 2+d*(w+1)]
    total = sum(cost)
    f_prefix = sum(dcount(2+i*(3*w+2)+w*(b-1))+
                   dcount(total-(2+i*(3*w+2)+w*(b-1)))+4 for i in range(1,d+1))
    fr = log+f_prefix+d-1 if d else 1
    return dict(meter_A_R_T_W=cost, meter_total=total, meter_events=3+(w+3)*d,
        graph_nodes=d+1, graph_references=w*d, expanded_occurrences=occ,
        final_text_bytes=text, graph_bytes=gs, log_fragment_bytes=log,
        log_fragments_plus_final_bytes=log+text, frame_log_bytes=fr,
        primitive_log_bytes=fr+2*d)

class Store:
    def __init__(self):
        self.nodes=[("none", None)]
        self.indices={self.nodes[0]:0}
        self.hits=0
        self.inserts=0
    def intern(self,key):
        if key in self.indices:
            self.hits+=1
            return self.indices[key],0
        i=len(self.nodes)
        assert i<CAPS["nodes_per_graph"]
        self.indices[key]=i
        self.nodes.append(key)
        self.inserts+=1
        return i,1
    def part(self,v):
        kind,payload=self.nodes[v]
        return len(bin(payload)[2:]) if kind=="natural" else 1
    def local_header(self,v):
        k,p=self.nodes[v]
        return (("N"+str(p)) if k=="natural" else ("T"+str(len(p))) if k=="tuple" else "O")+"\n"
    def children(self,v):
        k,p=self.nodes[v]
        return p if k=="tuple" else ()
    def graph(self,v):
        """Manual Graph.render byte order, fresh first-encounter IDs."""
        ids,order,stack={},{},[v]
        while stack:
            x=stack.pop()
            if x in ids: continue
            assert len(ids)<CAPS["nodes_per_graph"]
            ids[x]=len(ids)
            order[ids[x]]=x
            stack.extend(reversed(self.children(x)))
        out=[b'{"root":"0","nodes":[']
        nodes=[]
        for j,x in order.items():
            k,p=self.nodes[x]
            s=b'{"id":'+blob(str(j))+b',"kind":'+blob(k)
            if k=="natural":
                s+=b',"decimal":'+blob(str(p))
            elif k=="tuple":
                s+=b',"fields":['+b",".join(blob(str(ids[y])) for y in p)+b"]"
            nodes.append(s+b"}")
        out += [b",".join(nodes), b"]}"]
        actual=b"".join(out)
        assert len(actual)<=CAPS["bytes_per_rendered_sample"]
        return actual, ids
    def iterative_text(self,root):
        stack,tokens=[root],[]
        bytes_used=0
        while stack:
            v=stack.pop()
            assert len(tokens)<CAPS["occurrences_per_expanded_root"]
            h=self.local_header(v).encode("ascii")[:-1]
            bytes_used+=len(h)+bool(tokens)
            assert bytes_used<=CAPS["bytes_per_rendered_sample"]
            tokens.append(h)
            stack.extend(reversed(self.children(v)))
        return b",".join(tokens),len(tokens)

def independent_graph(w,d,n):
    """For this family, assign IDs by the closed level map, then encode dictionaries."""
    records=[{"id":str(j),"kind":"tuple","fields":[str(j+1)]*w} for j in range(d)]
    records.append({"id":str(d),"kind":"natural","decimal":str(n)})
    return blob({"root":"0","nodes":records})

def recursive_text(w,i,n):
    """Alternative bounded expansion from the mathematical layer, not interner IDs."""
    assert 0<=i<=6
    seen=0
    def walk(j):
        nonlocal seen
        seen+=1
        assert seen<=CAPS["occurrences_per_expanded_root"]
        if j==0: return b"N"+str(n).encode("ascii")
        return b"T"+str(w).encode("ascii")+b","+b",".join(walk(j-1) for _ in range(w))
    result=walk(i)
    assert len(result)<=CAPS["bytes_per_rendered_sample"]
    return result,seen

def run(w,d,n):
    """Source-order model: build call expressions once, with a concrete immutable store."""
    src="def main[x]="+"dup["*d+"x"+"]"*d+"\n"+"def dup[t]=tuple["+",".join("t" for _ in range(w))+"]\n"
    wbody=("tuple", tuple(("slot",) for _ in range(w)))
    body=("slot",)
    for _ in range(d): body=("call", body)
    s=Store()
    arg,prep_new=s.intern(("natural",n))
    assert prep_new==1
    x,eval_prep=s.intern(("natural",n))
    assert arg==x and eval_prep==0
    A_R_T_W=[0,0,0,0]
    paid=0
    events=[]
    log=[]
    def pay(event,inv,scope):
        nonlocal paid
        before=paid
        for i,z in enumerate(inv): A_R_T_W[i]+=z
        paid+=sum(inv)
        events.append([event,list(inv),scope,before,paid])
    def visit(e,bound,scope):
        if e[0]=="slot":
            pay("variable",(0,0,0,1),scope)
            return bound
        if e[0]=="call":
            y=visit(e[1],bound,scope)
            pay("call",(0,0,0,1),scope)
            out=visit(wbody,y,1)
            pay("return",(0,0,0,0),1)
            return out
        assert e[0]=="tuple"
        fields=tuple(visit(f,bound,scope) for f in e[1])
        a=sum(s.part(z) for z in fields)
        pay("tuple",(a,len(fields)+1,0,0),scope)
        v,added=s.intern(("tuple",fields))
        assert added==1
        log.append((paid, added, v))
        return v
    pay("entry",(0,0,0,1),0)
    root=visit(body,x,0)
    pay("return",(0,0,0,0),0)
    assert len(log)==d and s.inserts==d+1 and s.hits==1
    # Interner-side fold counts expanded sizes without expanding the value.
    occurrences={}; text_size={};
    for v in range(1,len(s.nodes)):
        fields=s.children(v)
        occurrences[v]=1+sum(occurrences[z] for z in fields)
        text_size[v]=len(s.local_header(v))-1 + len(fields)+sum(text_size[z] for z in fields)
    graph,ids=s.graph(root)
    assert graph==independent_graph(w,d,n),(w,d,n)
    assert 0 not in ids and ids[root]==0
    references=sum(len(s.children(v)) for v in ids)
    log_fragments=sum(text_size[v] for _,_,v in log)
    frames_len=(sum(len(f"{p},{paid-p}:{k}:")+text_size[v] for p,k,v in log)
                +len(log)-1) if log else 1
    prim_len=frames_len+2*len(log)
    row=dict(meter_A_R_T_W=A_R_T_W,meter_total=paid,meter_events=len(events),
             graph_nodes=len(ids),graph_references=references,expanded_occurrences=occurrences[root],
             final_text_bytes=text_size[root],graph_bytes=len(graph),log_fragment_bytes=log_fragments,
             log_fragments_plus_final_bytes=log_fragments+text_size[root],frame_log_bytes=frames_len,
             primitive_log_bytes=prim_len)
    compare=row==formula(w,d,n)
    assert compare,(w,d,n,row,formula(w,d,n))
    witness=None
    peak_rendered=peak_occ=0
    if d<=6:
        v_text,k=s.iterative_text(root)
        assert (v_text,k)==recursive_text(w,d,n)
        peak_occ=k
        frame=[]; primitive=[]; small_fragments=[]
        for i,(p,k,v) in enumerate(log,1):
            actual,occ=s.iterative_text(v)
            assert (actual,occ)==recursive_text(w,i,n)
            peak_occ=max(peak_occ,occ)
            payload=f"{p},{paid-p}:{k}:".encode("ascii")+actual
            frame.append(payload)
            primitive.append(b"t:"+payload)
            small_fragments.append(actual)
        frame_log=b";".join(frame) if frame else b"-"
        prim_log=b";".join(primitive) if primitive else b"-"
        balance=f"{paid},0".encode("ascii")
        fa=b"|".join([b"returned",v_text,b"-",b"-",b"-",balance,frame_log,b"-"])
        pa=b"|".join([b"returned",v_text,b"-",b"-",b"-",balance,b"1",prim_log])
        peak_rendered=max(len(fa),len(pa),len(graph),len(v_text)+sum(map(len,small_fragments)))
        assert peak_rendered<=CAPS["bytes_per_rendered_sample"]
        assert (len(v_text),len(frame_log),len(prim_log),sum(map(len,small_fragments)))==(
                row["final_text_bytes"],frames_len,prim_len,log_fragments)
        witness=dict(text=v_text.decode("ascii"),graph=graph.decode("ascii"),
            log_fragments=[f.decode("ascii") for f in small_fragments],
            frame_answer=fa.decode("ascii"),primitive_answer=pa.decode("ascii"),events=events)
    row.update(width=w, depth=d, input=n, graph_sha256=digest(graph), source_sha256=digest(src.encode("ascii")),
        event_sha256=digest(blob(events)), store_nodes=len(s.nodes), fresh_tuple_insertions=d,
        frame_input_insertions=1,frame_input_reuses=1,
        bounded_byte_check=d<=6)
    return (row,src,witness,peak_rendered,peak_occ)

def variants(r):
    w,d,n=r["width"],r["depth"],r["input"]
    l0=1+dcount(n)
    W=r["meter_total"]
    repeats=W
    # A wrong call-by-text recurrence recomputes the argument for each written t.
    local_used=1
    for i in range(1,d+1):
        p=max(1,n.bit_length()) if i==1 else 1
        local_used=w*local_used+1+w+w*p+w+1
    repeats=1+local_used
    return [
        ("count_shared_field_once", "final_text_bytes", l0+3*d),
        ("expand_graph", "graph_nodes", r["expanded_occurrences"]),
        ("omit_commas_in_text", "final_text_bytes", r["final_text_bytes"]-r["expanded_occurrences"]+1),
        ("fixed_one_digit_ids", "graph_bytes", 63+dcount(n)+d*(37+4*w)),
        ("charge_argument_w_times", "meter_total", repeats),
        ("forget_earlier_log_entries", "log_fragments_plus_final_bytes",
         (2 if d else 1)*r["final_text_bytes"]),
    ]

def generate():
    rows,fixt,small,muts=[],[],[],{}
    counts=collections.Counter()
    peak={"graph_nodes":0,"graph_bytes":0,"bounded_sample_bytes":0,"expanded_root_occurrences":0}
    for w in WIDTHS:
        for d in range(33):
            for n in INPUTS:
                r,src,bytes_witness,p_bytes,p_occs=run(w,d,n)
                rows.append(r)
                fixt.append(dict(width=w,depth=d,input=n,source=src))
                for name,key,altered in variants(r):
                    m=muts.setdefault(name,{"field":key,"compared":0,"different":0,"first":None})
                    m["compared"]+=1
                    if altered!=r[key]:
                        m["different"]+=1
                        if m["first"] is None:
                            m["first"]={"width":w,"depth":d,"input":n,"expected":r[key],"altered":altered}
                peak["graph_nodes"]=max(peak["graph_nodes"],r["graph_nodes"])
                peak["graph_bytes"]=max(peak["graph_bytes"],r["graph_bytes"])
                if bytes_witness is not None:
                    counts["bounded_labels"]+=1
                    counts["bounded_final_text_replays"]+=1
                    counts["bounded_logged_fragment_replays"]+=d
                    peak["bounded_sample_bytes"]=max(peak["bounded_sample_bytes"],p_bytes)
                    peak["expanded_root_occurrences"]=max(peak["expanded_root_occurrences"],p_occs)
                    if (w,d,n) in ((2,0,0),(2,1,0),(2,2,0),(3,1,1234567890),(4,2,1234567890)):
                        small.append(dict(width=w,depth=d,input=n,source=src,**bytes_witness))
                counts["labels"]+=1
                counts["graph_byte_replays"]+=1
                counts["meter_event_checks"]+=r["meter_events"]
    measures=("graph_bytes","final_text_bytes","log_fragment_bytes",
              "log_fragments_plus_final_bytes","frame_log_bytes","primitive_log_bytes")
    crosses=[]
    for w in WIDTHS:
        for n in INPUTS:
            part=[r for r in rows if r["width"]==w and r["input"]==n]
            assert len(part)==33
            result={"width":w,"input":n}
            for measure in measures:
                result[measure]={str(t): next((r["depth"] for r in part if r[measure]>t),None)
                                 for t in THRESHOLDS}
            crosses.append(result)
    id_witness=[]
    for d in (9,10):
        byte=independent_graph(2,d,0)
        id_witness.append({"depth":d,"graph":byte.decode("ascii"),"graph_bytes":len(byte)})
    assert counts["labels"]==198 and counts["bounded_labels"]==42
    assert all(m["different"] for m in muts.values()) and len(muts)==6
    data=dict(pin=PIN,scope="Finite source-ordered author desk models; no native execution.",
        caps=CAPS,counts=dict(counts),peaks=peak,rows=rows,thresholds=crosses,mutations=muts)
    return {"GROWTH.json":data,"FIXTURES.json":fixt,"WITNESSES.json":{"small":small,"digit_boundary":id_witness}}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir", type=Path, default=Path("."))
    p.add_argument("--verify", action="store_true")
    args=p.parse_args()
    outputs=generate()
    for name,obj in outputs.items():
        b=packet(obj)
        q=args.output_dir/name
        if args.verify:
            assert b==q.read_bytes(),name
        else:
            q.write_bytes(b)
        print(name,len(b),digest(b))
    g=outputs["GROWTH.json"]
    print("counts",json.dumps(g["counts"],sort_keys=True))
    print("peaks",json.dumps(g["peaks"],sort_keys=True))
    for row in g["thresholds"]: print("thresholds", json.dumps(row,sort_keys=True))
    for k,v in g["mutations"].items(): print("mutant",k,json.dumps(v,sort_keys=True))
    print("PASS: exact model/closed-form comparisons and byte replays; no cap reached")

if __name__=="__main__":
    main()
