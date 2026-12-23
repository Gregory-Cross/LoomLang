from h import *
L=["local","main.p"]
show("1a natural 3 '010'",doc({"main":D("p","r",{"r":L})},inp="x",pool={"x":["natural",3,"010"]}))
show("1b natural 3 '110' =3 bad width",doc({"main":D("p","r",{"r":L})},inp="x",pool={"x":["natural",2,"110"]}))
show("1c natural 2 '11' ",doc({"main":D("p","r",{"r":L})},inp="x",pool={"x":["natural",2,"11"]}))
show("1d natural digits list",doc({"main":D("p","r",{"r":L})},inp="x",pool={"x":["natural",2,[1,1]]}))
show("2 add(add(p,p),p)",doc({"main":D("p","r",{"r":["prim","add",["s","a"]],"s":["prim","add",["a1","a1"]],"a":L,"a1":L})}))
show("2b let t=() in let u=() in (t,u): equal content",doc({"main":D("p","l",{"l":["let","i","m"],"i":["tuple",[]],"m":["let","j","r"],"j":["tuple",[]],"r":["tuple",["x","y"]],"x":["local","main.l"],"y":["local","main.m"]})}))
rule=D("a",rules=[([["con","option",1,[["var","x"]]]],"r")],sites={"r":["prim","add",["x","y"]],"x":["local","f.r0.x"],"y":["local","f.r0.x"]})
show("16,18 f by rules, arg formed case(formed 4)",doc({"main":D("p","c",{"c":["call","f",["k"]],"k":["case","option",1,"n"],"n":["prim","add",["a","a"]],"a":L}),"f":rule}))
show("4 no rules",doc({"main":D("p","r",{"r":L}),"f":D("a",rules=[],sites={})}))
show("4 var twice",doc({"main":D("p","r",{"r":L}),"f":D("a b",rules=[([["var","x"],["var","x"]],"q")],sites={"q":["local","f.r0.x"]})}))
# 4: room with unread variables: 2 params,3 vars... value: 1+2+(2+1)
show("4 unread vars",doc({"main":D("p","r",{"r":["call","f",["a","a"]],"a":L}),"f":D("a b",rules=[([["var","x"],["var","y"]],"q"),([["var","x"],["var","y"]],"q2")],sites={"q":["local","f.r0.x"],"q2":["tuple",["u","u2","u3"]],"u":["local","f.r1.x"],"u2":["local","f.r1.x"],"u3":["local","f.r1.x"]})}))
# 6 : inner visit first. f(n)= case_of cmp ... ; add(1,f(..)) recursion over option nesting
nest={"n0":["case","option",2,0,"empty"],"n1":["case","option",2,1,"n0"],"n2":["case","option",2,1,"n1"]}
fr=D("a",rules=[([["con","option",0,[]]],"z"),([["con","option",1,[["var","x"]]]],"r")],sites={"z":["literal","one"],"r":["tuple",["c"]],"c":["call","f",["v"]],"v":["local","f.r1.x"]})
m=D("p","r",{"r":["call","f",["a"]],"a":L})
show("6 nested",doc({"main":m,"f":fr},inp="n2",pool=nest))
show("6 nested, stop at f.r visit 1 before-quote",doc({"main":m,"f":fr},inp="n2",pool=nest,sched=[["f","r",1],"before-quote"]))
# analysis inside its own subject: g(x)= case_of g'(..)
g=D("a","r",{"r":["case_of","s","option",[[0,"z"],[1,"w"]],None],"s":["local","g.a"],"z":["literal","n0"],"w":["case_of","t","option",[[0,"y"]],"y2"],"t":["call","g",["v"]],"v":["local","g.r.b1"],"y":["literal","n0"],"y2":["literal","n0"]})
show("6b analysis in own subject",doc({"main":D("p","r",{"r":["call","g",["a"]],"a":L}),"g":g},inp="n2",pool=nest))
