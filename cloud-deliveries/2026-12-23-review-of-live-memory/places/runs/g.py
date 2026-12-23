from h import *
import copy
L=["local","main.p"]
one=doc({"main":D("p","a",{"a":L})})
def var(f,base=one):
    d=copy.deepcopy(base); f(d); return d
print("######## screen: an analysis as operand")
an={"r":["prim","add",["c","a"]],"a":L,"c":["case_of","s","option",[[1,"b"]],"e"],"s":["literal","some2"],"b":["local","main.c.b0"],"e":["literal","one"]}
show("M1 add(analysis,p)",doc({"main":D("p","r",an)}))
show("M1b same on a3b base",doc({"main":D("p","r",an)}),profile="a3b-pair",image=BASE)
an2=dict(an); an2["r"]=["tuple",["c","a"]]
show("M1c tuple(analysis,p)",doc({"main":D("p","r",an2)}))
print("######## grant")
show("G0 no L",var(lambda d:d["grant"].pop("L")))
show("G1 none",var(lambda d:d.update(grant={})))
show("G2 no L, extra X",var(lambda d:d.update(grant={"W":9,"C":9,"X":1})))
show("G3 L string",var(lambda d:d["grant"].update(L="9")))
show("G4 L -1",var(lambda d:d["grant"].update(L=-1)))
rc=run(NEW,envelope(one,profile="a3b-pair")); print("G5 L under a3b:",rc[0],rc[2].strip())
show("G6 no L + selection visit 0, linked-exact",var(lambda d:(d["grant"].pop("L"),d.update(selection=["main","a",0]))),observer="linked-exact")
print("######## pool")
show("Q1 unreached case of wrong count",doc({"main":D("p","a",{"a":L})},pool={"bad":["case","option",3,0,"empty"]}))
show("Q2 literal reads it",doc({"main":D("p","a",{"a":["literal","bad"]})},pool={"bad":["case","option",3,0,"empty"]}))
print("######## binders")
show("B1 let at site p, param p, nobody reads",doc({"main":D("p","p",{"p":["let","i","b"],"i":["literal","one"],"b":["literal","two"]})}))
show("B2 same, read",doc({"main":D("p","p",{"p":["let","i","b"],"i":["literal","one"],"b":["local","main.p"]})}))
print("######## entry jumps to itself")
nest={"n0":["case","option",2,0,"empty"],"n1":["case","option",2,1,"n0"],"n2":["case","option",2,1,"n1"]}
show("E1",doc({"main":D("p","r",{"r":["case_of","c","option",[[1,"j"],[0,"z"]],None],"c":L,"j":["call","main",["v"]],"v":["local","main.r.b0"],"z":["tuple",[]]})},inp="n2",pool=nest))
print("######## same child twice, with child that waits")
show("T1 add(s,s), s=length(tuple(p,p)) ",doc({"main":D("p","r",{"r":["prim","add",["s","s"]],"s":["length","t"],"t":["tuple",["x","y"]],"x":L,"y":L})}))
show("T2 f(k,k): formed once, held twice",doc({"main":D("p","l",{"l":["let","k","r"],"k":["tuple",["x"]],"x":L,"r":["call","f",["u","v"]],"u":["local","main.l"],"v":["local","main.l"]}),"f":D("a b","t",{"t":["tuple",[]]})}))
show("T3 formed equals pooled pair",doc({"main":D("p","r",{"r":["tuple",["x","y"]],"x":["literal","two"],"y":["literal","one"]})}),verbose=False)
show("Z formed zero",doc({"main":D("p","l",{"l":["let","z","t"],"z":["prim","sub",["x","y"]],"x":["literal","one"],"y":["literal","one"],"t":["tuple",["u","v"]],"u":["local","main.l"],"v":["literal","zero"]})}))
print("######## stops")
j=doc({"main":D("p","r",{"r":["case_of","c","option",[[1,"j"],[0,"z"]],None],"c":L,"j":["call","main",["v"]],"v":["local","main.r.b0"],"z":["tuple",[]]})},inp="n2",pool=nest,sched=[["main","j",1],"commit"])
show("S1 commit stop at a jump",j)
show("S2 stop at an analysis",doc({"main":D("p","r",{"r":["case_of","c","option",[[1,"v"],[0,"z"]],None],"c":L,"v":["local","main.r.b0"],"z":["tuple",[]]})},sched=[["main","r",1],"commit"]))
show("S3 commit stop at a ruled call",doc({"main":D("p","r",{"r":["call","f",["a"]],"a":L}),"f":D("q",rules=[([["var","x"]],"z")],sites={"z":["literal","one"]})},sched=[["main","r",1],"commit"]))
show("S4 hold at entry",var(lambda d:d.update(context={"schedule":{"selection":["main","entry",1],"after":"hold","cause":"x"}})))
