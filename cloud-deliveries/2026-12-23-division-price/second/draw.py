"""python3 draw.py VARIANT N : drawn starts to data/drawn-VARIANT.jsonl. Budgets lie at the price of the VARIANT: the
start is first run with much (program A), then given what it needs, one less of either, or no construction."""
import sys, os, json, random, collections
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H+"/writer"]
import writer
V,N=sys.argv[1],int(sys.argv[2]); R=random.Random("second-"+V); CH=dict(writer.CHOICES,variant=V)
OPS=["mul","divmod","divmod","divmod","shl","shr","and","or","xor"]; tally=collections.Counter()
def num(w): return 0 if w==1 and R.random()<.5 else R.randrange(2**(w-1),2**w) if R.random()<.8 else R.choice([2**(w-1),2**w-1])
def pair(op):
    k=R.choice(["small","small","equal","wide","long","unit","divides"]); w=R.randrange(2,40)
    if op=="shl": return k,(num(R.randrange(1,60)),num(R.randrange(1,8)) if k!="long" else num(R.choice([R.randrange(8,13),R.randrange(40,665)])))
    if op=="shr" and k!="long": return k,(num(R.randrange(1,300)),num(R.randrange(1,10)))
    if k=="small": return k,(num(R.randrange(1,8)),num(R.randrange(1,8)))
    if k=="equal": return k,((num(w),)*2 if R.random()<.3 else (num(w),num(w)))
    if k=="wide": return k,(num(R.randrange(1,140)),num(R.randrange(1,140)))
    if k=="long": return k,tuple(R.randrange(10**(d-1),10**d) for d in (R.randrange(1,201),R.randrange(1,201)))
    if k=="unit": q=[R.randrange(2),num(R.randrange(1,70))]; R.shuffle(q); return k,tuple(q)
    y=num(w) or 1; return k,(y*num(R.randrange(1,30))+R.choice([0,0,y-1]),y)
def doc(i):
    op=R.choice(OPS); k,(x,y)=pair(op); form=R.choice(["plain"]*6+["shared","computed","nested","wrong","call","twice"])
    if op=="shl" and (form=="nested" or form=="shared" and x>3000): form="plain"          # a computed amount could be astronomically large
    pool={"x":x}; ref=lambda v: next((l for l,z in pool.items() if z==v),None)
    def lit(v,name):
        l=ref(v)
        if l is None: pool[name]=v; l=name
        return ["literal",l]
    S={"n":["prim",op,["a","b"]],"a":["local","d.p"],"b":lit(y,"y")}; defs={}; site="n"; at="d"
    if form=="shared": S={"n":["prim",op,["a","a"]],"a":["literal","x"]}
    if form=="computed": S["b"]=["prim","sub",["e","f"]]; S["e"]=lit(y,"y"); S["f"]=lit(R.choice([y,0]),"z")
    if form=="nested": S.update(n=["prim",op,["a","m"]],m=["get","t","one"],t=["prim","divmod",["c","b"]],c=["literal","x"],one=lit(R.randrange(2),"o"))
    if form=="wrong": S[R.choice("ab")]=["tuple",R.choice([[],["u"]])]
    if form=="wrong" and any(s[0]=="tuple" and s[1] for s in S.values()): S["u"]=["literal","x"]
    if form=="call": defs={"f":{"parameters":["q","r"],"root":"n","sites":{"n":["prim",op,["g","h"]],"g":["local","f.q"],"h":["local","f.r"]}}}; S["n"]=["call","f",["a","b"]]; at="f"
    if form=="twice": S={"n":["let","l","k"],"l":["prim",op,["a","b"]],"a":S["a"],"b":S["b"],"k":["prim","divmod",["v","u"]],"v":["literal","x"],"u":["literal",S["b"][1]]}; site=R.choice("lk")
    D={"batch":"DRAW","start":"%s-%s-%s-%d"%(op,form,k,i),"context":{"admission":"A","admission_map":"M","build":"B","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"P","schedule":"no-external-interruption","scope":"serial-root"},
       "pool":pool,"admissions":{"h":"x"},"offered":["h"],"builtin_pool":[],"grant":{"W":10**9,"C":10**9},"declarations":[],
       "program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":"n","sites":S},**defs}},"selection":[at,site,1]}
    _,_,F=writer.write(json.dumps(D),"ordinary",CH); me=next((f for f in F if f["site"]==at+"."+site and f["event"] in OPS),None)
    if me is None or me["w"] is None: W,C=R.choice([(R.randrange(3,60),R.randrange(9)),(10**6,3)]); b="certified or not reached"
    else:
        i=F.index(me); w0=sum(f["w"] for f in F[:i]); c0=sum(f["c"] for f in F[:i]); w,c=me["w"],me["c"]
        b=R.choice(["at","at","w-1","c-1","C0","both-1","much","little"]); W,C=w0+w,c0+c
        if b=="w-1": W-=1
        if b=="c-1": C=max(0,C-1)
        if b=="C0": C=c0
        if b=="both-1": W-=1; C=max(0,C-1)
        if b=="much": W+=R.randrange(9999); C+=R.randrange(9999)
        if b=="little": W=max(0,w0+R.randrange(w)); C=c0+R.randrange(c+1)
    D["grant"]={"W":W,"C":C}; h=R.choice([None,None,None,"before-quote","hold","commit"])
    if h: D["context"]["schedule"]={"selection":[at,site,1],"after":h,"cause":"drawn"}
    tally[op]+=1; tally["form "+form]+=1; tally["budget "+b]+=1; tally["stop "+str(h)]+=1; tally["pair "+k]+=1
    return D
with open(H+"/data/drawn-%s.jsonl"%V,"w") as f:
    for i in range(N): f.write(json.dumps(doc(i),sort_keys=True,separators=(",",":"))+"\n")
print(V,dict(tally))
