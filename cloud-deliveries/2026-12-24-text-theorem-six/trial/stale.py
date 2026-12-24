"""stale.py : what lies in the driver's array behind the arguments of a call that was handed over, and does anybody read it?"""
import hands; from two import *
import edge
H={r["name"]:r["start"] for r in json.loads((M2/"development/a1_hand.json").read_bytes())}
one=doc(dict(main=D("x","r",r=["call","f",["a","b"]],a=L("main.x"),b=K("three")),f=D("n m","r",r=["call","g",["s"]],s=["prim","add",["s1","s2"]],s1=L("f.n"),s2=L("f.m")),g=D("k","r",r=L("g.k"))),P01,5)
P=[("2 to 1",one),*((n,grant(d,3000)) for n,d in hands.docs),("three",json.loads((S/"e4/reference/lean/E4-text/texts/three.json").read_text())),*((n,d) for n,d in H.items() if "a1_hand" in bundle(d,64)["program.c"].decode())]
def text(d): return b"a1_hand(r,&f" in bundle(d,64)["program.c"]
s=Sum(); same=other=0; planted=collections.Counter()
for n,d in P:
    f=image(d); plain=run(image(d,harness=False),d); os.environ.pop("TRIAL_POISON",0); z0=run(f,d); s.add(n,z0); handed=any(q[0]=="E4 behind the arity" for q in (z0.trial["t"] if z0.trial else []))
    os.environ["TRIAL_POISON"]="1"; z=run(f,d); ok=(z.exit,z.out)==(plain.exit,plain.out) and not z.bad; same+=ok; other+=not ok
    os.environ["TRIAL_POISON"]="2"; z=run(f,d); planted["noticed" if (z.exit,z.out)!=(plain.exit,plain.out) or z.bad else "NOT NOTICED" if handed else "no call was handed over in this run"]+=1
x=s.data(); print(len(P),"programs with a driver, violations",x["bad"]); tot=collections.Counter()
for a,k,n,b in x["counts"]:
    if a=="E4 behind the arity": print("  ",n,k); tot[k.split(",")[0]]+=n
print(dict(tot)); print("poison behind the arity: the same exit and bytes",same,"other",other,"| planted, poison in the last argument too:",dict(planted))
