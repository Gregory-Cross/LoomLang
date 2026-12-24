import sys; sys.path.insert(0,sys.argv[4])
from image import *
x=lambda n:["local",n]
s=start({"r":["call","f",["a","o"]],"a":x("main.x"),"o":["literal","one"]},"r",pool={"one":1})
s["program"]["definitions"]["f"]=dict(parameters=["n","acc"],root="k",sites={"k":["case_of","t","order",[[1,"z"]],"j"],"t":["prim","compare",["t1","t2"]],"t1":x("f.n"),"t2":["literal","one"],"z":x("f.acc"),
 "j":["call","f",["m","w"]],"m":["prim","sub",["m1","m2"]],"m1":x("f.n"),"m2":["literal","one"],"w":["prim","add",["w1","w2"]],"w1":["call","f",["u","v"]],"u":["literal","one"],"v":x("f.acc"),"w2":["literal","one"]})
s["selection"]=["main","entry",1]; t=text(s); i=t.index("static __attribute__((noinline)) void fill"); print(t[i:t.index("m1_status a1_root")]); print("\n".join(l for l in t.splitlines() if "[" in l[:60] and "={0}" in l))
