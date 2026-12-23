from h import *
L=["local","main.p"]; F=["prim","add",["x","y"]]
def main(call,extra={}): return D("p","r",{"r":call,"a":L,"b":L,**extra})
show("4 unread vars room f = 1+2+(2+3)=8",doc({"main":main(["call","f",["a","b"]]),"f":D("a b",rules=[([["var","x"],["var","y"]],"q"),([["var","x"],["var","y"]],"q2")],sites={"q":["local","f.r0.x"],"q2":["tuple",["u","u2","u3"]],"u":["local","f.r1.x"],"u2":["local","f.r1.x"],"u3":["local","f.r1.x"]})}))
# 5: jumps. loop g(q,s): case q of option0->s | option1 x -> let t=() in g(x,t)   ; t formed
nest={"n0":["case","option",2,0,"empty"],"n1":["case","option",2,1,"n0"],"n2":["case","option",2,1,"n1"]}
g=D("q s","r",{"r":["case_of","c","option",[[1,"l"]],"z"],"c":["local","g.q"],"z":["local","g.s"],"l":["let","i","j"],"i":["tuple",["n1x","n2x"]],"n1x":["literal","one"],"n2x":["literal","one"],"j":["call","g",["v","w"]],"v":["local","g.r.b0"],"w":["local","g.l"]})
show("5 jump below let and branch",doc({"main":main(["call","g",["a","b"]]),"g":g},inp="n2",pool=nest))
# mutual recursion: f<->h is ordinary
show("5 last place, other definition",doc({"main":main(["call","g",["a"]]) | {"sites":{"r":["call","g",["a"]],"a":L}},"g":D("q","r",{"r":["call","h",["v"]],"v":["local","g.q"]}),"h":D("q","v",{"v":["local","h.q"]})}))
# jump in initializer isn't a jump
show("5 self call in an initializer: ordinary",doc({"main":D("p","r",{"r":["call","k",["a"]],"a":L}),"k":D("q","r",{"r":["case_of","c","option",[[1,"l"]],"z"],"c":["local","k.q"],"z":["literal","one"],"l":["let","i","j"],"i":["call","k",["v"]],"v":["local","k.r.b0"],"j":["local","k.l"]})},inp="n1",pool=nest))
# 7 jump with L too small for a second room
show("7 jump at L = exactly rooms",doc({"main":main(["call","g",["a","b"]]),"g":g},inp="n2",pool=nest,L=20))
# 8 get mixed
for a,b in [("pair","nine"),("pair","pair"),("two","one"),("pair","one"),("empty","zero")]:
    show("8 get %s %s"%(a,b),doc({"main":D("p","r",{"r":["get","x","y"],"x":["literal",a],"y":["literal",b]})}))
for op in ("add","sub","compare"):
    show("8 %s two,pair"%op,doc({"main":D("p","r",{"r":["prim",op,["x","y"]],"x":["literal","nine"],"y":["literal","pair"]})}))
show("8 length two",doc({"main":D("p","r",{"r":["length","x"],"x":["literal","nine"]})}))
