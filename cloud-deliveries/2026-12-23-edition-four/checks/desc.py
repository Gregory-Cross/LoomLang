"""descriptor.json against the page's reviewer's evaluator (brought to the decisions), all x,y with widths <=7, and all divisions counted: which c occur."""
import sys,json; S=sys.argv[1]; sys.path.insert(0,S+"/own4"); import e4
D=json.load(open(S+"/pg/page/descriptor.json")); bits=e4.bits; bad=n=0
seen={}
for x in range(128):
  for y in range(128):
    a,b=bits(x),bits(y); m=max(a,b); u=2**b-1; l=0 if b==1 else 2**(b-1); L=dict(x=x,y=y,a=a,b=b,m=m,u=u,l=l,bits=bits,max=max,min=min)
    for r,q in D["rows"].items():
        if not isinstance(q,dict) or "gamma" not in q: continue
        op,_,k=r.partition(".")
        if op=="divmod" and k!=("zero" if y==0 else "short" if a<b else "funded") : continue
        if k=="wrong-kind" : continue
        def ev(e):
            e=str(e)
            return e
        try:
            G=dict(L)
            for f in ("R","p","T","gamma","work"):
                v=q[f]
                if isinstance(v,list): v=next(z[-1] for z in v if z[0]=="else" or eval(z[0],{},G))
                G[f]=eval(v,{},G)
        except Exception as e: print("skip",r,q,e); raise
        c=q["c"]
        n+=1
        if r=="divmod.short" and (G["work"]!=3*a+b+8+8*bits(2*(a+b+2)) or G["gamma"]!=a+4): bad+=1
        if r=="divmod.funded" : seen.setdefault((a,b),set()).add(eval(c.split(";")[0],{},G))
print(n,"rows evaluated,",bad,"bad short rows")
print("exceptions to max(5,a-b+4)..a+4:",{k:sorted(set(range(max(5,k[0]-k[1]+4),k[0]+5) if k[1]>1 else [k[0]+4])^v) for k,v in seen.items() if set(range(max(5,k[0]-k[1]+4),k[0]+5) if k[1]>1 else [k[0]+4])!=v})
