"""Independent refcount/delta replay checker for the proposed normalized ledger.

Not an E3 parser or execution checker. Correctness requires complete,
faithful owner actions, row operands and source binding as specified.
"""
from collections import Counter
from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent
def demand(p,why):
    if not p:raise ValueError(why)
def size(n):
    if n["kind"]=="nat":return max(1,n["value"].bit_length())
    return len(n["children"])+1
def rowprice(row,ns):
    def h(v):return size(v) if v["kind"]=="nat" else 1
    if row in ("top.entry","literal.read","local.read","call.ordinary"):return 1,0
    if row=="tuple.form":return sum(map(h,ns))+1+len(ns),1+len(ns)
    if row=="case.form":return h(ns[0])+2,2
    op=row.split(".")[0]; u,v=ns; a,b=h(u),h(v)
    if u["kind"]!="nat" or v["kind"]!="nat":
        demand(row==op+".wrong-kind","wrong-kind label");return a+b+1,0
    p=(2*(a+b+2)).bit_length();m=max(a,b)
    if op=="add":return a+b+3*(m+1)+4*p,max(1,(u["value"]+v["value"]).bit_length())
    if op=="sub":return a+b+a+4*p+2*(m+1),max(1,max(u["value"]-v["value"],0).bit_length())
    demand(row==("compare.same-width" if a==b else "compare.different-width"),"compare label")
    return a+b+4+4*p+(2*m if a==b else 0),2
def check(d,r):
    demand(d["name"]==r["name"],"name");h=hashlib.sha256(json.dumps(d,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest()
    demand(h==r["document_sha256"],"document binding")
    nodes={};counts=Counter();holders={};frames=[];seen=set();tokens=set();framesseen=set();visits=Counter()
    W,C=d["grant"];built=0;terminal=False;closed=False;failure_args=None;paid=[]
    curr=0;peak=None;paid_peak=None;trace=[]
    def inc(x):
        demand(x in nodes,"retain nonexistent value");counts[x]+=1
    def dec(x):
        nonlocal curr
        pending=[x]
        while pending:
            t=pending.pop();demand(counts[t]>0,"debit without owner")
            counts[t]-=1
            if not counts[t]:
                n=nodes.pop(t);curr-=size(n);del counts[t];pending.extend(n["children"])
    def newholder(t,n):
        demand(t not in holders and t not in tokens,"holder reused");tokens.add(t);inc(n);holders[t]=n
    for i,line in enumerate(r["rows"]):
        kind=line["kind"];acts=line["actions"]
        demand(not closed,"line after closed")
        if kind=="init":
            demand(i==0 and acts==[a for p in d["pool"] for a in (["new",p,d["pool"][p]],["retain","pool:"+p,p])],"bad initial pool")
        elif kind=="commit" or kind=="refuse":
            demand(not terminal,"paid/refused after terminal")
            s=line["site"];visits[s]+=1;demand(visits[s]==line["visit"],"visit")
            demand(all(t in holders for t in line["operands"]),"missing operand")
            ns=[nodes[holders[t]] for t in line["operands"]]
            w,c=rowprice(line["row"],ns);demand(line["pair"]==[w,c],"price")
            if kind=="commit":
                demand(W>=w and C>=c,"unfunded commit")
                demand(sum(size(a[2]) for a in acts if a[0]=="new")==c,"formation debit")
                W-=w;C-=c;built+=c
            else:
                demand(not acts and (W<w or C<c),"invalid refusal")
                demand(line["axis"]==("work" if W<w else "construction"),"axis")
        elif kind=="failure.transfer":
            demand(not terminal and failure_args is None,"failure repeated")
            failure_args=[holders[a[1]] for a in acts if a[0]=="move"]
            demand(line["arguments"]==failure_args,"failure argument vector")
        elif kind=="terminal":
            demand(not terminal and not acts,"bad terminal");terminal=True
            if line["end"]=="failure":
                demand(failure_args==line["arguments"] and failure_args is not None,"failure vector")
                demand([holders.get("failure:"+str(j)) for j in range(len(failure_args))]==failure_args,"lost failure holder")
            if line["end"]=="return":demand(holders.get("result")==line["result"],"return holder")
        elif kind in ("cleanup","unwind.frame","close.pool","closed"):
            demand(terminal,"cleanup before end")
        else:demand(not terminal,"structural action after terminal")
        for a in acts:
            op=a[0]
            if op=="new":
                x,n=a[1:];demand(x not in seen and all(y in nodes and counts[y]>0 for y in n["children"]),"invalid/back edge or reused allocation")
                demand(n["kind"] in ("nat","case","tuple"),"kind")
                if n["kind"]=="nat":demand(type(n["value"]) is int and n["value"]>=0 and not n["children"],"nat")
                elif n["kind"]=="case":demand(len(n["children"])==1,"case arity")
                seen.add(x);nodes[x]=n;counts[x]=0;curr+=size(n)
                for y in n["children"]:inc(y)
            elif op=="retain":newholder(a[1],a[2])
            elif op=="drop":
                demand(a[1] in holders,"unknown drop");dec(holders.pop(a[1]))
            elif op=="move":
                demand(a[1] in holders and a[2] not in tokens,"invalid move")
                holders[a[2]]=holders.pop(a[1]);tokens.add(a[2])
            elif op=="open":
                demand(a[1] not in framesseen,"frame reused");framesseen.add(a[1]);frames.append(a[1])
            elif op=="close":
                demand(frames and frames[-1]==a[1] and not any(t.startswith("bind:"+a[1]+":") for t in holders),"open binder or wrong frame")
                frames.pop()
            else:raise ValueError("unknown action")
        demand(all(n>0 for n in counts.values()),"unowned fresh allocation")
        for t in holders:
            if t.startswith("bind:"):demand(t.split(":")[1] in frames,"binding outside open frame")
        def key(x):
            n=nodes[x];return (n["kind"],json.dumps(n["value"],sort_keys=True),tuple(key(y) for y in n["children"]))
        distinct={key(x):size(nodes[x]) for x in nodes}
        b=sum(t.startswith("bind:") for t in holders);f=len(frames);amount=curr+b+f
        s={"value_cells":curr,"content_cells":sum(distinct.values()),"frames":f,"bindings":b,"amount":amount,
           "content_amount":sum(distinct.values())+b+f,"holders":len(holders),"live_nodes":len(nodes),"built":built,"available":[W,C]}
        demand(s==line["snapshot"],"snapshot mismatch at row "+str(i))
        point={"row":i,"kind":kind,"site":line.get("site"),"visit":line.get("visit"),**s}
        trace.append(point)
        if peak is None or amount>peak["amount"]:peak=point
        if kind=="commit":
            paid.append(point)
            if paid_peak is None or amount>paid_peak["amount"]:paid_peak=point
        if kind=="closed":
            demand(not holders and not frames and not nodes and not acts,"cleanup incomplete");closed=True
    demand(terminal and closed and len(trace)>0,"incomplete ledger")
    return {"name":d["name"],"total_built":built,"initial":trace[0],"peak":peak,"paid_peak":paid_peak,
            "paid":paid,"trace":trace,"status":next(x["end"] for x in r["rows"] if x["kind"]=="terminal")}
if __name__=="__main__":
    docs=[json.loads(x) for x in (P/"DOCUMENTS.jsonl").read_text().splitlines()]
    results=[check(d,json.loads((P/("RECORD-%02d.json"%i)).read_bytes())) for i,d in enumerate(docs,1)]
    (P/"REPLAY.json").write_text(json.dumps(results,indent=1)+"\n")
    print("check of",len(results),"records and",sum(len(x["trace"]) for x in results),"atomic snapshots; all matched")
