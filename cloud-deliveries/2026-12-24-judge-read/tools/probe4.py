import sys; sys.path.insert(0, sys.argv[1])
from texts import *
from judge import Refused
def j(title, steps):
    try: judge(made(steps)); r="passes"
    except Refused as e: r=str(e)[-330:]
    print("##", title, "=>", " ".join(r.split()), flush=True)
S2=lambda a,b:("I",1,("L.S",pi(sort(a),pi(sort(b),sort(("s",("m",a,b))))),[("L.S.a",pi(sort(a),pi(sort(b),app(c("L.S",a,b),v(1),v(0)))))]),{"ps":(a,b)})
C={
"universes named u and u_1, as the kernel's own": [S2("u","u_1"),("T","L.wrong",eq(NAT,app(c("L.S.rec",1,0,0),TRUE,lam(PROP,lam(app(c("L.S",0,0),TRUE,v(0)),NAT)),lam(PROP,lit(7)),TRUE,app(c("L.S.a",0,0),TRUE,TRUE)),lit(7)),refl(NAT,lit(7)))],
"motive too large for universe": [S2("u","u_1"),("T","L.wrong",eq(NAT,app(c("L.S.rec",0,0,0),TRUE,lam(PROP,lam(app(c("L.S",0,0),TRUE,v(0)),NAT)),lam(PROP,lit(7)),TRUE,app(c("L.S.a",0,0),TRUE,TRUE)),lit(7)),refl(NAT,lit(7)))],
"a constant without a name": [("D",(),NAT,lit(0)),IFF],
"a universe without a name": [("D","L.T",sort(1),pi(NAT,NAT),{"ps":((),)}),IFF],
"a sort without a name": [("I",0,((),sort(1),[("L.A.a",c(()))])),IFF],
"a sort in Prop or not, by its universe, gives data": [("I",0,("L.O",sort("u"),[("L.O.a",c("L.O","u")),("L.O.b",c("L.O","u"))]),{"ps":("u",)}),("D","L.o",pi(c("L.O",0),NAT),app(c("L.O.rec",1,0),lam(c("L.O",0),NAT),lit(0),lit(1))),IFF],
"pair in Sort u: its data taken out": [("I",0,("L.O",sort("u"),[("L.O.a",pi(NAT,c("L.O","u")))]),{"ps":("u",)}),("D","L.o",pi(c("L.O",0),NAT),lam(c("L.O",0),proj("L.O",0,v(0)))),IFF],
}
for k in C: j(k,C[k])
