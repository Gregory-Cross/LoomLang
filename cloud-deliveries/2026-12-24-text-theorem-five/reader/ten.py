"""The ten texts against the unchanged ones, run by run."""
from make import *
from run import *
import hashlib
big=dict(w=10**7,c=10**6)
def tup(*v): return lambda d:d["pool"].update({"v%d"%i:x for i,x in enumerate(v)},input=["tuple",["v%d"%i for i in range(len(v))]])
def cases(n): return lambda d:d["pool"].update(n=n)
S={"sum":[("as it is",{}),("input 2",dict(input=2)),("input 17",dict(input=17)),("input 30, large grant",dict(input=30,**big)),("input 62, large grant",dict(input=62,**big)),("input 70, large grant (depth)",dict(input=70,**big)),("W 40",dict(w=40)),("W 41",dict(w=41)),("C 3",dict(c=3)),("W 0 C 0",dict(w=0,c=0)),
  ("stop sum.dec 2 hold",dict(schedule=stop("sum","dec","2"))),("stop sum.tail 3 before-quote",dict(schedule=stop("sum","tail","3","before-quote"))),("stop sum.step 1 commit",dict(schedule=stop("sum","step","1","commit")))],
 "walk":[("as it is",{}),("(4)",dict(edit=tup(4))),("(4,7)",dict(edit=tup(4,7))),("(4,7,2,9,300)",dict(edit=tup(4,7,2,9,300))),("(4,7) W 60",dict(edit=tup(4,7),w=60)),("(4,7) W 90",dict(edit=tup(4,7),w=90)),("(4,7) C 2",dict(edit=tup(4,7),c=2)),("input 5, no tuple",dict(input=5)),
  ("(4,7) stop walk.inc 2 hold",dict(edit=tup(4,7),schedule=stop("walk","inc","2"))),("(4,7) stop walk.tail 1 commit",dict(edit=tup(4,7),schedule=stop("walk","tail","1","commit"))),("70 fields (depth)",dict(edit=tup(*range(2,72)),**big))],
 "turns":[("as it is",{}),("input 2",dict(input=2)),("input 3",dict(input=3)),("input 7",dict(input=7)),("input 25, large grant",dict(input=25,**big)),("input 300, large grant",dict(input=300,**big)),("W 200",dict(w=200)),("W 333",dict(w=333)),("C 9",dict(c=9)),
  ("stop odd.j 1 commit",dict(schedule=stop("odd","j","1","commit"))),("stop even.w 2 hold",dict(schedule=stop("even","w","2")))],
 "shared":[("as it is",{}),("input 0",dict(input=0)),("input 2^70",dict(input=2**70)),("W 20",dict(w=20)),("W 30",dict(w=30)),("C 2",dict(c=2)),("stop d.a 2 hold",dict(schedule=stop("d","a","2"))),("stop d.c 3 commit",dict(schedule=stop("d","c","3","commit")))],
 "branch":[("as it is",{}),("input 0",dict(input=0)),("input 2^70",dict(input=2**70,**big)),("W 20",dict(w=20)),("W 33",dict(w=33)),("C 2",dict(c=2)),("C 5",dict(c=5)),("C 0",dict(c=0)),("stop d.r 1 hold",dict(schedule=stop("d","r","1"))),("stop d.yv 1 commit",dict(schedule=stop("d","yv","1","commit"))),("stop d.xv 1 before-quote",dict(schedule=stop("d","xv","1","before-quote")))]}
def deep(k):
    def e(d): d["pool"]={"n":4,"q0":["case","a",2,0,"n"]}; d["pool"].update({"q%d"%i:["case","a",2,1,"q%d"%(i-1)] for i in range(1,k+1)}); d["pool"]["o"]=d["pool"].pop("q%d"%k); 
    return e
S["loop"]=[("as it is",{}),("no round",dict(edit=deep(0))),("1 round",dict(edit=deep(1))),("9 rounds",dict(edit=deep(9),**big)),("200 rounds",dict(edit=deep(200),**big)),("W 10",dict(w=10)),("W 21",dict(w=21)),("C 0",dict(c=0)),("stop f.v 2 hold",dict(schedule=stop("f","v","2"))),("stop f.v 1 commit",dict(schedule=stop("f","v","1","commit"))),("stop f.k 2 before-quote",dict(schedule=stop("f","k","2","before-quote")))]
def tail(o): return o[max(o.rfind(b'"projection":'),len(o)-170,0):].decode(errors="replace").strip()
def h(o): return hashlib.sha256(o).hexdigest()[:12]
base_={}
for n,(e,t) in W.items():
    if e not in base_:
        p=image(e,text(e)); base_[e]=[(s,x,go(p,start(e,**x))) for s,x in S[e]]
        print("UNCHANGED",e)
        for s,x,(c,o,m) in base_[e]: print("   %-34s exit %d, %d bytes, sha %s %s %s"%(s,c,len(o),h(o),m.strip(),tail(o)))
    p=image(e,t); same=other=0; print(n,"of",e)
    for s,x,a in base_[e]:
        b=go(p,start(e,**x))
        if a==b: same+=1; continue
        other+=1
        at=next((i for i,(y,z) in enumerate(zip(a[1],b[1])) if y!=z),min(len(a[1]),len(b[1])))
        print("   OTHER %-30s exit %d -> %d, %d -> %d bytes, first other byte %d, %r | %r -> %r"%(s,a[0],b[0],len(a[1]),len(b[1]),at,b[2].strip(),a[1][max(0,at-50):at+30].decode(errors="replace"),b[1][max(0,at-50):at+30].decode(errors="replace")))
        if n[:5]=="wrong": print("         results: %s -> %s"%(tail(a[1]),tail(b[1])))
    print("   same %d, other %d"%(same,other),flush=True)
print(__import__("subprocess").run([H.parent/"textcheck3",H/"list-ten"],capture_output=True,text=True).stdout)
