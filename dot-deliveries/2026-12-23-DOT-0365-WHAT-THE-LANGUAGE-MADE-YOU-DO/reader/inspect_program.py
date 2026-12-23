"""Independent traversal of the bound PROGRAM graph, no import of checker."""
import collections,json,hashlib,pathlib
from dataclasses import dataclass
P=pathlib.Path("../q0365/inputs/dot-deliveries/2026-12-23-DOT-0353-PELLS-EQUATION-WITH-EVIDENCE/PROGRAM.json")
raw=P.read_bytes()
assert hashlib.sha256(raw).hexdigest()=="b211d875cdc1963e5cae8a72189c28bdf6f725e691e607c1b94986ad745f87c2"
doc=json.loads(raw);defs=doc["program"]["definitions"]
@dataclass(frozen=True)
class Tag:
    name:str
    number:int
    payload:object=()
def width(x): return max(1,x.bit_length())
def h(x):return width(x) if type(x)==int else 1
visits=collections.Counter();charged=collections.Counter();calls=collections.Counter();trace=[];act_count=collections.Counter();products=[];outer=[];activation=0
def tally(a,b,c):return tuple(x+y for x,y in zip(a,(1,b,c)))
def pay(d,s,row,w,c,aid):
    charged[(d,s,row)]=tally(charged.get((d,s,row),(0,0,0)),w,c)
    trace.append((aid,d,s,row,w,c))
def totals(xs):
    return tuple(sum(row[k] for row in xs) for k in (0,1,2))
def measure(lo,hi):
    return (hi-lo,sum(x[4] for x in trace[lo:hi]),sum(x[5] for x in trace[lo:hi]))
def enter(d,args):
    global activation
    activation+=1;aid=activation;act_count[d]+=1
    f=defs[d]
    if d in ("main","loop","finish","pair"):
        outer.append([aid,d,args])
    if "root" in f:
        env={d+"."+p:v for p,v in zip(f["parameters"],args)}
        return expr(d,f["root"],env,aid)
    for i,rule in enumerate(f["rules"]):
        env={}
        def match(p,v):
            if p[0]=="var":env[d+".r"+str(i)+"."+p[1]]=v;return True
            return isinstance(v,Tag) and (v.name,v.number)==tuple(p[1:3]) and (not p[3] and v.payload==() or p[3] and match(p[3][0],v.payload))
        if all(match(p,v) for p,v in zip(rule["patterns"],args)):
            return expr(d,rule["body"],env,aid)
    raise AssertionError("unmatched")
spans=[]
def expr(d,s,env,aid):
    lo=len(trace);v=_expr(d,s,env,aid);spans.append((d,s,aid,measure(lo,len(trace)),v));return v
def _expr(d,s,env,aid):
    n=defs[d]["sites"][s];op=n[0];visits[(d,s)]+=1
    def ev(t):return expr(d,t,env,aid)
    def q(row,w,c):pay(d,s,row,w,c,aid)
    if op=="literal":
        q(op,1,0);v=doc["pool"][n[1]];return () if v==["tuple",[]] else v
    if op=="local":q(op,1,0);return env[n[1]]
    if op=="let":
        x=ev(n[1]);return expr(d,n[2],dict(env,**{d+"."+s:x}),aid)
    if op=="case_of":
        x=ev(n[1]);assert isinstance(x,Tag) and x.name==n[2]
        for i,(j,t) in enumerate(n[3]):
            if j==x.number:return expr(d,t,dict(env,**{d+"."+s+".b"+str(i):x.payload}),aid)
        raise AssertionError("untaken")
    if op=="case":
        x=ev(n[3]);q(op,h(x)+2,2);return Tag(n[1],n[2],x)
    if op=="tuple":
        x=tuple(ev(t) for t in n[1]);q(op,sum(map(h,x))+len(x)+1,len(x)+1);return x
    if op=="call":
        begin=len(trace);args=[ev(t) for t in n[2]];q("call",1,0)
        body_start=len(trace);calls[(d,s,n[1])]+=1
        v=enter(n[1],args)
        if n[1]=="mul" and d not in ("mul","ladder"):
            products.append((aid,d,s,args,v,measure(begin,len(trace)),measure(body_start,len(trace))))
        return v
    if op=="get":
        t,i=ev(n[1]),ev(n[2]);assert isinstance(t,tuple) and type(i)==int and i<len(t)
        q(op,2+width(i),0);return t[i]
    if op=="length":
        x=ev(n[1]);assert isinstance(x,tuple)
        q(op,1+width(len(x)),width(len(x)));return len(x)
    if op=="prim":
        x,y=map(ev,n[2]);assert type(x)==int and type(y)==int
        a,b=width(x),width(y);m=max(a,b);p=width(2*(a+b+2));op=n[1]
        if op=="add":
            v=x+y;q(op,a+b+3*(m+1)+4*p,width(v));return v
        if op=="sub":
            v=max(0,x-y);q(op,a+b+a+4*p+2*(m+1),width(v));return v
        assert op=="compare"
        q(op,a+b+4+4*p+(2*m if a==b else 0),2)
        return Tag("order",0 if x<y else 1 if x==y else 2)
    raise AssertionError(n)
def site_summary():
    for d,f in defs.items():
        static=collections.Counter(n[0] if n[0]!="prim" else n[1] for n in f["sites"].values())
        dynamic=collections.Counter()
        for s,n in f["sites"].items():dynamic[n[0] if n[0]!="prim" else n[1]]+=visits[d,s]
        ds=[v for (dd,s,r),v in charged.items() if d==dd]
        print("DEF",d,"static",len(f["sites"]),dict(static),"activations",act_count[d],"visits",sum(dynamic.values()),dict(dynamic),"paid",totals(ds))
v=(13,649,180,0,3,((3,4,1),(1,3,1),(2,3,1),(1,4,1),(3,1,6)))
pay("main","entry","entry",1,0,0)
r=enter("main",[v]);assert r==Tag("pell",0)
print("RESULT",r,"E,W,C",measure(0,len(trace)),"site_visits",sum(visits.values()),"activations",activation)
assert measure(0,len(trace))[1:]==(23237,1968)
site_summary()
for row in outer:
    if row[1]=="loop":print("LOOP",row[0],"i",row[2][4],"previous convergents",row[2][8:13])
    else:print("OUTER",row[0],row[1],str(row[2]))
print("PRODUCTS",len(products))
for r in products:print(*r)
for d in ("main","loop","finish","pair"):
    print("CALLS",d)
    for (dd,s,target),count in calls.items():
        if dd==d:print(s,target,count)
for d in ("main","loop","finish","pair"):
    print("STATIC DUPLICATED COMPARE continuation",d)
    f=defs[d]
    for s,n in f["sites"].items():
        if n[0]=="case_of":
            # Syntactic branch-tree canonical form with lexical renaming for internal binders.
            def canon(t,env):
                k=f["sites"][t];op=k[0]
                def ce(c):return canon(c,env)
                if op=="local":return (op,env.get(k[1],k[1]))
                if op=="literal":return tuple(k)
                if op=="let":return (op,ce(k[1]),canon(k[2],dict(env,**{d+"."+t:"let"+str(len(env))})))
                if op=="case_of":
                    return (op,ce(k[1]),k[2],tuple((j,canon(c,dict(env,**{d+"."+t+".b"+str(i):"arm"+str(len(env))}))) for i,(j,c) in enumerate(k[3])),None if k[4] is None else ce(k[4]))
                if op in ("call","prim"):return (op,k[1],tuple(map(ce,k[2])))
                if op=="tuple":return (op,tuple(map(ce,k[1])))
                if op=="case":return (op,k[1],k[2],ce(k[3]))
                return tuple([op]+[ce(c) for c in k[1:]])
            ar=n[3]; cs=[canon(t,{d+"."+s+".b"+str(i):"arm"}) for i,(j,t) in enumerate(ar)]
            eq=[(ar[i][0],ar[j][0],ar[i][1],ar[j][1]) for i in range(len(ar)) for j in range(i+1,len(ar)) if cs[i]==cs[j]]
            if eq:print(s,eq,"visits",visits[d,s])

def spansum(d,sites):
    return totals([v for dd,s,aid,v,x in spans if dd==d and s in sites])
shape=totals([spansum("main",["s1"]),spansum("loop",["s5"])])
shape_inner=totals([spansum("main",["s3"]),spansum("loop",["s7"])])
print("SHAPE whole",shape,"inner",shape_inner,"wrapper delta",tuple(a-b for a,b in zip(shape,shape_inner)))
print("NAT full guards",totals([spansum("main",["s35","s42","s49","s56","s63","s101"]),spansum("loop",["s27","s34","s41"])]))
print("REPEATED a0+m second",spansum("loop",["s99","s222","s397","s520"]))
print("REPEATED products second",spansum("finish",["s52","s60"]))
print("PAID operation totals")
for row in sorted({r for _,_,r in charged}):
    print(row,totals([v for (d,s,r),v in charged.items() if r==row]))
print("LADDER TUPLE GET",totals([v for (d,s,r),v in charged.items() if d in ("mul","ladder") and r in ("tuple","get")]))
print("PRODUCT sum incl operand/call",totals([r[5] for r in products]))
print("PRODUCT sum callee bodies only",totals([r[6] for r in products]))
print("WRITTEN touched",len(visits),"static",sum(len(f["sites"]) for f in defs.values()))
for d in ("main","loop","finish","pair"):
    print("BODY",d,"touched",sum(1 for dd,s in visits if d==dd),"site counts",len(defs[d]["sites"]))
# Transport is only argument evaluation and caller-site charge, excluding callee.
transport=[]
for (d,s,target),k in calls.items():
    if target!="loop":continue
    f=defs[d]["sites"];ids={s}
    def children(t):
        n=f[t]
        if n[0] in ("literal","local"):return
        assert n[0]=="prim"
        for x in n[2]:ids.add(x);children(x)
    for t in f[s][2]:ids.add(t);children(t)
    v=totals([v for (dd,ss,r),v in charged.items() if dd==d and ss in ids])
    transport.append(v)
    print("LOOP-TRANSPORT",d,s,k,len(f[s][2]),v)
print("LOOP-TRANSPORT totals",totals(transport))
