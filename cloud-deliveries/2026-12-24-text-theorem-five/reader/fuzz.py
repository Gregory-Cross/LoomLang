"""Every token of each example changed in a few ways, every line deleted, doubled, exchanged with the next; which changed texts does textcheck3 accept?"""
import re,subprocess,sys,collections
from pathlib import Path
H=Path(__file__).resolve().parent; S=H.parent; T=S/"e3/reference/lean/E3-text/texts"; W=H/"fuzz"
kinds=collections.Counter(); got=collections.defaultdict(list)
def batch(doc,items):
    l=[]
    for i,(k,u) in enumerate(items): (W/("%d.c"%i)).write_bytes(u.encode()); l.append("%s %s\n"%(T/(doc+".json"),W/("%d.c"%i)))
    (W/"list").write_text("".join(l))
    o=subprocess.run([S/"textcheck3",W/"list"],capture_output=True,text=True)
    v={x.rsplit("/",1)[1][:-2]:x for x in o.stdout.splitlines() if x.endswith(".c")}
    assert len(v)==len(items),(len(v),len(items),o.stderr[-500:])
    for i,(k,u) in enumerate(items):
        a=v[str(i)].split(" /")[0]; kinds[a]+=1
        if a.startswith("accepted"): print("ACCEPTED",doc,k,flush=True)
for doc in sys.argv[1:]:
    t=(T/(doc+".c.txt")).read_text(); L=t.splitlines(keepends=True); items=[]; line=lambda p:t.count("\n",0,p)+1
    for m in re.finditer(r'"[^"]*"|\w+|[^\w\s]|\s',t):
        a,b=m.span(); x=m[0]; alt=[]
        if re.fullmatch(r"\d+",x): alt=[str(int(x)+1),"0"+x,x+"u",str(int(x)+2**64)]+([str(int(x)-1)] if int(x) else ["1"])
        elif x[0]=='"': alt=[x[:-1]+'x"','""','NULL',x+'""',x[0]+"\\"+x[1:] ]
        elif x in "\n ": alt=["","  "," \n","\r\n"]
        elif re.match(r"\w",x): alt=[x+"x","true" if x=="false" else "false", ""]
        else: alt=["",x+x]
        for y in alt:
            if y!=x: items.append(("%d: %r -> %r in %s"%(line(a),x,y,L[line(a)-1].strip()[:110]),t[:a]+y+t[b:]))
    for i in range(len(L)):
        items.append(("%d deleted %s"%(i+1,L[i][:70]),"".join(L[:i]+L[i+1:]))); items.append(("%d doubled %s"%(i+1,L[i][:70]),"".join(L[:i]+[L[i]]+L[i:])))
        if i+1<len(L) and L[i]!=L[i+1]: items.append(("%d exchanged %s"%(i+1,L[i][:70]),"".join(L[:i]+[L[i+1],L[i]]+L[i+2:])))
    print(doc,len(items),flush=True)
    for i in range(0,len(items),1500): batch(doc,items[i:i+1500])
print(dict(kinds))
