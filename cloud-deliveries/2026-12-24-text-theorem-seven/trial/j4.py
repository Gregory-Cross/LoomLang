"""random programs of a kind: rules with several parameters, jumps, hand-overs, lets, choices, all operations; random inputs, allowances, plans and depths"""
import joint,lab,random,sys,copy
from joint import go
from two import DR,R,V,Con
doc,D,L,K,plan,grant=lab.doc,lab.D,lab.L,lab.K,lab.plan,lab.grant
ALL=["add","sub","compare","mul","divmod","shl","shr","and","or","xor"]; OPS=ALL
CH={"option":2,"order":3,"truth":2,"tree":4}
def make(rnd):
    global OPS
    OPS=[o for o in ALL if o!="shl"] if rnd.random()<.6 else ALL; big=OPS is ALL
    pool={"k%d"%i:v for i,v in enumerate([0,1,2,3,31,32,64,65,77777] if big else [0,1,2,3,2**32-1,2**32,2**64-1,2**64,2**96+5])}; pool.update(e=["tuple",[]],n=["case","option",2,0,"e"],p=["tuple",["k1","n"]],q=["case","tree",4,3,"p"],s=["case","option",2,1,"q"],w=["case","option",2,1,"k3"])
    nd=rnd.randint(2,5); names=["f%d"%i for i in range(nd)]; arity={n:rnd.randint(1,4) for n in names}; defs={}
    def body(d,sites,scope,depth,cnt,last,pre):
        def new(): cnt[0]+=1; return pre+"s%d"%cnt[0]
        def ex(scope,depth,last):
            s=new(); sites[s]=None; r=rnd.random()
            if depth<=0 or r<.1:
                sites[s]=L(rnd.choice(scope)) if rnd.random()<.75 else K(rnd.choice(list(pool))); return s
            if r<.42: sites[s]=["prim",rnd.choice(OPS),[plainex(scope,depth-1),plainex(scope,depth-1)]]; return s
            if r<.5: sites[s]=["tuple",[ex(scope,depth-1,False) for _ in range(rnd.randint(0,3))]]; return s
            if r<.56: sites[s]=["get",ex(scope,depth-1,False),ex(scope,0,False)]; return s
            if r<.58: sites[s]=["length",ex(scope,depth-1,False)]; return s
            if r<.66: c=rnd.choice(list(CH)); sites[s]=["case",c,rnd.randrange(CH[c]),ex(scope,depth-1,False)]; return s
            if r<.74: sites[s]=["let",ex(scope,depth-1,False),None]; sites[s][2]=ex(scope+[d+"."+s],depth-1,last); return s
            if r<.86:
                c=rnd.choice(list(CH)); js=rnd.sample(range(CH[c]),rnd.randint(0,CH[c])); full=len(js)==CH[c]
                sub=fitting(scope,depth-1,c) if rnd.random()<.75 else ex(scope,depth-1,False); arms=[[j,ex(scope+[d+"."+s+".b%d"%k],depth-1,last)] for k,j in enumerate(js)]
                sites[s]=["case_of",sub,c,arms,ex(scope,depth-1,last) if not full or not arms else None]; return s
            later=names[names.index(d)+1:]
            if (later or rnd.random()<.3) and (last or rnd.random()<.3): g=rnd.choice(later) if later and rnd.random()<.8 else rnd.choice(names); sites[s]=["call",g,[ex(scope,depth-1,False) for _ in range(arity[g])]]; return s
            sites[s]=L(rnd.choice(scope)); return s
        def fitting(scope,depth,c):
            """a subject of this choice"""
            s=new()
            if c=="order": sites[s]=["prim","compare",[plainex(scope,depth-1),plainex(scope,depth-1)]]
            else: sites[s]=["case",c,rnd.randrange(CH[c]),ex(scope,0,False)]
            return s
        def plainex(scope,depth):
            s=new()
            if depth<=0 or rnd.random()<.6: sites[s]=L(rnd.choice(scope)) if rnd.random()<.7 else K(rnd.choice(list(pool)))
            else: sites[s]=["prim",rnd.choice(OPS),[plainex(scope,depth-1),plainex(scope,depth-1)]]
            return s
        return ex(scope,depth,last)
    def pat(d,v,depth):
        if depth==0 or rnd.random()<.4: return V(v),v
        c=rnd.choice(list(CH)) if rnd.random()<.5 else "option"; j=rnd.randrange(CH[c])
        if rnd.random()<.25: return Con(c,j),None
        p,x=pat(d,v,depth-1); return Con(c,j,p),x
    for n in names:
        ps=["y%d"%i for i in range(arity[n])]
        sites={}; cnt=[0]
        if rnd.random()<.65:
            rules=[]
            for k in range(rnd.randint(0,4)+1):
                head=[pat(n,"v%d"%i,2) for i in range(arity[n])]
                rules.append(head)
            rules[-1]=[(V("v%d"%i),"v%d"%i) for i in range(arity[n])]
            if rnd.random()<.2: rnd.shuffle(rules)
            rs=[]
            for k,h in enumerate(rules):
                scope=[n+".r%d.%s"%(k,x) for _,x in h if x] ; rs.append(None)
                if not scope: s="z%d"%k; sites[s]=K(rnd.choice(list(pool))); rs[k]=R(s,*[p for p,_ in h])
                else: rs[k]=R(body(n,sites,scope,rnd.randint(2,4),cnt,True,""),*[p for p,_ in h])
            defs[n]=dict(parameters=ps,rules=rs,sites=sites)
        else: defs[n]=dict(parameters=ps,root=None,sites=sites); defs[n]["root"]=body(n,sites,[n+"."+x for x in ps],rnd.randint(2,4),cnt,True,"")
    ms={}; g=names[0]; ms["r"]=["call",g,["a%d"%i for i in range(arity[g])]]
    for i in range(arity[g]): ms["a%d"%i]=L("main.x") if i==0 or rnd.random()<.4 else K(rnd.choice(list(pool)))
    d=doc({"main":dict(parameters=["x"],root="r",sites=ms),**defs},pool,None,200+rnd.randrange(1500),40+rnd.randrange(600)); del d["pool"]["input"]
    d["pool"].update(i1=["tuple",["k3","k5","w"]],i2=["case","tree",4,1,"i1"],i3=77,i4=["case","option",2,1,"s"],i5=["case","order",3,2,"n"]); d["declarations"]={"tree":4}
    d["admissions"]={"h":rnd.choice(["i1","i2","i3","i4","i5","n","s","w","k0","q"])}; return d
def cases(seed,n):
    rnd=random.Random(seed); out=[]
    while len(out)<n:
        d=make(rnd); 
        try: lab.bundle(d,64)
        except Exception as e: REF[str(e)[:50]]=REF.get(str(e)[:50],0)+1; continue
        nm="seed %d no %d"%(seed,len(out)); out.append((nm,d,rnd.choice([64,64,5,3])))
        try: r=joint.lean([d])[0]["ordinary"]
        except Exception: REF["evaluator too large"]=REF.get("evaluator too large",0)+1; out.pop(); continue
        if "run" not in r: continue
        ev=r["run"]["events"]; W,C=d["grant"]["W"],d["grant"]["C"]
        for e in rnd.sample(ev,min(5,len(ev))):
            x=plan(d,e["place"],rnd.choice(["before-quote","hold","commit"]),"p"); 
            if rnd.random()<.5: x=grant(x,W-e["after"][0]-rnd.randrange(2),C-e["after"][1]+rnd.randrange(3))
            if x["grant"]["C"]>=0 and x["grant"]["W"]>=0: out.append((nm+" plan",x,64))
            y=grant(d,max(0,W-e["after"][0]-rnd.randrange(2)),max(0,C-e["after"][1]-rnd.randrange(2))); out.append((nm+" grant",y,64))
    return out
REF={}
if __name__=="__main__":
    c=cases(int(sys.argv[1]),int(sys.argv[2])); go(c,begins=len(sys.argv)<4)
    print("not emitted",sorted(REF.items(),key=lambda x:-x[1])[:6])
