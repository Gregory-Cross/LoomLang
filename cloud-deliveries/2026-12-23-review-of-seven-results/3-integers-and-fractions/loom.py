"""Reader 3's evaluator of a Loom program graph, with the E3-b prices, and a maker of start documents for the reference evaluator.
Built on the closure evaluator of an earlier review (2026-12-23, reader 1), with ordered rules added; no code of the author of 0332.
Values: int = natural; tuple = tuple; Case(name, tag, payload).
Environment: LOOM_0332 = folder of the extracted result, LOOM_REF = reference evaluator, LOOM_SHARED = folder of ref.py."""
import sys, os, json, re, threading
from collections import namedtuple
Case=namedtuple("Case","name tag payload")
EMPTY=(); NONE=Case("option",0,EMPTY)
class Stop(Exception): pass
def bits(x): return max(1,x.bit_length())
def nat(v): return type(v) is int
def tup(v): return type(v) is tuple
def h(v): return bits(v) if type(v) is int else 1
def z(n): return Case("zrow",0,n) if n>=0 else Case("zrow",1,-n-1)
def unz(v): return v.payload if v.tag==0 else -v.payload-1
def load(name): return json.load(open(os.path.join(os.environ["LOOM_0332"],name)))
FAULT=set()          # planted faults of the evaluator: "get", "compare"
def decode(pool):
    memo={}
    def d(k):
        if k not in memo:
            x=pool[k]
            memo[k]= x if type(x) is int else tuple(map(d,x[1])) if x[0]=="tuple" else Case(x[1],x[3],d(x[4]))
        return memo[k]
    return d
def kcompare(p,q): return p+q+3+4*bits(2*(p+q+2))+1+(2*p if p==q and "compare" not in FAULT else 0)
class Machine:
    def __init__(s,doc,entry=None,cap=2000000):
        s.cap=cap; P=doc["program"]; s.entry=entry or P["entry"]; s.K=decode(doc["pool"]); s.D={}
        for n,d in P["definitions"].items(): s.D[n]=[[n+"."+p for p in d["parameters"]],None]
        for n,d in P["definitions"].items():
            go=lambda x:s.comp(n,d["sites"],x)
            s.D[n][1]=s.rules(n,d,go) if "rules" in d else s.plain(n,go(d["root"]))
    def plain(s,n,body):
        ps=s.D[n][0]
        return lambda vs: body(dict(zip(ps,vs)))
    def rules(s,n,d,go):
        R=[(r["patterns"],go(r["body"]),n+".r%d."%i) for i,r in enumerate(d["rules"])]
        def match(p,v,e,pre):
            if p[0]=="var":
                k=pre+p[1]
                if k in e: return e[k]==v
                e[k]=v; return True
            if type(v) is not Case or v.name!=p[1] or v.tag!=p[2]: return False
            return match(p[3][0],v.payload,e,pre) if p[3] else v.payload==() and tup(v.payload)
        def f(vs):
            for pats,body,pre in R:
                e={}
                if all(match(p,v,e,pre) for p,v in zip(pats,vs)): return body(e)
            raise Stop("no rule matches "+n)
        return f
    def pay(s,w,c):
        s.n+=1
        if s.n>s.cap: raise Stop("cap")
        s.w+=w; s.c+=c
    def comp(s,dn,S,x):
        n=S[x]; k=n[0]; pay=s.pay; go=lambda y:s.comp(dn,S,y); key=dn+"."+x
        if k=="local":
            b=n[1]
            def f(e): pay(1,0); return e[b]
        elif k=="literal":
            v=s.K(n[1])
            def f(e): pay(1,0); return v
        elif k=="let":
            i,b=go(n[1]),go(n[2])
            def f(e): v=i(e); return b({**e,key:v})
        elif k=="call":
            A=[go(a) for a in n[2]]; D=s.D[n[1]]; assert len(D[0])==len(A)>0
            def f(e): vs=[a(e) for a in A]; pay(1,0); return D[1](vs)
        elif k=="tuple":
            A=[go(a) for a in n[1]]
            def f(e): v=tuple([a(e) for a in A]); pay(sum(map(h,v))+len(v)+1,len(v)+1); return v
        elif k=="case":
            a=go(n[3]); nm,j=n[1],n[2]
            def f(e): v=a(e); pay(h(v)+2,2); return Case(nm,j,v)
        elif k=="case_of":
            a=go(n[1]); nm=n[2]; arms={j:(key+".b"+str(i),go(b)) for i,(j,b) in enumerate(n[3])}; el=n[4] and go(n[4])
            def f(e):
                v=a(e)
                if type(v) is not Case or v.name!=nm: return NONE
                if v.tag in arms: b=arms[v.tag]; return b[1]({**e,b[0]:v.payload})
                return el(e)
        elif k=="length":
            a=go(n[1])
            def f(e):
                v=a(e)
                if not tup(v): pay(h(v)+1,0); return NONE
                j=len(v); pay(1+bits(j),bits(j)); return j
        elif k=="get":
            a,b=go(n[1]),go(n[2])
            def f(e):
                t=a(e); i=b(e)
                if tup(t) and nat(i) and i<len(t): pay(2+bits(i)+("get" in FAULT),0); return t[i]
                pay(h(t)+h(i)+1,0); return NONE
        elif k=="prim":
            a,b=go(n[2][0]),go(n[2][1]); op=n[1]
            def f(e):
                x=a(e); y=b(e)
                if not(nat(x) and nat(y)): pay(h(x)+h(y)+1,0); return NONE
                p=bits(x); q=bits(y); m=max(p,q); T=4*bits(2*(p+q+2))
                if op=="compare": pay(kcompare(p,q),2); return Case("order",(x>y)-(x<y)+1,EMPTY)
                if op=="add": r=x+y; pay(p+q+m+1+T+2*(m+1),bits(r))
                else: assert op=="sub"; r=max(x-y,0); pay(p+q+p+T+2*(m+1),bits(r))
                return r
        else: raise ValueError(n)
        return f
    def run(s,*args):
        """(value, W, C, paid events) with the entry event, for a call of the entry on args."""
        s.w=s.c=s.n=0; s.pay(1,0); v=s.D[s.entry][1](list(args)); return v,s.w,s.c,s.n
def show(v):
    if type(v) is Case: return f"{v.name}.{v.tag}({show(v.payload)})"
    if type(v) is tuple: return "⟨"+",".join(map(show,v))+"⟩"
    return str(v)
def start(doc,value,W,C,name="r3",program="p",entry=None):
    pool=dict(doc["pool"]); seen={decode(pool)(k):k for k in pool}; seen={(type(k),k):v for k,v in seen.items()}
    count={"order":3,"option":2,"truth":2,**{a:b for a,b in doc["declarations"]}}
    def put(v):
        if (type(v),v) in seen: return seen[type(v),v]
        r=v if type(v) is int else ["tuple",[put(x) for x in v]] if type(v) is tuple else ["case",v.name,count.get(v.name,9),v.tag,put(v.payload)]
        l="v%d"%len(pool); pool[l]=r; seen[type(v),v]=l; return l
    root=put(value); P=doc["program"]; e=entry or P["entry"]
    return {"batch":"R3","start":name,"context":{"admission":"r3","admission_map":"map","build":"linux","descriptors":{"canonical":"K0","hash":"H0","profile":"a3b-pair"},"export":"b","program":program,"schedule":"no-external-interruption","scope":"serial-root"},
      "pool":pool,"admissions":{"input":root},"offered":["input"],"grant":{"W":W,"C":C},"declarations":doc["declarations"],"program":{**P,"entry":e},"selection":[e,"entry",1],"builtin_pool":doc["builtin_pool"]}
def reference(doc,value,W=10**9,C=10**9,**k):
    """(result as text or stop, W, C, paid events, exit) from the reference evaluator."""
    sys.path.insert(0,os.environ["LOOM_SHARED"]); import ref
    code,out,err=ref.run(os.environ["LOOM_REF"],start(doc,value,W,C,**k))
    w=c=n=0
    for l in out.splitlines():
        if b'"kind":"private-event"' in l and b'"committed_pair"' in l:
            m=re.search(rb'"event_debit":\[(\d+),(\d+)\]',l); w+=int(m[1]); c+=int(m[2]); n+=1
    if not out: return "no record: "+err.strip()[:200],0,0,0,code
    d=json.loads(out.splitlines()[-1]); p=d.get("projection",d)
    r=str(p["result"]) if "result" in p else json.dumps({k:p[k] for k in p if k in("stop","failure","report","cause")},ensure_ascii=False)[:300]
    return r,w,c,n,code
def big(main,recursion=400000,stack=512<<20):
    """run main in a thread with a large stack"""
    sys.setrecursionlimit(recursion); threading.stack_size(stack); res=[]
    def g():
        try: main(); res.append(1)
        except BaseException:
            import traceback; traceback.print_exc()
    t=threading.Thread(target=g); t.start(); t.join(); sys.stdout.flush(); os._exit(0 if res else 1)
