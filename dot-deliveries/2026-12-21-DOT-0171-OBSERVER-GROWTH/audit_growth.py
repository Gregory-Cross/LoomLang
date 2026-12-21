#!/usr/bin/env python3
"""Independent packet audit, no imports from the producer."""
import collections
import hashlib
import itertools
import json
import sys
from pathlib import Path

root=Path(sys.argv[1] if len(sys.argv)>1 else ".")
def read(name):
    return json.loads((root/name).read_bytes())
g=read("GROWTH.json")
f=read("FIXTURES.json")
wit=read("WITNESSES.json")
rows=g["rows"]
keys=list(itertools.product((2,3,4),range(33),(0,1234567890)))
def key(r):
    return (r["width"],r["depth"],r["input"])
assert keys==[key(r) for r in rows]==[key(r) for r in f]
assert len(set(keys))==198
def sha(b):
    return hashlib.sha256(b).hexdigest()
def compact(obj):
    return json.dumps(obj,separators=(",", ":")).encode("ascii")
def num_dig(i):
    return len(str(i))
index={}
for (w,d,n),r,source in zip(keys,rows,f):
    src=source["source"]
    assert src.count("\n")==2 and src.endswith("\n")
    main,dup=src.splitlines()
    x=main.removeprefix("def main[x]=")
    for _ in range(d):
        assert x.startswith("dup[") and x.endswith("]")
        x=x[4:-1]
    assert x=="x" and dup=="def dup[t]=tuple["+"t,"*(w-1)+"t]"
    assert sha(src.encode("ascii"))==r["source_sha256"]
    p=1
    while n>=1<<p:
        p+=1
    # Direct recurrence addition on labels, not the producer's closed formulas.
    curves=[(1, len(str(n))+1, 2)]
    for i in range(d):
        v,b,q=curves[-1]
        curves.append((w*v+1,w*(b+1)+2,q+1+w+(w*p if i==0 else w)+(1+w)))
    occ,last,cost=curves[-1]
    recorded=list(curves[1:])
    log=sum(b for _,b,_ in recorded)
    fsize=(sum(b+len(f"{q},{cost-q}:1:") for _,b,q in recorded)+d-1) if d else 1
    assert (occ,last,cost)==(r["expanded_occurrences"],r["final_text_bytes"],r["meter_total"])
    assert (log,log+last,fsize,fsize+2*d)==(r["log_fragment_bytes"],r["log_fragments_plus_final_bytes"],r["frame_log_bytes"],r["primitive_log_bytes"])
    # JSON graph constructed bottom-up, then ordered by descending layer. The strings
    # in the serialized graph are IDs, not construction/store counters.
    nodes=[{"id":str(d),"kind":"natural","decimal":str(n)}]
    for j in range(1,d+1):
        child_id=nodes[-1]["id"]
        nodes.append({"id":str(d-j),"kind":"tuple","fields":[child_id for _ in range(w)]})
    graph=compact({"root":"0","nodes":list(reversed(nodes))})
    assert (len(nodes),len(graph),sha(graph))==(r["graph_nodes"],r["graph_bytes"],r["graph_sha256"])
    assert sum(len(x.get("fields",[])) for x in nodes)==r["graph_references"]
    assert (r["store_nodes"],r["fresh_tuple_insertions"],r["frame_input_insertions"],r["frame_input_reuses"])==(d+2,d,1,1)
    a=(w*p if d else 0) + w*max(0,d-1)
    expected_inv=[a,(w+1)*d,0,2+(w+1)*d]
    assert r["meter_A_R_T_W"]==expected_inv and sum(expected_inv)==cost
    assert r["meter_events"]==3+(w+3)*d
    assert r["bounded_byte_check"]==(d<=6)
    index[(w,d,n)]=r
for t in g["thresholds"]:
    w,n=t["width"],t["input"]
    for k,expected in t.items():
        if k in ("width","input"):
            continue
        for m,d0 in expected.items():
            yes=[i for i in range(33) if index[w,i,n][k]>int(m)]
            assert d0==(min(yes) if yes else None)
for x in wit["small"]:
    w,d,n=key(x)
    r=index[w,d,n]
    txt="N"+str(n)
    fragments=[]
    for _ in range(d):
        txt=",".join(["T"+str(w)]+[txt]*w)
        fragments.append(txt)
    assert txt==x["text"] and fragments==x["log_fragments"]
    assert sha(x["graph"].encode("ascii"))==r["graph_sha256"]
    assert sha(compact(x["events"]))==r["event_sha256"]
    running=0
    tuples=[]
    for event,inv,owner,a,b in x["events"]:
        assert a==running and b==a+sum(inv)
        assert owner in (0,1)
        running=b
        if event=="tuple":
            assert owner==1
            tuples.append(b)
    assert running==r["meter_total"] and len(tuples)==d
    fragments_full=[f"{c},{running-c}:1:{t}" for c,t in zip(tuples,fragments)]
    frame_prefix="returned|"+txt+"|-|-|-|"+str(running)+",0|"
    assert x["frame_answer"]==frame_prefix+(";".join(fragments_full) or "-")+"|-"
    assert x["primitive_answer"]==frame_prefix+"1|"+(";".join("t:"+s for s in fragments_full) or "-")
for x in wit["digit_boundary"]:
    r=index[2,x["depth"],0]
    assert len(x["graph"].encode("ascii"))==x["graph_bytes"]==r["graph_bytes"]
    assert sha(x["graph"].encode("ascii"))==r["graph_sha256"]
for name,m in g["mutations"].items():
    x=m["first"]
    row=index[x["width"],x["depth"],x["input"]]
    assert row[m["field"]]==x["expected"]!=x["altered"]
assert [g["mutations"][m]["different"] for m in ("count_shared_field_once","expand_graph","omit_commas_in_text","fixed_one_digit_ids","charge_argument_w_times","forget_earlier_log_entries")]==[192,192,192,138,192,186]
print("PASS: 198 ordered exact source/row pairs, 198 graph digests, 108 threshold outcomes, 5 answer-byte and 2 ID-width witnesses, 6 mutation counts")
