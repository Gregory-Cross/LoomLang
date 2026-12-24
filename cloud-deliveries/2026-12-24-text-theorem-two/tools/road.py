"""For the road: how a choice is printed, and what a run says that meets the limit of nested calls. usage: road.py TREE EVALUATOR"""
from image import *
x=lambda n:["local",n]
s=start({"r":["prim","add",["o","c"]],"o":["literal","one"],"c":["let","m","k"],"m":["case_of","s","option",[[1,"p"]],"e"],"s":["get","t","i"],"t":x("main.x"),"i":["literal","one"],
 "p":["let","q","w"],"q":["literal","one"],"w":x("main.m.b0"),"e":["literal","one"],"k":x("main.c")},"r",pool={"one":1}); s["selection"]=["main","entry",1]
s2=start({"m":["let","a","k"],"a":["case_of","s","option",[[1,"p"]],"e"],"s":["get","t","i"],"t":x("main.x"),"i":["literal","one"],"p":["let","q","w"],"q":["literal","one"],"w":x("main.a.b0"),"e":["literal","one"],"k":x("main.m")},"m",pool={"one":1}); s2["selection"]=["main","entry",1]
t=text(s2); print("\n".join(l for l in t.split("\n") if l.startswith(('{"','static const arm')))); b=t[t.index("cell frame["):]; print(b[:b.index("return M1_DONE")])
d=start({"r":["call","g",["a"]],"a":x("main.x")},"r",W=10**5,C=10**5); d["selection"]=["main","entry",1]
d["program"]["definitions"]["g"]=dict(parameters=["n"],root="q",sites={"q":["prim","add",["u","v"]],"u":["call","g",["w"]],"w":x("g.n"),"v":x("g.n")})
def tell(a):
    if isinstance(a,tuple): print("the bench says:",a[0]); a=a[1]
    c,o,w=a["ordinary"]; l=json.loads(o.splitlines()[-1]); print("exit",c,"lines",o.count(b"\n"),l.get("projection",{}).get("stop"),w[:80])
print("endless calls that wait, allowance 10^5:"); tell(image(d,[],"deep")); tell(evaluator(d))
