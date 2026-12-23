"""All trees of at most M sites for main(x) and for the body of a rule f(some v)."""
import itertools,sys,collections,os,time
S=os.environ["S"]; sys.path.insert(0,S+"/rev/checks")
from runner import envelope
from own import *
import own
def trees(n,scope):
    """nested terms with exactly n sites; binders by depth"""
    if n==1:
        for v in scope: yield ("local",v)
        yield ("literal","some"); yield ("tuple",())
        return
    m=n-1; new=scope+[len(scope)]
    for a in trees(m,scope):
        yield ("call","main",(a,)); yield ("call","f",(a,)); yield ("tuple",(a,)); yield ("case",a); yield ("twice",a); yield ("length",a)
    for i in range(1,m):
        for a in trees(i,scope):
            for b in trees(m-i,scope): yield ("tuple",(a,b))
            for b in trees(m-i,new): yield ("let",a,b); yield("case1",a,b)
    for i in range(1,m-1):
        for j in range(1,m-i):
            for a in trees(i,scope):
                for b in trees(j,new):
                    for c in trees(m-i-j,scope): yield ("case_of",a,b,c)
def put(t,d,base):
    sites={}
    def go(t,names):
        me="s%d"%len(sites); sites[me]=None; k=t[0]
        if k=="local": f=["local",names[t[1]]]
        elif k=="literal": f=["literal","some"]
        elif k=="tuple": f=["tuple",[go(a,names) for a in t[1]]]
        elif k=="call": f=["call",t[1],[go(a,names) for a in t[2]]]
        elif k=="case": f=["case","option",1,go(t[1],names)]
        elif k=="length": f=["length",go(t[1],names)]
        elif k=="twice": a=go(t[1],names); f=["prim","compare",[a,a]]
        elif k=="let": a=go(t[1],names); f=["let",a,go(t[2],names+[d+"."+me])]
        elif k=="case1": a=go(t[1],names); f=["case_of",a,"option",[[1,go(t[2],names+["%s.%s.b0"%(d,me)])],[0,None]],None]; sites[me+"z"]=["literal","some"]; f[3][1][1]=me+"z"
        else: a=go(t[1],names); f=["case_of",a,"option",[[1,go(t[2],names+["%s.%s.b0"%(d,me)])]],go(t[3],names)]
        sites[me]=f; return me
    root=go(t,base); return sites,root
def runall(M,cap):
    t0=time.time(); n=0; st={}; ends=collections.Counter()
    fb=[("local",0),("call","main",(("local",0),)),("tuple",(("call","f",(("local",0),)),("local",0)))]
    for size in range(1,M+1):
        for t in trees(size,[0]):
            for b in fb:
                if time.time()-t0>cap: print("CAPPED at size",size,"after",n); return
                sm,rm=put(t,"main",["main.x"]); sf,rf=put(b,"f",["f.r0.v"])
                d=envelope({"pool":{"some":["case","option",2,1,"e"],"e":["tuple",[]]},"admissions":{"input":"some"},"offered":["input"],"grant":{"W":26,"C":30,"L":999},
                  "program":{"entry":"main","definitions":{"main":{"parameters":["x"],"sites":sm,"root":rm},"f":{"parameters":["p"],"sites":sf,"rules":[{"patterns":[["con","option",1,[["var","v"]]]],"body":rf}]}}}})
                r=Run(d).go(); n+=1; ends[r.end[0]]+=1
                for k,v in r.stats.items(): st[k]=min(v,st.get(k,99))
        print("size",size,"programs so far",n,dict(ends),flush=True)
    print("least free places",st)
if __name__=="__main__":
    if len(sys.argv)>2:  # planted faults: each must be noticed
        old=own.r_of
        def wrong(d,e):
            f=d["sites"][e]
            if sys.argv[2]=="let" and f[0]=="let": return max(own.r_of(d,f[1]),own.r_of(d,f[2]))
            if sys.argv[2]=="wait" and f[0] not in("local","literal","let","case_of"): return max([1]+[own.r_of(d,c) for c in children(f)])
            if sys.argv[2]=="branch" and f[0]=="case_of": return max(own.r_of(d,x) for x in children(f))
            return old(d,e)
        own.r_of=wrong
        if sys.argv[2]=="one":
            q=own.room; own.room=lambda d:q(d)-1
        try: runall(int(sys.argv[1]),60); print("NOT NOTICED",sys.argv[2])
        except AssertionError as e: print("noticed",sys.argv[2],e)
    else: runall(int(sys.argv[1]),100)
