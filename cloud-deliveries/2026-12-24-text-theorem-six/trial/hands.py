"""hands.py runs|grants|plans : calls handed over, one inside another. Uses trial.c, which predicts frame, array, handed, waiting, level and all frames below."""
import sys,time; from two import *; t0=time.time()
S1=lambda f,v="n":["prim","sub",["%s1"%v,"%s2"%v]]
def step(f): # n<1 -> the accumulator, else on
    return dict(k=["case_of","c","order",[[0,"d"]],"e"],c=["prim","compare",["c1","c2"]],c1=L(f+".n"),c2=K("one"),d=L(f+".a"))
def less(f): return dict(m=["prim","sub",["m1","m2"]],m1=L(f+".n"),m2=K("one"))
MORE={
 # p hands to q, q to p; the argument that q gives p is itself a call of p: a driver inside the driver's callee
 "inner":(dict(main=D("x","r",r=["call","p",["x1","x2"]],x1=L("main.x"),x2=K("zero")),
   p=D("n a","k",**step("p"),e=["call","q",["m","v"]],v=L("p.a"),**less("p")),
   q=D("n a","k",**step("q"),e=["call","p",["m","v"]],v=["call","p",["z","w"]],z=K("one"),w=["prim","add",["w1","w2"]],w1=L("q.a"),w2=K("one"),**less("q"))),P01,5),
 # f to g to f: to itself through another, one, two and three parameters
 "ring":(dict(main=D("x","r",r=["tuple",["y","z"]],y=["call","f",["x1"]],x1=L("main.x"),z=["call","h",["z1","z2","z3"]],z1=K("three"),z2=L("main.x"),z3=K("one")),
   f=D("n","k",k=["case_of","c","order",[[0,"d"]],"e"],c=["prim","compare",["c1","c2"]],c1=L("f.n"),c2=K("one"),d=L("f.n"),e=["call","g",["m","v"]],v=L("f.n"),**less("f")),
   g=D("n a","k",**step("g"),e=["call","h",["m","v","u"]],v=L("g.a"),u=L("g.n"),**less("g")),
   h=D("n a b","k",**step("h"),e=["call","f",["s"]],s=["prim","add",["s1","m"]],s1=L("h.a"),**less("h"))),P01,4),
 # a let and a choice in front of the hand-over, a call that waits inside both, and a jump between
 "lets":(dict(main=D("x","r",r=["prim","add",["y","z"]],y=["call","u",["y1","y2"]],y1=L("main.x"),y2=K("one"),z=["call","w",["z1","z2"]],z1=K("three"),z2=K("zero")),
   u=D("n a","l",l=["let","li","k"],li=["call","w",["i1","i2"]],i1=K("one"),i2=L("u.a"),k=["case_of","c","order",[[0,"d"],[1,"j"]],"e"],c=["prim","compare",["c1","c2"]],c1=L("u.n"),c2=K("one"),d=L("u.l"),
     j=["call","u",["j1","j2"]],j1=K("zero"),j2=L("u.l"),e=["call","w",["m","v"]],v=L("u.l"),**less("u")),
   w=D("n a","k",**step("w"),e=["call","u",["m","v"]],v=L("w.a"),**less("w"))),P01,5)}
docs=[*((n,doc(copy.deepcopy(d),p,i,W=100000)) for n,(d,p,i) in MORE.items()),("mutual",own("mutual")),("jump",jump)]
if __name__=="__main__":
    N=sys.argv[1]; CC=os.environ.get("CC","gcc"); OPT=os.environ.get("OPT",""); s=Sum(); same=0; codes=collections.Counter()
    for n,d in docs:
        assert "a1_hand" in bundle(d,64)["program.c"].decode()
        if N=="runs":
            for v in range(0,9):
                e=copy.deepcopy(d)
                if type(d["pool"]["input"]) is int:
                    del e["pool"]["input"]; w=[k for k,x in e["pool"].items() if x==v]; e["admissions"]["h"]=w[0] if w else "input"
                    if not w: e["pool"]["input"]=v
                for q in (64,4,3,2,1):
                    z=run(image(e,q,CC,OPT),e); y=run(image(e,q,CC,OPT,harness=False),e); s.add([n,v,q],z); assert (z.exit,z.out)==(y.exit,y.out); same+=1
        for q in (64,3):
            f=image(d,q,CC,OPT)
            if N=="grants":
                for w in range(0,120): s.add([n,"W",w,q],run(f,grant(d,w)))
            if N=="plans":
                for at in call_sites(d):
                    for v in (1,2,3):
                        for a in ("before-quote","hold","commit"):
                            for w in (None,14,23): s.add([n,at,v,a,w,q],run(f,plan(grant(d,w),[*at,v],a)))
    x=s.data(); (HERE/"logs"/("hands-%s-%s%s.json"%(N,CC,OPT.replace(" ","")))).write_text(json.dumps(x))
    print(N,CC,OPT,"runs",x["runs"],"violations",x["bad"],"checks",sum(c[2] for c in x["counts"]),"exits",x["exits"],"the same without the harness",same,round(time.time()-t0,1),"s",x["first"][:2])
    for a,k,n,b in x["counts"]:
        if a[:2] in ("E4","3 ") or a[:1] in "46" : print("  ",a,"|",k,"|",n,"| violations",b)
