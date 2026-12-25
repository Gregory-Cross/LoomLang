import sys; sys.path.insert(0, sys.argv[1])
from texts import *
def j(title, steps, names=("L.wrong",)): print("##", title, "=>", judge(made(steps), names)[-420:], flush=True)
B=c("Bool")
LT=("I", 0, ("L.Tree", sort(1), [("L.Tree.leaf", c("L.Tree")),("L.Tree.node", pi(app(c("List", 0), c("L.Tree")), c("L.Tree")))]))
def let_(t,a,b): return let(t,a,b)
C={
# nested helper name taken
"nested1": [("D", ("_nested","L","Tree_1"), NAT, lit(0)), LT, IFF],
"nested2": [("D", ("_nested","List_1"), NAT, lit(0)), LT, IFF],
"nested3": [("I",0,("L.Tree",sort(1),[("L.Tree.node", pi(app(c("List", 0), c("L.Tree")), c("L.Tree")))]),("_nested.L.Tree_1",sort(1),[("_nested.L.Tree_1.x",c("_nested.L.Tree_1"))])), IFF],
"nested4": [("I",0,("L.Tree",sort(1),[("L.Tree.node", pi(app(c("List", 0), c("L.Tree")), c("L.Tree")))]),("_nested.List_1",sort(1),[("_nested.List_1.x",c("_nested.List_1"))])), IFF],
"nested5": [("I",0,("L.Tree",sort(1),[("L.Tree.node", pi(app(c("List", 0), c("L.Tree")), c("L.Tree")))]),("_nested.L.Tree_2",sort(1),[("_nested.L.Tree_2.x",c("_nested.L.Tree_2"))])), IFF],
# unit-like eta with an index
"unitlike-index": [("I",0,("L.U",pi(NAT,sort(1)),[("L.U.mk",app(c("L.U"),lit(0)))])), ("T","L.wrong",pi(app(c("L.U"),lit(0)),pi(app(c("L.U"),lit(0)),eq(app(c("L.U"),lit(0)),v(0),v(1)))),lam(app(c("L.U"),lit(0)),lam(app(c("L.U"),lit(0)),refl(app(c("L.U"),lit(0)),v(0)))))],
"K-false": [two(0,0), ("T","L.wrong",eq(c("L.Two"),c("L.Two.a"),c("L.Two.b")),refl(c("L.Two"),c("L.Two.a")))],
# elimination of a proposition with one member whose field is data
"prop-one-field": [("I",0,("L.W",pi(NAT,PROP),[("L.W.mk",pi(NAT,app(c("L.W"),lit(0))))])), ("D","L.o",pi(app(c("L.W"),lit(0)),NAT),app(c("L.W.rec",1),lam(NAT,lam(app(c("L.W"),v(0)),NAT)),lam(NAT,v(0)),lit(0))),IFF],
"prop-two": [("I",0,("L.O",PROP,[("L.O.a",c("L.O")),("L.O.b",c("L.O"))])),("D","L.o",pi(c("L.O"),NAT),app(c("L.O.rec",1),lam(c("L.O"),NAT),lit(0),lit(1))),IFF],
"imax": [("D","L.T",sort("u"),pi(sort("u"),PROP),{"ps":("u",)}),IFF],
"poly-sort-inductive": [("I",0,("L.S",sort("u"),[("L.S.a",c("L.S","u")),("L.S.b",c("L.S","u"))]),{"ps":("u",)}),("D","L.o",pi(c("L.S",0),NAT),app(c("L.S.rec",1,0),lam(c("L.S",0),NAT),lit(0),lit(1))),IFF],
"let-type": [("T","L.wrong",FALSE,let_(FALSE,c("True.intro"),v(0)))],
"beta-arg": [("T","L.wrong",FALSE,app(lam(FALSE,v(0)),c("True.intro")))],
"nat-lit-succ": [("T","L.wrong",eq(NAT,app(c("Nat.succ"),lit(2**64-1)),lit(0)),refl(NAT,lit(0)))],
"again-axiom": [IFF, ("T","L.wrong",eq(NAT,lit(1),lit(1)),app(lam(c("True"),refl(NAT,lit(1))),c("Lean.trustCompiler")))],
"all-none": [("raw","NS 0 97","NS 1 98","UZ","ES 0","EC 9","T 2  0 0 2"),IFF],
}
for k in sys.argv[2:] or C: j(k,C[k])
