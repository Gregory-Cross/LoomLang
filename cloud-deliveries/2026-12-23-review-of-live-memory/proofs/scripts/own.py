"""The reviewer's own evaluator of L-a to L-f. It keeps every holder in a list of its
activation, and looks at all of them after each single acquire, release and move."""
import sys; sys.setrecursionlimit(20000)
class V:
    __slots__=("k","x","id","cost")
    def __init__(s,k,x,id=None,cost=0): s.k,s.x,s.id,s.cost=k,x,id,cost
bits=lambda n:max(1,n.bit_length())
EMPTY=V("t",()); NONE=V("c",("option",2,0,EMPTY))
def h(v): return bits(v.x) if v.k=="n" else 1
def show(v):
    if v.k=="n": return v.x
    if v.k=="t": return tuple(show(a) for a in v.x)
    return ("case",v.x[0],v.x[2],show(v.x[3]))
class End(Exception): pass
class Jump(Exception):
    def __init__(s,args): s.args_=args
class Frame:
    def __init__(s,name,d,room): s.name,s.d,s.room=name,d,room; s.hold=[]; s.future=[]; s.extra=0
def children(f):
    k=f[0]
    if k in("local","literal"): return []
    if k=="let": return [f[1],f[2]]
    if k in("call",): return list(f[2])
    if k=="tuple": return list(f[1])
    if k=="case": return [f[3]]
    if k=="prim": return list(f[2])
    if k=="length": return [f[1]]
    if k=="get": return [f[1],f[2]]
    if k=="case_of": return [f[1]]+[b for _,b in f[3]]+([f[4]] if f[4] is not None else [])
def pvars(p): return [p[1]] if p[0]=="var" else [v for q in p[3] for v in pvars(q)]
def r_of(d,e):
    f=d["sites"][e]; k=f[0]
    if k in("local","literal"): return 1
    if k=="let": return max(r_of(d,f[1]),1+r_of(d,f[2]))
    if k=="case_of": return max([r_of(d,f[1])]+[1+r_of(d,b) for _,b in f[3]]+([r_of(d,f[4])] if f[4] is not None else []))
    return max([1]+[i+r_of(d,c) for i,c in enumerate(children(f))])
def room(d):
    n=1+len(d["parameters"])
    if "root" in d: return n+r_of(d,d["root"])
    return n+max([0]+[sum(len(pvars(p)) for p in r["patterns"])+r_of(d,r["body"]) for r in d["rules"]])
def reads(d,e):
    f=d["sites"][e]
    if f[0]=="local": return {f[1]}
    s=set()
    for c in children(f): s|=reads(d,c)
    return s
class Run:
    def __init__(s,doc,mode="scope",L=None,strict=True):
        s.doc=doc; s.mode=mode; s.defs=doc["program"]["definitions"]
        g=doc["grant"]; s.W,s.C=g["W"],g["C"]; s.L=g["L"] if L is None else L
        s.w=s.c=0; s.n=0; s.visits={}; s.frames=[]; s.peak=0; s.checks=[]; s.events=[]; s.out=None
        s.final=[]; s.holdpeak=0; s.stats={}; s.strict=strict; s.last=0; s.A=0; s.end=None; s.act=0; s.maxA_live=0
        s.decl={"option":2,"order":3,"truth":2}; s.decl.update({a:b for a,b in doc.get("declarations",[])})
        s.pool={}; s.inspect=[]; s.owork={}
        sc=doc["context"]["schedule"]; s.sched=None if isinstance(sc,str) else sc
    def lit(s,l):
        if l in s.pool: return s.pool[l]
        x=s.doc["pool"][l]
        if isinstance(x,int): v=V("n",x)
        elif x[0]=="tuple": v=V("t",tuple(s.lit(a) for a in x[1]))
        elif x[0]=="case": v=V("c",(x[1],x[2],x[3],s.lit(x[4])))
        s.pool[l]=v; return v
    # -- what is alive
    def alive(s,mode=None):
        mode=mode or s.mode; seen=set(); t=0
        st=list(s.final)
        for f in s.frames:
            fut=set().union(*f.future) if (mode=="last" and f.future) else set()
            for kind,name,v in f.hold:
                if mode=="last" and kind=="bind" and name not in fut: continue
                st.append(v)
        while st:
            v=st.pop()
            if v.id is not None:
                if v.id in seen: continue
                seen.add(v.id); t+=v.cost
            if v.k=="t": st.extend(v.x)
            elif v.k=="c": st.append(v.x[3])
        return t
    def R(s): return sum(f.room for f in s.frames)
    def bad(s,*a):
        if s.strict: raise AssertionError(a)
    def tick(s,moment="between"):
        """moment: between, or the name of a step that is under way"""
        n=len(s.frames); H=sum(len(f.hold) for f in s.frames)+len(s.final); R=s.R()
        slack=R-H
        key=moment
        s.stats[key]=min(s.stats.get(key,10**9),slack-(n if moment=="between" else 0))
        if moment=="between" and H>R-n: s.bad("holders > R-n",H,R,n)
        if moment not in("between","run-result") and H>R: s.bad("holders > R",moment,H,R)
        A=s.alive()+R
        if A>s.A: s.bad("A grew between events",moment,A,s.A)
        if A>s.L: s.bad("A>L")
        s.A=A
        if s.alive()>s.c: s.bad("V>c")
    def push(s,f,v,kind="op",name=None): f.hold.append((kind,name,v))
    def drop(s,f,kind,name=None):
        for i in range(len(f.hold)-1,-1,-1):
            if f.hold[i][0]==kind and (name is None or f.hold[i][1]==name): return f.hold.pop(i)[2]
        raise AssertionError("nothing to drop")
    # -- an event: (work, construction, growth)
    def event(s,d,site,w,c,g,row):
        key=(d,site); s.visits[key]=n=s.visits.get(key,0)+1
        st=s.sched if s.sched and s.sched["selection"]==[d,site,n] else None
        if st and st["after"]=="before-quote": s.stop("stop","before-quote")
        if s.w+w>s.W: s.stop("refused","work")
        cc=c
        if s.c+c>s.C: s.stop("refused","construction")
        if g:
            v=s.alive(); r=s.R()
            if s.mode=="scope" and s.alive("last")>v: s.bad("last-read > scope")
            ok=v+r+g<=s.L
            s.checks.append((v,r,g,ok))
            if not ok: s.stop("refused","live")
        if st and st["after"]=="hold":
            if g: s.holdpeak=v+r+g
            s.stop("stop","hold")
        s.w+=w; s.c+=c; s.events.append((d,site,row,w,c))
        if g: s.peak=max(s.peak,v+r+g); s.A=max(s.A,v+r+g)
        return (lambda: s.stop("stop","commit")) if st else (lambda:None)
    def stop(s,*why): s.end=why; raise End()
    def form(s,k,x,cost): s.n+=1; return V(k,x,s.n,cost)
    # -- evaluation: the result stays held as an operand of the frame
    def ev(s,f,e,whole):
        d=f.d; F=d["sites"][e]; k=F[0]
        if k=="local":
            a=s.event(f.name,e,1,0,0,k)
            v=[x for x in f.hold if x[0]=="bind" and x[1]==F[1]][-1][2]
            s.push(f,v); a(); f.future[-1]=set(); s.tick(); return v
        if k=="literal":
            a=s.event(f.name,e,1,0,0,k); s.push(f,s.lit(F[1])); a(); s.tick(); return
        if k=="let":
            f.future[-1]=reads(d,F[2]); s.sub(f,F[1],False)
            v=s.drop(f,"op"); s.push(f,v,"bind",f.name+"."+e); s.tick()   # move
            f.future[-1]=set(); s.sub(f,F[2],whole)
            s.tick(); s.drop(f,"bind",f.name+"."+e); s.tick(); return
        if k=="case_of":
            later=set()
            for c in children(F)[1:]: later|=reads(d,c)
            f.future[-1]=later; s.sub(f,F[1],False)
            v=f.hold[-1][2]; body=None; m=False
            if v.k=="c" and v.x[0]==F[2] and v.x[1]==s.decl[F[2]]:
                m=True
                for i,(j,b) in enumerate(F[3]):
                    if j==v.x[2]: body=b; nm="%s.%s.b%d"%(f.name,e,i); break
            f.future[-1]=set()
            if not m:
                s.push(f,NONE); s.tick("selection: subject and none"); del f.hold[-2]; s.tick(); return
            if body is not None:
                f.future[-1]=reads(d,body)
                s.push(f,v.x[3],"bind",nm); s.tick("selection: subject and payload"); del f.hold[-2]; s.tick()
                f.future[-1]=set(); s.sub(f,body,whole); s.tick(); s.drop(f,"bind",nm); s.tick(); return
            f.future[-1]=reads(d,F[4]); s.drop(f,"op"); s.tick(); f.future[-1]=set(); s.sub(f,F[4],whole); return
        cs=children(F); base=len(f.hold)
        for i,c in enumerate(cs):
            f.future[-1]=set().union(*[reads(d,x) for x in cs[i+1:]]); s.sub(f,c,False)
        f.future[-1]=set()
        ops=[x[2] for x in f.hold[base:]]
        if len(ops)!=len(cs): raise AssertionError("operands")
        if k=="call":
            t=F[1]; T=s.defs[t]
            if whole and t==f.name:
                a=s.event(f.name,e,1,0,0,"jump"); a()
                binds=[i for i in range(base) ]
                for i in reversed(binds):
                    s.tick("jump: arguments and old bindings"); f.hold.pop(i)
                s.tick("jump: arguments alone"); raise Jump(ops)
            rm=room(T); a=s.event(f.name,e,1,0,rm,"call"); s.act+=1
            del f.hold[base:]
            s.enter(t,T,rm,ops,a)
            return
        a,res=s.priced(f,e,k,F,ops)
        s.push(f,res); s.tick("Commit: operands and result"); a()
        del f.hold[base:-1]; s.tick()
    def sub(s,f,e,whole):
        f.future.append(set()); s.ev(f,e,whole); f.future.pop()
    def enter(s,name,D,rm,args,after):
        f=Frame(name,D,rm); s.frames.append(f)
        fresh=True; first=after
        while True:
            for p,v in zip(D["parameters"],args): s.push(f,v,"bind",name+"."+p)
            f.future=[set()]
            if first: 
                f.future=[set(name+"."+p for p in D["parameters"])]; s.tick(); first(); first=None
            try:
                if "root" in D:
                    f.future=[set()]; s.sub(f,D["root"],True)
                else:
                    f.future=[set()]
                    for i,r in enumerate(D["rules"]):
                        b=[]
                        if all(s.match(p,v,b) for p,v in zip(r["patterns"],args)):
                            f.future=[reads(D,r["body"])]
                            for x,v in b: s.push(f,v,"bind","%s.r%d.%s"%(name,i,x))
                            s.tick(); f.future=[set()]; s.sub(f,r["body"],True); break
                    else: s.tick(); s.failure=(name,[show(v) for v in args]); s.stop("failure",name)
                break
            except Jump as j: args=j.args_; f.hold=[]; f.future=[]
        # return: the caller gets its holder first, then result and bindings go, then the room
        v=f.hold[-1][2]
        if len(s.frames)>1:
            s.push(s.frames[-2],v)
        else: s.final=[v]
        while f.hold:
            s.tick("return"); f.hold.pop()
        s.frames.pop()
        s.tick("between" if s.frames else "run-result")
    def match(s,p,v,b):
        if p[0]=="var": b.append((p[1],v)); return True
        if v.k!="c" or v.x[0]!=p[1] or v.x[2]!=p[2]: return False
        if not p[3]: return v.x[3].k=="t" and not v.x[3].x
        return s.match(p[3][0],v.x[3],b)
    def priced(s,f,e,k,F,o):
        E=lambda w,c,row: s.event(f.name,e,w,c,c,row)
        if k=="tuple":
            j=len(o); a=E(1+j+sum(map(h,o)),1+j,k); return a,s.form("t",tuple(o),1+j)
        if k=="case":
            a=E(h(o[0])+2,2,k); return a,s.form("c",(F[1],s.decl[F[1]],F[2],o[0]),2)
        if k=="length":
            if o[0].k!="t": return E(1+h(o[0]),0,"wrong"),NONE
            j=len(o[0].x); a=E(1+bits(j),bits(j),k); return a,s.form("n",j,bits(j))
        if k=="get":
            t,i=o
            if t.k!="t" or i.k!="n": return E(1+h(t)+h(i),0,"wrong"),NONE
            return E(2+bits(i.x),0,k),(t.x[i.x] if i.x<len(t.x) else NONE)
        x,y=o; op=F[1]
        if x.k!="n" or y.k!="n": return E(1+h(x)+h(y),0,"wrong"),NONE
        a_,b_=bits(x.x),bits(y.x); m=max(a_,b_); p=bits(2*(a_+b_+2))
        if op=="add": z=x.x+y.x; w=a_+b_+(m+1)+4*p+2*(m+1)
        elif op=="sub": z=max(0,x.x-y.x); w=a_+b_+a_+4*p+2*(m+1)
        else:
            a=E(a_+b_+3+4*p+1+(2*m if a_==b_ else 0),2,op); j=0 if x.x<y.x else 1 if x.x==y.x else 2
            return a,s.form("c",("order",3,j,EMPTY),2)
        a=E(w,bits(z),op); return a,s.form("n",z,bits(z))
    def go(s):
        en=s.doc["program"]["entry"]; D=s.defs[en]; rm=room(D)
        try:
            a=s.event(en,"entry",1,0,rm,"entry"); s.act=1
            s.enter(en,D,rm,[s.lit(s.doc["admissions"][s.doc["offered"][0]])],a)
            s.end=("result",show(s.final[0]))
        except End:
            while s.frames:      # terminal releases, the innermost first
                f=s.frames[-1]
                while f.hold: f.hold.pop(); s.tick("terminal")
                s.frames.pop(); s.tick("between")
        return s
