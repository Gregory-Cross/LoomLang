"""Random small programs, well formed. Author: the reviewer."""
import random
POOL={"zero":0,"one":1,"two":2,"nine":9,"e":["tuple",[]],"pair":["tuple",["one","two"]],
 "some":["case","option",2,1,"two"],"none":["case","option",2,0,"e"],"lt":["case","order",3,0,"e"],"tr":["case","truth",2,1,"e"],"deep":["case","option",2,1,"some"]}
ARITY={"option":2,"order":3,"truth":2}
class G:
    def __init__(s,rnd,size): s.r=rnd; s.size=size
    def define(s,name,params,ruled):
        s.d=name; s.sites={}; s.n=0
        D={"parameters":params,"sites":s.sites}
        if not ruled: D["root"]=s.site([name+"."+p for p in params],s.size,True)
        else:
            D["rules"]=[]
            for i in range(s.r.choice([1,1,2,2,3])):
                s.vs=[]; pats=[s.pat(2) for _ in params]
                D["rules"].append({"patterns":pats,"body":s.site(["%s.r%d.%s"%(name,i,v) for v in s.vs],s.size,True)})
        return D
    def pat(s,depth):
        if depth==0 or s.r.random()<.5:
            v="v%d"%len(s.vs); s.vs.append(v); return ["var",v]
        c=s.r.choice(["option","option","option","order","truth"]); j=s.r.randrange(ARITY[c])
        return ["con",c,j,[] if s.r.random()<.4 else [s.pat(depth-1)]]
    def site(s,scope,size,whole=False):
        r=s.r; s.n+=1; me="s%d"%s.n; s.sites[me]=None
        def num():
            x=r.random()
            if x<.5:
                s.n+=1; q="s%d"%s.n; s.sites[q]=["literal",r.choice(["zero","one","two","nine"])]; return q
            return s.site(scope,size//2)
        def two(share):
            a=num()
            return [a,a] if share and r.random()<.2 else [a,num()]
        if size<=0: k="leaf"
        else: k=r.choice(["leaf","let","let","case_of","case_of","call","call","call","tuple","case","prim","prim","length","get"])
        if k=="leaf": f=["local",r.choice(scope)] if scope and r.random()<.75 else ["literal",r.choice(list(POOL))]
        elif k=="let":
            a=s.site(scope,size//2); f=["let",a,s.site(scope+[s.d+"."+me],size-1,whole)]
        elif k=="case_of":
            c=r.choice(["option","option","order","truth"]); a=s.site(scope,size//2)
            js=[j for j in range(ARITY[c]) if r.random()<.7]; r.shuffle(js)
            bs=[[j,s.site(scope+["%s.%s.b%d"%(s.d,me,i)],size-1,whole)] for i,j in enumerate(js)]
            el=s.site(scope,size-1,whole) if len(js)<ARITY[c] or r.random()<.2 else None
            f=["case_of",a,c,bs,el]
        elif k=="call":
            t=s.d if whole and r.random()<.5 else r.choice(list(s.sig))
            f=["call",t,[s.site(scope,size//3) for _ in range(s.sig[t])]]
        elif k=="tuple": f=["tuple",[s.site(scope,size//3) for _ in range(r.randrange(4))]]
        elif k=="case":
            c=r.choice(["option","option","truth"]); f=["case",c,r.randrange(2),s.site(scope,size-1)]
        elif k=="prim": f=["prim",r.choice(["add","sub","compare"]),two(True)]
        elif k=="length": f=["length",s.site(scope,size-1)]
        else: f=["get"]+two(False)
        s.sites[me]=f; return me
def program(seed,size=None):
    r=random.Random(seed); g=G(r,size if size is not None else r.randrange(1,7))
    names=["main"]+["f","g"][:r.randrange(3)]
    g.sig={n:1 if n=="main" else r.randrange(1,4) for n in names}
    defs={n:g.define(n,["p%d"%i for i in range(g.sig[n])],n!="main" and r.random()<.6) for n in names}
    return {"pool":dict(POOL),"declarations":[],"admissions":{"input":r.choice(list(POOL))},"offered":["input"],
      "grant":{"W":r.choice([250,250,120,60,20]),"C":r.choice([400,400,30,8]),"L":10**6},"program":{"entry":"main","definitions":defs}}
