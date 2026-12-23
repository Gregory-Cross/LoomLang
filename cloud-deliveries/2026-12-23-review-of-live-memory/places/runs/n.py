from h import *
L=["local","main.p"]
show("get twice the same child",doc({"main":D("p","r",{"r":["get","a","a"],"a":L})}))
show("tuple twice the same child",doc({"main":D("p","r",{"r":["tuple",["a","a"]],"a":L})}))
show("compare twice the same child",doc({"main":D("p","r",{"r":["prim","compare",["a","a"]],"a":L})}))
show("site on no path",doc({"main":D("p","a",{"a":L,"b":L})}))
e=envelope(doc({"main":D("p","a",{"a":L})},pool={"bad":["case","option",3,0,"empty"]})); e["builtin_pool"].append("bad")
r=run(NEW,e); print("builtin_pool bad root",r[0],r[2],json.dumps(r[1][0]["report"]) if r[1] else "")
# jump of a ruled def that then matches nothing
g=D("q",rules=[([["con","option",1,[["var","x"]]]],"j")],sites={"j":["call","g",["v"]],"v":["local","g.r0.x"]})
show("failure after a jump",doc({"main":D("p","r",{"r":["call","g",["a"]],"a":L}),"g":g},inp="some2"))
