"""starts of one image that nobody draws: numbers beyond 64 bits, sharing, faults counted through shared parts, words of a report in names, odd labels"""
import joint,lab,copy,sys,json
from joint import go
from two import two,jump,DR,R,V,Con
doc,D,L,K=lab.doc,lab.D,lab.L,lab.K
B=2**64
idt=doc(dict(main=D("x","r",r=["call","id",["a"]],a=L("main.x"),),id=D("y","b",b=L("id.y"))),dict(one=1),5)
idt["declarations"]={"big":10**30,"p":2,"q":1}
for k in ("batch",): pass
def withpool(d,pool,inp="input",**k):
    d=copy.deepcopy(d); d["pool"]={**{a:b for a,b in d["pool"].items() if a!="input"},**pool}; d["admissions"]={"h":inp}
    for a,b in k.items(): d[a]=b
    return d
def cases():
    def v(name,pool,**k): return name,withpool(idt,pool,**k),64
    for n in (0,2,B-1,B,B+1,10**29,10**30-1,10**30,10**31): yield v("case number %d"%n,{"input":["case","big",10**30,n,"one"]})
    for c in (0,1,2,3,B): yield v("count %d"%c,{"input":["case","p",c,0,"one"]})
    bad=["case","nope",2,0,"one"]; bad2=["case","p",2,2,"one"]; bad3=["case","p",3,7,"one"]
    for nm,b in (("undeclared",bad),("beyond",bad2),("two at once",bad3)):
        yield v(nm,{"input":b}); yield v(nm+" once in a tuple",{"input":["tuple",["b"]],"b":b}); yield v(nm+" shared twice",{"input":["tuple",["b","b"]],"b":b})
        yield v(nm+" unused",{"input":2,"b":b}); yield v(nm+" reserved",{"input":2,"b":b},builtin_pool=["b"]); yield v(nm+" reserved twice",{"input":2,"b":b},builtin_pool=["b","b"])
        yield v(nm+" reserved and offered",{"input":b},builtin_pool=["input"])
        yield v(nm+" reserved below",{"input":2,"b":b,"t":["tuple",["b","one"]]},builtin_pool=["t","one"])
    # sharing: 2^k paths to one fault, or to none
    for k in (3,10,16,17,31,32,33,40,63,64,65,70):
        p={"l0":7,"input":["tuple",["l%d"%k,"l%d"%k]]}
        for i in range(1,k+1): p["l%d"%i]=["tuple",["l%d"%(i-1)]*2]
        yield v("sound, %d deep"%k,p) if k<17 else v("sound reserved, %d deep"%k,{**{a:b for a,b in p.items() if a!="input"},"input":2},builtin_pool=["l%d"%k])
        q=dict(p); q["l0"]=bad; r={a:b for a,b in q.items() if a!="input"}; r["input"]=2
        yield v("fault offered, 2^%d"%(k+1),q); yield v("fault reserved, 2^%d"%k,r,builtin_pool=["l%d"%k])
        yield v("fault reserved 2^%d and once"%k,r,builtin_pool=["l%d"%k,"l0"])
    for w in (0,1,3,4,B-1,B,B+3,10**40): yield "W %d"%w,lab.grant(idt,w),64; yield "C %d"%w,lab.grant(idt,None,w),64
    for vis in (1,2,B-1,B,B+1): yield "plan visit %d"%vis,lab.plan(idt,["id","b",vis],"commit"),64
    for w in ('kind pre-entry','public-projection',"","é","\u2029","x,y:z","{}","?" "?=",'\\u0022'):
        d=lab.plan(idt,["id","b",1],"hold",w); d["batch"]=w; d["start"]=w or "s"; d["context"]["program"]=w; yield "words %r"%w,d,64
    for h in (["h"],["g"],["h","h"],[]): d=copy.deepcopy(idt); d["offered"]=h; yield "offered %s"%h,d,64
    d=copy.deepcopy(idt); d["admissions"]={"h":"input","g":"one"}; d["offered"]=["g"]; yield "two handles",d,64
    d=copy.deepcopy(idt); d["admissions"]={"h":"input","g":"nolabel"}; yield "handle to nothing",d,64
    for s in (["main","entry",0],["main","entry",2],["id","entry",1],["id","b",1],["id","b",7],["nope","b",1],["main","nope",1],["main","r",B]):
        d=copy.deepcopy(idt); d["selection"]=s; yield "selection %s"%s,d,64; yield "selection %s "%s,d,64
    for part in ("W","C"): d=copy.deepcopy(idt); del d["grant"][part]; yield "no "+part,d,64
    d=copy.deepcopy(idt); d["grant"]={}; yield "no grant",d,64
