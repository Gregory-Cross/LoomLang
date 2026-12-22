"""Ordinary trial logical model. Not the repo compiler or a byte-stream oracle."""
from dataclasses import dataclass
import hashlib, itertools, json, random
NONE = ("NONE",)
NAT = (0,1,2,7,13)
GRANTS = [(0,0),(1,0),(2,1),(6,3),(17,0),(40,4),(120,5),(10000,10000)]
PROFILES = {"a1-add-pair":("literal","local","let","call","add","sub"),
            "a2-tuple-pair":("literal","local","let","call","tuple"),
            "a2-pair":("literal","local","let","call","tuple","get","length","add","sub")}
ARITY = {"literal":0,"local":0,"let":2,"call":1,"tuple":2,"get":2,"length":1,"add":2,"sub":2}
def bits(n): return max(1,n.bit_length())
def width(x): return bits(x) if type(x) is int else 1
def tup(x): return type(x) is tuple and x != NONE

@dataclass(frozen=True)
class Node:
    occ:str
    op:str
    tag:object
    children:tuple

def annotate(expr, d, path="n"):
    op,tag,*children=expr
    return Node(d+"."+path,op,tag,tuple(annotate(x,d,path+str(i)) for i,x in enumerate(children)))

def literal(v): return ("literal",v)
def local(name): return ("local",name)
def call(target,args): return ("call",target,*args)
def let(name,x,y): return ("let",name,x,y)
def shapes(profile):
    ops=PROFILES[profile]
    binary=profile!="a1-add-pair"
    return {op: (2 if op=="call" and binary else ARITY[op]) for op in ops}

def single(op, kids, prof, name="x"):
    if op=="literal": return literal(1)
    if op=="local": return local(name)
    if op=="let": return let("z",*kids)
    if op=="call": return call("f",kids)
    return (op,None,*kids)

def roots(prof):
    ar=shapes(prof)
    genes={}
    roots=[]
    def add(e,label):
        if e not in genes:
            genes[e]=label; roots.append(e)
    for outer,inner in itertools.product(ar,repeat=2):
        if ar[outer]==0: continue
        child=single(inner,[literal(1)]*ar[inner],prof)
        for pos in range(ar[outer]):
            c=[literal(2)]*ar[outer]; c[pos]=child
            add(single(outer,c,prof),f"{outer}:{pos+1}/{inner}")
    rng=random.Random(209)
    def gen(d, names):
        op=rng.choice(list(ar) if d else ("literal","local"))
        if op=="literal":return literal(rng.choice(NAT))
        if op=="local":return local(rng.choice(names))
        if op=="let":
            v="z"+str(d)
            return let(v,gen(d-1,names),gen(d-1,(*names,v)))
        if op=="call":
            f=rng.choice(("f","g"))
            k=ar[op] if f=="f" else 1
            return call(f,[gen(d-1,names) for _ in range(k)])
        return (op,None,*(gen(d-1,names) for _ in range(rng.randrange(0,4) if op=="tuple" else ar[op])))
    attempts=0
    while len(roots)<512 and attempts<100000:
        attempts+=1
        add(gen(4,("x",)),"random")
    assert len(roots)==512, (len(roots),attempts)
    return roots,attempts

def program(e,profile):
    p={"top":(("x",),annotate(e,"top"))}
    if profile=="a1-add-pair":
        f=let("z",local("a"),("sub",None,local("z"),literal(0)))
        args=("a",)
        g=call("f",[local("u")])
    else:
        f=let("z",local("a"),("tuple",None,local("z"),local("b")))
        args=("a","b")
        g=call("f",[local("u"),local("u")])
    p.update(f=(args,annotate(f,"f")),g=(("u",),annotate(g,"g")))
    return p

class Stop(Exception): pass

# COMMON encoding and name registry. Each side receives a fresh instance.
class Account:
    def __init__(self,profile,grant):
        self.grant=grant; self.w,self.c=grant
        self.names={n:("pool",f"v{n}") for n in NAT}
        if profile=="a2-pair":
            self.names[()]=("builtin","empty-tuple")
            self.names[NONE]=("builtin","none")
        self.next=1; self.activation=0; self.visits={}
        self.records=[];self.assigned=set();self.commits=[];self.cut=None
    def content(self,v,formation):
        if v in self.names:return self.names[v],bool(formation)
        assert formation
        name=("formed",self.next);self.next+=1;self.names[v]=name
        return name,False
    def publish(self,n,act,args,source,route,w,c,ss,result,formed,reads,assign=(),bound=()):
        # Canonical logical layout specified by protocol: requested widths are
        # exact when certified by header singleton or measured after work hold.
        before=(self.w,self.c)
        visit=self.visits.get(n.occ,0)+1;self.visits[n.occ]=visit
        ops=tuple((self.names[v],o) for v,o in args)
        r=dict(site=n.occ,visit=visit,activation=act,op=n.op,operands=ops,
               source=source,route=route,before=before,
               prior_prefix=len(self.commits),assignment=tuple(assign),reads=tuple(reads),binding=bound)
        if assign:
            assert len(set(assign))==len(assign) and not set(assign)&self.assigned
            assert all(0<x<=len(self.commits) for x in assign)
            self.assigned.update(assign)
        wd=max(w-self.w,0)
        arithmetic=ss is not None
        pair=route in ("tuple","length")
        if wd:
            d=tuple(sorted({max(q-self.c,0) for q in ss})) if arithmetic else (max(c-self.c,0),)
            r.update(phase="PairCheck" if pair else "WorkCheck",requested=(w, tuple(ss) if arithmetic else c),
                     deficits=(wd,d),hold=(0,0),release=(0,0),debit=(0,0),after=before,result=None,interned=None)
            self.cut=(n.occ,visit,act,"work");self.records.append(r);raise Stop
        assert c is not None
        if c>self.c:
            r.update(phase="ConstructionCheck" if arithmetic else "PairCheck",requested=(w,c),
                     deficits=(0,(c-self.c,)),hold=(w,0) if arithmetic else (0,0),
                     release=(w,0) if arithmetic else (0,0),debit=(0,0),after=before,result=None,interned=None)
            self.cut=(n.occ,visit,act,"construction");self.records.append(r);raise Stop
        ref,hit=(None,None) if result is None else self.content(result,formed)
        self.w-=w;self.c-=c
        r.update(phase="Commit",requested=(w,c),deficits=(0,(0,)),hold=(w,c),release=(0,0),
                 debit=(w,c),after=(self.w,self.c),result=ref,interned=hit if formed else None)
        self.commits.append((n.occ,visit,act));self.records.append(r)
        return len(self.commits)
    def finish(self,out):
        final=(self.w,self.c)
        obs=dict(public_actions=[],later_state=[])
        if self.cut:obs["stop"]=self.cut[-1]
        else:obs["value"]=out[0]
        # selected samples of every entered event; an unentered valid site has zero and final.
        samples=tuple((r["site"],r["visit"],r["debit"], r["after"] if r["phase"]=="Commit" else final)
                      for r in self.records)
        return dict(trace=self.records,committed=self.commits,cut=self.cut,ordinary=obs,
                    exact_samples=samples,unreached_sample=((0,0),final),final=final,names=list(self.names.items()))

def direct_rule(a,n,act,args):
    op=n.op; v=[x for x,_ in args]
    if op=="tuple":
        w=sum(width(x) for x in v)+len(v)+1;c=len(v)+1
        z=tuple(v); route="tuple";reads=[("contribution",j,width(x)) for j,x in enumerate(v)]; formed=True
    elif op=="length":
        x=v[0];reads=[("kind",0),("arity" if tup(x) else "contribution",0)]
        if tup(x):z=len(x);w=bits(z)+1;c=bits(z);route="length";formed=True
        else:z=NONE;w=width(x)+1;c=0;route="wrong";formed=False
    elif op=="get":
        x,y=v;w=width(x)+width(y)+1;c=0;formed=False;reads=[("header",0),("header",1)];z=NONE;route="get-unreached"
        if a.w>=w:
            route="wrong" if not(tup(x) and type(y) is int) else "outside"
            if route=="outside" and len(x)>0 and bits(y)<=bits(len(x)):
                reads.append(("index",1))
                if y<len(x): z=x[y];route="inside";reads.append(("slot",y))
    else:
        x,y=v; reads=[("header",0),("header",1)]
        if type(x) is not int or type(y) is not int:
            w=width(x)+width(y)+1;c=0;z=NONE;route="wrong";formed=False
        else:
            aa,bb=bits(x),bits(y);m=max(aa,bb);p=bits(2*(aa+bb+2))
            r=m+1 if op=="add" else aa
            w=aa+bb+r+4*p+2*(m+1)
            if op=="add":ss=(aa+1,) if aa==bb and aa>=2 else (m,m+1)
            elif aa<bb:ss=(1,)
            elif aa==bb:ss=tuple(range(1,max(1,aa-1)+1))
            elif aa==bb+1:ss=tuple(range(1,aa+1))
            else:ss=(aa-1,aa)
            if a.w<w:
                return a.publish(n,act,args,None,"natural",w,None,ss,None,False,reads)
            z=x+y if op=="add" else max(x-y,0); c=bits(z)
            reads.append(("size",c));return z,a.publish(n,act,args,None,"natural",w,c,ss,z,True,reads)
    return z,a.publish(n,act,args,None,route,w,c,None,z,formed,reads)

def direct(p,profile,grant):
    a=Account(profile,grant)
    def ev(n,act,env):
        if n.op in ("literal","local"):
            z=n.tag if n.op=="literal" else env[n.tag][0]
            source=("literal",n.tag) if n.op=="literal" else ("binder",env[n.tag][1])
            return z,a.publish(n,act,(),source,"plain",1,0,None,z,False,[])
        if n.op=="let":
            v,_=ev(n.children[0],act,env)
            return ev(n.children[1],act,{**env,n.tag:(v,n.occ)})
        args=tuple(ev(x,act,env) for x in n.children)
        if n.op=="call":
            names,body=p[n.tag]
            ordinal=a.publish(n,act,args,n.tag,"plain",1,0,None,None,False,[],[x[1] for x in args],
                              tuple(zip(names,(a.names[v] for v,_ in args))))
            a.activation+=1
            z,_=ev(body,a.activation,{nm:(v,n.tag+"."+nm) for nm,(v,_) in zip(names,args)})
            return z,ordinal
        return direct_rule(a,n,act,args)
    out=None
    try:
        e=Node("top.entry","entry",None,());a.publish(e,1,(),("input","x"),"plain",1,0,None,7,False,[],bound=(("x",a.names[7]),))
        a.activation=1
        out=ev(p["top"][1],1,{"x":(7,"top.x")})
    except Stop:pass
    return a.finish(out)

# INDEPENDENT instruction plan. Monotone physical slots in each activation;
# uses explicit moving let bindings, per-node visits and release after result.
def lower(p):
    instructions={}
    for d,(formals,body) in p.items():
        rows=[]; nextslot=len(formals); bindings={nm:(i,d+"."+nm) for i,nm in enumerate(formals)}
        def slot():
            nonlocal nextslot
            x=nextslot;nextslot+=1;return x
        def gen(n,scope):
            if n.op=="let":
                src=gen(n.children[0],scope);b=slot();rows.append(("bind",b,src))
                dest=gen(n.children[1],{**scope,n.tag:(b,n.occ)})
                rows.append(("drop",b));return dest
            children=tuple(gen(ch,scope) for ch in n.children)
            dest=slot()
            spec=scope[n.tag] if n.op=="local" else n.tag
            rows.append(("op",n,dest,children,spec))
            rows.extend(("drop",c) for c in reversed(children))
            return dest
        result=gen(body,bindings);rows.append(("return",result))
        instructions[d]=(formals,rows,nextslot)
    return instructions

def plan_eval(p,profile,grant):
    lowerings=lower(p);a=Account(profile,grant)
    # Interpreter prices are recomputed from distinct case split/equations.
    def operation(n,values,act):
        k=n.op; h=tuple((x.bit_length() or 1) if type(x) is int else 1 for x,_ in values)
        v=tuple(x for x,_ in values)
        z=None;ss=None;c=0;form=False
        if k=="tuple":
            z=v;w=1+len(h)+sum(h);c=1+len(h);form=True;route="tuple"
            reads=[("contribution",i,h[i]) for i in range(len(h))]
        elif k=="length":
            x=v[0]
            if type(x) is tuple and x!=NONE:
                z=len(x);c=z.bit_length() or 1;w=c+1;route="length";form=True;reads=[("kind",0),("arity",0)]
            else:
                z=NONE;w=h[0]+1;route="wrong";reads=[("kind",0),("contribution",0)]
        elif k=="get":
            w=1+sum(h);route="get-unreached";reads=[("header",0),("header",1)]
            z=NONE
            if w<=a.w:
                if type(v[0]) is int or v[0]==NONE or type(v[1]) is not int:
                    route="wrong"
                else:
                    route="outside"
                    if v[0] and h[1] <= len(v[0]).bit_length():
                        reads.append(("index",1))
                        if 0<=v[1]<len(v[0]):
                            z=v[0][v[1]];route="inside";reads.append(("slot",v[1]))
        elif type(v[0]) is not int or type(v[1]) is not int:
            w=1+sum(h);z=NONE;route="wrong";reads=[("header",0),("header",1)]
        else:
            x,y=h; big=max(h)
            w=sum(h)+4*(2*(sum(h)+2)).bit_length()+2*(big+1)+(big+1 if k=="add" else x)
            route="natural";reads=[("header",0),("header",1)]
            if k=="add":
                ss=(big+1,) if x==y and x>1 else (big,big+1)
            else:
                lo=1 if x<=y+1 else x-1
                hi=(1 if x<y else (x-1 or 1) if x==y else x)
                ss=tuple(range(lo,hi+1))
            if w>a.w:
                c=None
            else:
                z=v[0]+v[1] if k=="add" else v[0]-min(v);c=z.bit_length() or 1;form=True
                reads.append(("size",c))
        ordinal=a.publish(n,act,values,None,route,w,c,ss,z,form,reads)
        return z,ordinal
    def run(d,act,params):
        formals,rows,size=lowerings[d]; frame=[None]*size
        assert len(formals)==len(params)
        frame[:len(params)]=params
        for row in rows:
            ins=row[0]
            if ins=="bind":
                b,s=row[1:]
                assert frame[b] is None and frame[s] is not None
                frame[b]=frame[s];frame[s]=None
            elif ins=="drop":
                s=row[1];assert frame[s] is not None;frame[s]=None
            elif ins=="return":
                return frame[row[1]]
            else:
                _,n,dest,src,spec=row
                assert frame[dest] is None
                args=tuple(frame[i] for i in src)
                assert all(v is not None for v in args)
                if n.op in ("literal","local"):
                    if n.op=="literal":z=spec;source=("literal",spec)
                    else:assert frame[spec[0]] is not None;z=frame[spec[0]][0];source=("binder",spec[1])
                    ordinal=a.publish(n,act,(),source,"plain",1,0,None,z,False,[])
                    frame[dest]=(z,ordinal)
                elif n.op=="call":
                    callee=lowerings[spec];bound=tuple((x,a.names[v]) for x,(v,_) in zip(callee[0],args))
                    ordinal=a.publish(n,act,args,spec,"plain",1,0,None,None,False,[],
                                      tuple(o for _,o in args),bound)
                    a.activation+=1
                    z,_=run(spec,a.activation,args)
                    frame[dest]=(z,ordinal)
                else:
                    frame[dest]=operation(n,args,act)
    out=None
    try:
        top=Node("top.entry","entry",None,());ord0=a.publish(top,1,(),("input","x"),"plain",1,0,None,7,False,[],
                                                             bound=(("x",a.names[7]),))
        a.activation=1;out=run("top",1,((7,ord0),))
    except Stop:pass
    return a.finish(out)

def main():
    digest=hashlib.sha256(); summaries={};crossings={};mismatches=[];all_roots=0
    for profile in PROFILES:
        tests,attempts=roots(profile);all_roots+=len(tests)
        counts=dict(programs=len(tests),generator_attempts=attempts,starts=0,agreement=0,
                    returned=0,work_cut=0,construction_cut=0,events=0,commits=0,samples=0)
        keys=set(); pairkeys=set()
        def inspect(n):
            keys.add(n.op)
            for j,ch in enumerate(n.children):
                pairkeys.add((n.op,j+1,ch.op))
                inspect(ch)
        for e in tests:
            p=program(e,profile)
            for _,n in p.values():inspect(n)
            for g in GRANTS:
                lhs=direct(p,profile,g);rhs=plan_eval(p,profile,g);counts["starts"]+=1
                if lhs!=rhs:
                    mismatches.append(dict(profile=profile,expr=e,grant=g,lhs=lhs,rhs=rhs))
                    if len(mismatches)>=16:raise AssertionError("mismatch cap")
                else:counts["agreement"]+=1
                result=lhs["cut"]
                counts["returned" if result is None else ("work_cut" if result[-1]=="work" else "construction_cut")]+=1
                counts["events"]+=len(lhs["trace"]);counts["commits"]+=len(lhs["committed"]);counts["samples"]+=len(lhs["exact_samples"])
                digest.update(json.dumps((profile,e,g,lhs),sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()+b"\n")
        summaries[profile]=counts
        crossings[profile]=dict(forms=sorted(keys),ordered_parent_position_child_count=len(pairkeys),pairs=sorted(pairkeys))
    result=dict(unique_programs_by_profile=all_roots,summary=summaries,coverage=crossings,
                digest=digest.hexdigest(),mismatches=mismatches)
    print(json.dumps(result,sort_keys=True,indent=2))
    assert not mismatches
if __name__=="__main__":main()
