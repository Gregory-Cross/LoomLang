"""Can another program use the libraries as they are? Names that meet, and what an unguarded copy answers (reference evaluator)."""
from oracle import *
I,F=load("integer-F.json"),load("fraction-F.json"); A,B=(x["program"]["definitions"] for x in(I,F))
c=[k for k in A if k in B]; print("definitions",len(A),len(B),"names in both",len(c),"of these other content:",[k for k in c if A[k]!=B[k]])
print("declarations",I["declarations"],F["declarations"])
def reach(D,s):
    seen=set(); todo=[s]
    while todo:
        k=todo.pop()
        if k not in seen: seen.add(k); todo+=[n[1] for n in D[k]["sites"].values() if n[0]=="call"]
    return seen
print("fraction library, never reached from main:",[k for k in B if k not in reach(B,"main")])
print("zsign used anywhere:",'"zsign"' in json.dumps(F["program"]))
def ask(d,op,xs): return reference(host(d,op,len(xs)),xs[0] if len(xs)==1 else tuple(xs),W=20000,C=20000)[0]
bad=Case("zrow",0,())
for op,xs in(("fromnat",[()]),("neg",[Case("zrow",1,())]),("size",[bad]),("mul",[z(0),bad]),("cmp",[z(1),Case("zrow",1,())]),("div",[bad,z(0)]),("check",[z(5),z(0),z(0),z(5)])):
    print("same name, direct call",op,"⟨"+",".join(map(show,xs))+"⟩","integer library:",ask(I,op,xs),"| fraction library:",ask(F,op,xs))
print("unguarded helper q_quot(3,0), grant (20000,20000):",ask(F,"q_quot",[3,0]))
m=json.loads(json.dumps(I)); m["program"]["definitions"].update(B); m["declarations"]=F["declarations"]
g=json.loads(json.dumps(F)); g["program"]["definitions"].update(A); g["declarations"]=F["declarations"]
for t,d in(("fraction definitions laid over the integer ones",m),("integer definitions laid over the fraction ones",g)):
    d["program"]["definitions"]["main"]=B["main"]
    print(t+": mul(0, zrow.0(⟨⟩)) =",ask(d,"mul",[z(0),bad]),"; q_add(1/2,1/3) =",ask(d,"q_add",[fr(Q(1,2)),fr(Q(1,3))]))
# a caller that takes only what it needs
n=reach(A,"mul"); s=json.loads(json.dumps(I)); s["program"]["definitions"]={k:A[k] for k in A if k in n}; s["declarations"]=[["zrow",2]]
h=host(s,"mul",2); print("mul alone needs",sorted(n),"; -6*7 =",reference(h,(z(-6),z(7)))[:3])
