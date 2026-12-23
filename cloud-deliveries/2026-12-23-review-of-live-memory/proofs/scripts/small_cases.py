"""The smallest cases, on the image."""
from first import *
from own import Run,room
def last(d,obs="ordinary"):
    c,l,e,_=run(IM,d,obs)
    if c: return c,e.strip()
    ev=[x for x in l if x["kind"]=="private-event"]; f=[y for y in ev[-1]["fragments"] if y["phase"]=="LiveCheck"]
    r=Run(d).go(); assert r.peak==l[-1]["largest_alive"]
    return {k:v for k,v in l[-1]["projection"].items() if k in("result","stop","failure")},"largest_alive",l[-1]["largest_alive"],"events",len(ev),"last LiveCheck",[(y["values"],y["rooms"],y["growth"]) for y in f]
def sched(site,after,v=1): return {"schedule":{"selection":["main",site,v],"after":after,"cause":"x"}}
print("1d",last(D(main_id,C=0)))
tup={"main":{"parameters":["x"],"sites":{"r":["tuple",[]]},"root":"r"}}
print("--- corollary of 3: a stop at hold")
for prog,site in((main_id,"entry"),(tup,"r")):
    for after in("before-quote","hold","commit"):
        N=last(D(prog,context=sched(site,after)))[2]
        for L in (N,N-1,N+1,N+2,N+3):
            if L>=0: print(site,after,"N",N,"L",L,last(D(prog,L=L,context=sched(site,after))))
print("--- 1c: the greatest A for odd W: rho*(W+1)/2 + min(C,(W-1)/2)")
def chain(k,W,C):
    """(W+1)/2 definitions in a ring; each calls the next; the first C of them hand on a new empty tuple, the others what they got.
    k literals are written behind the call, which makes the room 3+k."""
    n=(W+1)//2; names=["main"]+["d%d"%i for i in range(1,max(n,2))]; ds={}
    for i,me in enumerate(names):
        s={"a":["tuple",[]] if i<C else ["local",me+".x"],"c":["call",names[(i+1)%len(names)],["a"]]}
        for q in range(k): s["l%d"%q]=["literal","one"]
        if k: s["r"]=["tuple",["c"]+["l%d"%q for q in range(k)]]
        ds[me]={"parameters":["x"],"sites":s,"root":"r" if k else "c"}
    return D(ds,W=W,C=C,L=10**6)
num=0
for k in(0,1,2,7):
    for W in(1,3,5,9,21):
        for C in range(0,(W-1)//2+3):
            d=chain(k,W,C); x=last(d); num+=1; top=(3+k)*(W+1)//2+min(C,(W-1)//2)
            assert max(room(q) for q in d["program"]["definitions"].values())==3+k
            assert x[2]==top,(k,W,C,x,top)
            if W==9 and k==0 or W==21 and k==7 and C==10: print("room",3+k,"W",W,"C",C,"A",x[2],"the text's C + room*W",C+(3+k)*W)
print(num,"starts of the family, each reaches the value exactly")
print("--- a larger last holder: the answer of the run when no room is open")
r=Run(D(main_id)).go(); print("holders - rooms after the entry has returned:",-r.stats["run-result"])
print("--- 1b: V = C reached: main(x) = (), C = 1"); print(last(D(tup,C=1)))
print("--- 5: main(x) = (), N = 4, L = 2: refused at the entry, not at the event that reaches N"); print(last(D(tup,L=2)))
