"""One program made for the test: main, even and odd call one another, odd also itself in last place. usage: turns.py TREE EVALUATOR OUT.json"""
import sys; OUT=sys.argv[3]
from image import *
x=lambda n:["local",n]; one=["literal","one"]
s=start({"r":["let","a","t"],"a":["call","even",["b","z"]],"b":x("main.x"),"z":["literal","zero"],"t":["tuple",["t1","t2"]],"t1":x("main.r"),"t2":x("main.x")},"r",pool={"one":1,"zero":0,"five":5},x=9,W=3000)
s["program"]["definitions"]["even"]=dict(parameters=["n","acc"],root="k",sites={"k":["case_of","c","order",[[0,"d"]],"e"],"c":["prim","compare",["c1","c2"]],"c1":x("even.n"),"c2":one,"d":x("even.acc"),
 "e":["call","odd",["m","w"]],"m":["prim","sub",["m1","m2"]],"m1":x("even.n"),"m2":one,"w":["prim","add",["w1","w2"]],"w1":x("even.acc"),"w2":x("even.n")})
s["program"]["definitions"]["odd"]=dict(parameters=["n","acc"],root="k",sites={"k":["case_of","c","order",[[0,"d"]],"e"],"c":["prim","compare",["c1","c2"]],"c1":x("odd.n"),"c2":one,"d":x("odd.acc"),
 "e":["let","m","f"],"m":["prim","sub",["m1","m2"]],"m1":x("odd.n"),"m2":one,"f":["case_of","g","order",[[0,"h"]],"j"],"g":["prim","compare",["g1","g2"]],"g1":x("odd.e"),"g2":["literal","five"],
 "h":["call","even",["h1","h2"]],"h1":x("odd.e"),"h2":x("odd.acc"),"j":["call","odd",["j1","j2"]],"j1":x("odd.e"),"j2":["prim","add",["j3","j4"]],"j3":x("odd.acc"),"j4":x("odd.e")})
s["selection"]=["main","entry",1]; Path(OUT).write_bytes(raw(s))
if __name__=="__main__":
    for o,(e,out,err) in evaluator(s).items(): print(o,e,out.decode().splitlines()[-1][-200:] if out else err)
