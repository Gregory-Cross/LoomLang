"""The guard functions on ALL values of a finite set, against the Python predicates; the evaluator against the reference on right calls;
commands that the reference must refuse before entry. usage: guards.py [plant]"""
from oracle import *
from collections import Counter
import random
def main():
    I,F=load("integer-F.json"),load("fraction-F.json"); plant=sys.argv[1:]
    atoms=[0,1,2,()]
    tags=[("zrow",0),("zrow",1),("order",0),("order",1),("order",2),("option",0),("option",1),("truth",1),("zcmd",0)]
    l1=atoms+[Case(n,t,p) for n,t in tags for p in atoms]+[(p,) for p in atoms]+[(p,q) for p in atoms for q in atoms]
    l2=l1+[Case(n,t,p) for n,t in tags for p in l1[4:]]+[(p,) for p in l1[4:]]+[(p,q) for p in l1 for q in l1]+[(p,q,1) for p in l1[:12] for q in l1[:12]]
    l2=list({(type(v),show(v)):v for v in l2}.values())
    if plant: # accept every payload of zrow.0 in the integer library
        d=I["program"]["definitions"]["z_isint"]; d["sites"][d["rules"][0]["body"]]=["literal","one"]
    P=[(I,"z_isnat",lambda v:int(nat(v))),(I,"z_isint",lambda v:int(issign(v))),(F,"q_isnat",lambda v:int(nat(v))),(F,"q_isint",lambda v:int(issign(v))),(F,"q_rawstatus",lambda v:state(v,True)),(F,"q_status",lambda v:state(v,False))]
    for d,f,p in P:
        m=Machine(d,f); c=Counter(); bad=[]
        for v in l2:
            g=m.run(v)[0]; c[p(v)]+=1
            if g!=p(v): bad.append(show(v))
        print(f,"on",len(l2),"values; answers",dict(c),"wrong",len(bad),bad[:2])
    # the ordered-rule helper of the envelope gets only answers of compare; a raw order.1(<>) as payload is in shapes.py
    if plant: return
    random.seed(5); n=0; diff=0; big_=lambda:random.choice([1,-1])*random.getrandbits(random.choice([2,9,40]))
    ff=lambda:fr(Q(big_()%4000-2000,random.getrandbits(5)+1)); C=[]
    for op,k in INT:
        for _ in range(8):
            a,b=big_(),big_(); C.append((I,op,[abs(a)] if op=="fromnat" else list(map(z,(a,b,*euclid(a,b)))) if op=="check" else [z(a),z(b)][:len(k)]))
    for op,k in FRA:
        for i in range(6):
            a,b=ff(),ff()
            if "check" in op: c=val(a)+val(b) if "add" in op else val(a)*val(b); x=[a,b,fr(c),*map(z,bez(c.numerator,c.denominator))]
            else: x={"q_fromint":[a[0]],"q_read":[(z(6*i),4)],"q_gcdpublic":[abs(big_()),abs(big_())],"q_harmeach":[i],"q_harmfinal":[i],"q_solve":[fr(Q(random.randint(-3,3),random.randint(1,3))) for _ in range(6)]}.get(op,[a,b][:len(k)])
            C.append((F,op,x))
    ms={id(I):Machine(I),id(F):Machine(F)}
    pl=Counter()
    for d,op,x in C:
        v=cmd(op,x); a=ms[id(d)].run(v); r=reference(d,v); n+=1; diff+=(show(a[0]),*a[1:],0)!=r or a[0]!=right(op,x)
        for f in("get","compare"):
            FAULT.add(f); pl[f]+=ms[id(d)].run(v)[1:]!=r[1:4]; FAULT.discard(f)
    print("right calls on the reference",n,"differences in value, work, construction or events",diff,"; planted price faults seen in",dict(pl),"calls")
    for d,v,t in((I,Case("zcmd",9,1),"command number 9 of 9"),(I,Case("qcmd",0,1),"fraction command to the integer library"),(F,Case("qcmd",15,1),"command number 15 of 15"),(I,Case("zcmd",1,Case("zrow",2,1)),"third kind of row")):
        print("before entry:",t,reference(d,v))
big(main)
