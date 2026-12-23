from h import *
L=["local","main.p"]
show("compare",doc({"main":D("p","r",{"r":["prim","compare",["a","b"]],"a":L,"b":L})}))
show("length",doc({"main":D("p","r",{"r":["length","a"],"a":["literal","pair"]})}))
# analysis
S1={"r":["case_of","s","option",[[1,"b"]],"e"],"s":["case","option",0,"q"],"q":["tuple",["q1"]],"q1":L,"b":["literal","one"],"e":["tuple",["e1"]],"e1":L}
show("A1 else with formed subject: V at main.e",doc({"main":D("p","r",S1)}))
S2=dict(S1); S2["s"]=["case","option",1,"q"]; S2["b"]=["tuple",["e1"]]; S2["e"]=["literal","one"]
show("A2 branch with formed subject: V at main.b (payload 2, or 4)",doc({"main":D("p","r",S2)}))
S3={"l":["let","r","t"],"t":["tuple",["t1"]],"t1":L,"r":["case_of","s","option",[[1,"b"]],"e"],"s":["tuple",["q1"]],"q1":L,"b":["literal","one"],"e":["literal","one"]}
show("A3 wrong kind subject formed, then event: V at main.t",doc({"main":D("p","l",S3)}))
S4={"l":["tuple",["r","t"]],"t":["tuple",["t1"]],"t1":L,"r":["case_of","s","option",[[1,"b"]],"e"],"s":["tuple",["q1"]],"q1":L,"b":["literal","one"],"e":["literal","one"]}
show("A3' as field",doc({"main":D("p","l",S4)}))
# pattern con [] against a formed empty tuple
f=D("q",rules=[([["con","option",0,[]]],"z"),([["var","x"]],"y")],sites={"z":["literal","one"],"y":["literal","zero"]})
show("P1 formed option.0(formed ()) matches con [] ?",doc({"main":D("p","r",{"r":["call","f",["k"]],"k":["case","option",0,"t"],"t":["tuple",[]]}),"f":f}))
show("P1' formed none(not empty)",doc({"main":D("p","r",{"r":["call","f",["k"]],"k":["case","option",0,"t"],"t":["tuple",["u"]],"u":L}),"f":f}))
# only rule fails: failure
f2=D("q",rules=[([["con","option",1,[]]],"z")],sites={"z":["literal","one"]})
nm=doc({"main":D("p","r",{"r":["call","f",["k"]],"k":["prim","add",["a","b"]],"a":L,"b":L}),"f":f2})
show("N1 no rule",nm)
nl=json.loads(json.dumps(nm)); nl["grant"]["L"]=9
show("N2 ruled call refused by L",nl)
nl["grant"]["L"]=9999; nl["grant"]["W"]=32
show("N3 ruled call refused by W",nl)
# jump in ruled def, rule var; refused jump by W
r=D("q s",rules=[([["con","option",1,[["var","x"]]],["var","y"]],"j"),([["con","option",0,[]],["var","y"]],"z")],sites={"j":["call","g",["v","t"]],"v":["local","g.r0.x"],"t":["tuple",["w"]],"w":["literal","one"],"z":["local","g.r1.y"]})
nest={"n0":["case","option",2,0,"empty"],"n1":["case","option",2,1,"n0"],"n2":["case","option",2,1,"n1"]}
j=doc({"main":D("p","r",{"r":["call","g",["a","b"]],"a":L,"b":L}),"g":r},inp="n2",pool=nest)
show("J1 jump of a ruled definition",j)
