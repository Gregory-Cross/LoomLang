"""Compares HAND-PRICES.md with the reference evaluator and with loom.py; also one unit less of work, or of construction, must stop."""
from loom import *
I,F=load("integer-F.json"),load("fraction-F.json")
Z=lambda k,v:Case("zcmd",k,v)
T=[("A",I,Z(7,Case("truth",1,())),36,4),("B",I,Z(5,(z(1),)),60,7),("C",I,Z(5,(z(-1),z(5))),596,50),
 ("D",F,Case("qcmd",3,((z(1),0),(z(1),1))),380,30),("E",I,Z(5,(z(9),z(0))),250,20),("E'",I,Z(5,(z(0),z(9))),223,18),("F",I,Z(8,(z(-1),z(0),z(0),z(-1))),406,29)]
for n,d,v,w,c in T:
    r=reference(d,v,w,c); m=Machine(d).run(v)
    print(n,show(v),"hand",(w,c),"reference",r,"own",(show(m[0]),*m[1:]),"AGREE" if r[1:3]==(w,c)==m[1:3] and r[0]==show(m[0]) else "DIFFERS")
    for a,b in((w-1,c),(w,c-1)):
        s=reference(d,v,a,b); print("   grant",(a,b),s[0][:90],s[1:])
print("planted: call C with one read left out, (595,50):","caught" if reference(T[2][1],T[2][2])[1:3]!=(595,50) else "MISSED")
