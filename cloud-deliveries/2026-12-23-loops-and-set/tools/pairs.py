from lp import *
L=[i%13 for i in range(200)]
step=lambda *a:["call","walk",*a]
def loop(ps,body,init): return {"main":(["x"],["call","walk",*init]),"walk":(ps,body)}
done={1:"s"}
P=["i","s","t","n"]; I=[0,0,"x",["length","x"]]
T=["compare","i","n"]
base=loop(P,["if",T,done,step(["add","i",1],["add","s",["get","t","i"]],"t","n")],I)
R={}
R["accumulator (page)"]=base
R["work left waiting: t[i]+walk(i+1)"]=loop(["i","t","n"],["if",T,{1:0},["add",["get","t","i"],step(["add","i",1],"t","n")]],[0,"x",["length","x"]])
R["passed-through first"]=loop(["t","n","i","s"],["if",T,done,step("t","n",["add","i",1],["add","s",["get","t","i"]])],["x",["length","x"],0,0])
R["length asked each turn, n not carried"]=loop(["i","s","t"],["if",["compare","i",["length","t"]],done,step(["add","i",1],["add","s",["get","t","i"]],"t")],[0,0,"x"])
R["state in a pair"]=loop(["p","t","n"],["if",["compare",["get","p",0],"n"],{1:["get","p",1]},step(["tuple",["add",["get","p",0],1],["add",["get","p",1],["get","t",["get","p",0]]]],"t","n")],[["tuple",0,0],"x",["length","x"]])
R["stop unless less"]=loop(P,["if",T,{0:step(["add","i",1],["add","s",["get","t","i"]],"t","n")},"s"],I)
cond=lambda a:["if",["compare",a,5],{2:["add","s",a]},"s"]
R["entries above 5: get twice"]=loop(P,["if",T,done,step(["add","i",1],cond(["get","t","i"]),"t","n")],I)
R["entries above 5: let"]=loop(P,["if",T,done,step(["add","i",1],["let","v",["get","t","i"],cond("v")],"t","n")],I)
for k,d in R.items(): print(k.ljust(45),run(start(d,None,L)))
print("names of 30 letters".ljust(45),run(start(base,None,L,prefix="a_rather_long_name_for_a_site_")))
sq=lambda a:["add",a,a]
R=loop(P,["if",T,done,step(["add","i",1],["let","v","i",["add","s",sq("v")]],"t","n")],I); print("let of a plain read".ljust(45),run(start(R,None,L)))
R=loop(P,["if",T,done,step(["add","i",1],["add","s",sq("i")],"t","n")],I); print("the read twice".ljust(45),run(start(R,None,L)))
