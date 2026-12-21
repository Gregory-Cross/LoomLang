#!/usr/bin/env python3
"""Independent exported-evidence audit; no author-model or Loom source imports."""
import hashlib
from itertools import product
import json,sys
from pathlib import Path

d=json.loads(Path(sys.argv[1] if len(sys.argv)>1 else "CLASSES.json").read_bytes())
h=[hashlib.sha256() for _ in range(3)]
pnl={"all":{},"natural":{}}
allrows=[]
wlen=[1]*2+[2]*2+[3]*4+[4]*8+[5]*16

def ser(x):
    return json.dumps(x,separators=(",",":"),sort_keys=True).encode("ascii")

def hd(x):
    return hashlib.sha256(ser(x)).hexdigest()

def append(i,op,x,k,flipped):
    head13=[0,[],12]
    mkx="N%d"%x
    kv="T0" if k is None else "N%d"%k
    if k is None:
        left,right=(mkx,kv) if flipped else (kv,mkx)
        txt1,txt2=("x","tuple[]") if flipped else ("tuple[]","x")
        a,b=(wlen[x],1) if flipped else (1,wlen[x])
        result="O"
        invoice=[a+b,0,0,1]
        prep=["O"]
        start=["O",mkx]
        end=start+["T0"]
        added=0
        kind="wrong-kind/"+op
        fol="t:%d,%d:1:T0"%(2+flipped,1022-flipped)
    else:
        left,right=(kv,mkx) if flipped else (mkx,kv)
        txt1,txt2=(str(k),"x") if flipped else ("x",str(k))
        x1,x2=(k,x) if flipped else (x,k)
        a,b=wlen[x1],wlen[x2]
        peak=sorted([a,b])[-1]
        if op=="add": invoice=[a+b,peak+1,0,peak]; z=x1+x2
        if op=="sub": invoice=[a+b,a,0,peak]; z=(x1-x2+abs(x1-x2))//2
        if op=="mul": invoice=[a+b,a+b,0,a*b]; z=x1*x2
        result="N%d"%z
        prep=["O",kv]
        start=list(dict.fromkeys(prep+[mkx]))
        end=list(dict.fromkeys(start+[result]))
        added=len(end)-len(start)
        kind=op
    src="def main[x]="+op+"["+txt1+","+txt2+"]"
    head1=[0,[0],16]
    head2=[0,[1],src.index(",")+1]
    u=3+sum(invoice)
    if k is not None:
        fol="n:%d,%d:%d:%s"%(u,1024-u,added,result)
    tail=f"returned|{result}|-|-|-|{u},{1024-u}|1|{fol}"
    # Assemble the finite proof trace from the ordered positions, not a state machine.
    prep_trace=[["make:argument",None,None,0,0],["entry",None,[0,0,0,1],0,1]]
    if k is not None:
        prep_trace.insert(0,["make:reader",[head2,head1][flipped],None,0,0])
        node_type=["literal","variable"] if flipped else ["variable","literal"]
    else:
        node_type=["variable","tuple"] if flipped else ["tuple","variable"]
    for j,(hdr,tag) in enumerate(zip([head1,head2],node_type),1):
        block=[0,1,0,0] if tag=="tuple" else [0,0,0,1]
        prep_trace.append([tag,hdr,block,j,j+1])
        if tag=="tuple":prep_trace.append(["make:tuple",hdr,None,j+1,j+1])
    prep_trace.append([kind,head13,invoice,3,u])
    if k is not None: prep_trace.append(["make:natural",head13,None,u,u])
    prep_trace.append(["return",head13,[0,0,0,0],u,u])
    row={"op":op,"operands":[left,right],"invoice":invoice,"site":head13,"read_table":prep,
         "prep_added":len(start)-len(prep),"initial_table":start,"final_table":end,"result_added":added,
         "pre_primitive":3,"used":u,"result":result,"log":fol,"response":tail,"events":prep_trace}
    out=[i,[op,x,k,flipped],src,row]
    allrows.append(out)
    b=ser(out)+b"\n"
    h[0].update(b)
    h[1 if k is not None else 2].update(b)
    zz={"log":fol,"full":tail,"full+operator":[tail,op],"full+operands":[tail,left,right],
        "full+invoice":[tail,*invoice],"full+position":[tail,head13]}
    for panel in ["all","natural"] if k is not None else ["all"]:
        for name,f in zz.items():
            pnl[panel].setdefault(name,{}).setdefault(ser(f),[]).append(i)

for i,(op,x,k,r) in enumerate(product(("add","sub","mul"),range(32),range(32),(0,1))):
    append(i,op,x,k,r)
for i,(op,x,r) in enumerate(product(("add","sub","mul"),(0,7),(0,1)),6144):
    append(i,op,x,None,r)
assert d["row_sha256"]==dict(zip(("all","natural","controls"),(q.hexdigest() for q in h)))
assert len(allrows)==d["counts"]["labels"]==6156
assert d["counts"]["max_use"]==max(r["used"] for a,b,c,r in allrows)==48
assert all(r==allrows[r[0]] for r in d["witnesses"])

for panel,modes in pnl.items():
    for mode, classes in modes.items():
        m=list(classes.values())  # ordered by insertion of smallest representative
        export=d["partitions"][panel][mode]
        assert export["member_partition_sha256"]==hd(m)
        def ident(i):
            r=allrows[i][3]
            return (r["op"],*r["operands"])
        meta=[]
        for ids in m:
            distinct=list(dict.fromkeys(ident(j) for j in ids))
            sample=next((j for j in ids if ident(j)!=distinct[0]),None)
            meta.append([len(ids),len(distinct),ids[0],sample])
        assert export["class_rows"]==meta
        assert export["classes"]==len(m)
        assert export["genuinely_ambiguous_classes"]==sum(x[1]>1 for x in meta)

pairs={k:(allrows[i][3],allrows[j][3]) for k,(i,j) in d["pairs"].items()}
for k in ("specified_add","min_cross_operator_same_full","min_different_invoice_same_full","same_operator_different_invoice_same_full"):
    a,b=pairs[k]
    assert a["response"] == b["response"]
a,b=pairs["min_cross_operator_same_full"]
assert a["op"]!=b["op"] and a["invoice"]==b["invoice"] and a["operands"]==b["operands"]==["N0","N0"]
for k in ("min_different_invoice_same_full","min_different_invoice_same_balance","same_operator_different_invoice_same_full"):
    a,b=pairs[k]
    assert a["invoice"]!=b["invoice"] and a["used"]==b["used"]
a,b=pairs["same_log_not_full_wrong_kind"]
assert a["log"]==b["log"] and a["response"]!=b["response"]
a,b=pairs["alias_add_2_5"]
assert a["op"]==b["op"] and a["operands"]==b["operands"] and a["response"]==b["response"]

for name,(n,(i,original,altered)) in d["mutations"].items():
    assert n>0 and original==allrows[i][3]["response"] and original!=altered
    kind="t" if i>=6144 else "n"
    fields=original.split("|")
    k,paid,addition,v=fields[7].split(":")
    assert k==kind and paid in ("8,1016","2,1022")  # smallest witnesses
    if name in ("omit_hits","hide_tuple"):fields[7]="-"
    if name=="count_all_as_added":fields[7]=f"{k}:{paid}:1:{v}"
    if name=="pre_debit":fields[7]=f"{k}:3,1021:{addition}:{v}"
    if name=="log_argument_prep":fields[7]="n:0,1024:0:N0;"+fields[7]
    if name=="invent_wrong_kind_natural":fields[7]+=";n:6,1018:0:N0"
    assert "|".join(fields)==altered
print("PASS: 6,156 reconstructed row hashes, 12 partitions with every class row and membership hash, {} full witnesses, 6 minimal mutation projections".format(len(d["witnesses"])))
