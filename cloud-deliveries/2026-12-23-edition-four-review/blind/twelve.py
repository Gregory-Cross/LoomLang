import json,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def st(name,pool,W,C,defs,sel,offered='h',sched="no-external-interruption",decl=[],bp=[],adm=None):
    return dict(batch="R",start=name,context=dict(admission="A",admission_map="M",build="B",descriptors=dict(canonical="K0",hash="H0",profile="a4-pair"),export="b",program="P",schedule=sched,scope="serial-root"),
      pool=pool,admissions=adm or {"h":"x"},offered=[offered],builtin_pool=bp,grant=dict(W=W,C=C),declarations=decl,program=dict(entry="d",definitions=defs),selection=sel)
def b2(op,l=("local","d.p"),r=("literal","y")): return {"d":dict(parameters=["p"],root="r",sites={"r":["prim",op,["a","b"]],"a":list(l),"b":list(r)})}
S=[]
# 1 mul, committed, a factor zero offered, no: 13*11 
S.append(st("s01-mul",{"x":13,"y":11},200,20,b2("mul"),["d","r",1]))
# 2 mul by one: refused for work with S={1,m}
S.append(st("s02-mul-refused-work",{"x":1,"y":29},60,4,b2("mul"),["d","r",1]))
# 3 divmod refused for construction, 45/6, c=3+3+2=8 , a=6,b=3
S.append(st("s03-divmod-refused-construction",{"x":45,"y":6},400,7,b2("divmod"),["d","r",1]))
# 4 short division; both quotient and remainder are used, remainder shifted
S.append(st("s04-short-get-shl",{"x":5,"y":1000,"i":1,"z":0},400,60,{"d":dict(parameters=["p"],root="l",sites={"l":["let","q","s"],"q":["prim","divmod",["a","b"]],"a":["local","d.p"],"b":["literal","y"],"s":["prim","shl",["g","n"]],"g":["get","t","i"],"t":["local","d.l"],"i":["literal","i"],"n":["get","t2","i2"],"t2":["local","d.l"],"i2":["literal","z"]})},["d","s",1]))
# 5 large shift left, certified
S.append(st("s05-shl-certified",{"x":5,"y":2**40+7},50,100,b2("shl"),["d","r",1]))
# 6 large shift right, far
S.append(st("s06-shr-far",{"x":1000,"y":2**40+7},300,1,b2("shr"),["d","r",1]))
# 7 division by a computed zero; pool without zero
S.append(st("s07-computed-zero",{"x":7,"y":9},200,10,{"d":dict(parameters=["p"],root="r",sites={"r":["prim","divmod",["a","s"]],"a":["local","d.p"],"s":["prim","sub",["c","e"]],"c":["local","d.p"],"e":["literal","y"]})},["d","s",1]))
# 8 xor in the body of a rule, one site at both places of an and
S.append(st("s08-rule-xor",{"x":["case","option",2,1,"v"],"v":12,"y":10},300,40,{"d":dict(parameters=["p"],root="k",sites={"k":["call","f",["a"]],"a":["local","d.p"]}),
 "f":dict(parameters=["u"],rules=[dict(patterns=[["con","option",0,[]]],body="n"),dict(patterns=[["con","option",1,[["var","w"]]]],body="e")],sites={"n":["literal","y"],"e":["prim","xor",["m","g"]],"m":["prim","and",["o","o"]],"o":["local","f.r1.w"],"g":["literal","y"]})},["f","e",1]))
# 9 or stopped at its commit under a let and an open analysis
S.append(st("s09-or-stop-at-commit",{"x":9,"y":20,"one":1},300,40,{"d":dict(parameters=["p"],root="c",sites={"c":["case_of","w","option",[[1,"b1"]],"z"],"w":["case","option",1,"o"],"o":["prim","or",["a","b"]],"a":["local","d.p"],"b":["literal","y"],"b1":["local","d.c.b0"],"z":["literal","one"]})},["d","o",1],sched=dict(selection=["d","o",1],after="commit",cause="host")))
# 10 wrong kind: tuple times zero-divisor, then its none is analysed; and stop at hold of a sized shr near
S.append(st("s10-wrong-kind",{"x":["tuple",["y","y"]],"y":6,"n0":0},300,40,{"d":dict(parameters=["p"],root="t",sites={"t":["tuple",["q","s"]],"q":["prim","divmod",["a","b"]],"a":["local","d.p"],"b":["literal","n0"],"s":["prim","shr",["c","e"]],"c":["literal","y"],"e":["literal","n0"]})},["d","s",1],sched=dict(selection=["d","s",1],after="hold",cause="pause")))
# 11 paired refusal, short on both axes
S.append(st("s11-short-refused",{"x":6,"y":300},30,5,b2("divmod"),["d","r",1]))
# 12 equal operands: funded with q=1 r=0, then and of tuple parts; the and refused for work by one
S.append(st("s12-equal-then-and",{"x":200,"y":200,"z":0,"o":1},0,12,{"d":dict(parameters=["p"],root="l",sites={"l":["let","q","s"],"q":["prim","divmod",["a","b"]],"a":["local","d.p"],"b":["literal","y2"],"s":["prim","and",["p2","g"]],"p2":["local","d.p"],"g":["literal","y2"]})},["d","s",1]))
S[-1]["pool"]={"x":200,"y2":201}
# 200/201: a=b=8 B=9 K=1 p=bits(36)=6 R=12 T=57 g=18+2*28+16+3=93 ; w=8+8+12+57+93=178; and: 8+8+8+24+9=57; reads 5, so 1+2+178+2+57=240, minus one
S[-1]["grant"]["W"]=239
open("twelve.jsonl","w").write("".join(json.dumps(s,separators=(",",":"))+"\n" for s in S))
