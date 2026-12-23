"""Candidate authorship only. No evaluation."""
import json,pathlib
out=pathlib.Path(__file__).parent
def n(tag,*a):return [tag,*a]
def literal(k):return n("literal",k)
def local(b):return n("local",b)
def plain(sites,root,params=("p",)):return dict(parameters=list(params),sites=sites,root=root)
def rules(sites,rs,params=("p",)):return dict(parameters=list(params),sites=sites,rules=[dict(patterns=p,body=b) for p,b in rs])
def con(j,v):return n("con","c",j,[n("var",v)])
def doc(i,defs,grant,profile="a3a-pair",pool=None,roots=None,decl=()):
 return dict(batch="D0294",start=f"A{i:02}",context=dict(admission="A0",admission_map="M0",build="B0",descriptors=dict(canonical="K0",hash="H0",profile=profile),export="b",program=f"P{i:02}",schedule="no-external-interruption",scope="serial-root"),pool=pool if pool is not None else {"z":0,"one":1,"x":2,"three":3},admissions={"in":"x"},offered=["in"],grant=grant,declarations=list(decl),program=dict(entry="d",definitions=defs),selection=["d","entry",1],builtin_pool=roots or [])
def g(w,c):return {"W":w,"C":c}
D=[]
s={}
fields=[]
for site,op,a,b in [('a','add','x','one'),('b','add','x','x'),('c','sub','one','x'),('u','compare','x','three'),('v','compare','one','x'),('w','compare','x','x')]:
 s[site+'l']=literal(a);s[site+'r']=literal(b);s[site]=n("prim",op,[site+'l',site+'r']);fields.append(site)
s["r"]=n("tuple",fields)
D.append(doc(1,{"d":plain(s,"r")},g(300,100)))
pool={"z":0,"one":1,"x":2,"three":3,"t":["tuple",["one","x"]]}
s={};fields=[]
for site,op,a,b in [('a','get','t','z'),('b','get','t','three'),('c','get','x','z'),('f','add','t','x'),('h','sub','t','x'),('i','compare','t','x')]:
 s[site+'l']=literal(a);s[site+'r']=literal(b);s[site]=n("get",site+'l',site+'r') if op=="get" else n("prim",op,[site+'l',site+'r'])
for site,a in [('d','t'),('e','x')]:s[site+'l']=literal(a);s[site]=n("length",site+'l')
for site,a in [('j','one'),('k','z'),('m','z')]:
 s[site+'l']=literal(a);s[site+'r']=literal('x');s[site]=n("tuple",[site+'l',site+'r'])
s['r']=n("tuple",list('abcdefhijkm'))
D.append(doc(2,{"d":plain(s,"r")},g(300,100),pool=pool,roots=["t"]))
pool={"z":0,"one":1,"x":2,"three":3,"c0":["case","c",2,0,"x"],"c1":["case","c",2,1,"x"]}
s={"al":literal("c0"),"au":literal("one"),"ab":local("d.a.b1"),"a":n("case_of","al","c",[[1,"au"],[0,"ab"]],None),
"bl":literal("c1"),"bu":literal("three"),"be":literal("one"),"b":n("case_of","bl","c",[[0,"bu"]],"be"),
"cl":literal("x"),"cu":literal("three"),"ce":literal("one"),"c":n("case_of","cl","c",[[0,"cu"]],"ce"),
"zl":literal("c0"),"z":n("call","f",["zl"]),"yr":local("d.y"),"y":n("let","z","yr"),"r":n("tuple",["a","b","c","y"])}
f={"v":local("f.r0.v"),"old":local("f.r1.v"),"new":n("case","c",1,"old"),"again":n("call","f",["new"])}
D.append(doc(3,{"d":plain(s,"r"),"f":rules(f,[([con(1,"v")],"v"),([con(0,"v")],"again")])},g(300,100),"a3b-pair",pool,["c0","c1"],[["c",2]]))
f=rules({"v":local("f.r0.v")},[([con(1,"v")],"v")])
s={"x":local("d.p"),"call":n("call","f",["x"]),"a":n("case_of","call","c",[[0,"body"]],"other"),"body":literal("one"),"other":literal("three")}
D.append(doc(4,{"d":plain(s,"a"),"f":f},g(20,10),"a3b-pair",decl=[["c",2]]))
s={"x":local("d.p"),"one":literal("one"),"call":n("call","f",["x"]),"r":n("tuple",["one","call"])}
D.append(doc(5,{"d":plain(s,"r"),"f":f},g(3,10),"a3b-pair",decl=[["c",2]]))
s={"x":local("d.p"),"i":n("case_of","x","c",[[0,"ib"]],"ie"),"ib":literal("one"),"ie":literal("three"),"a":n("case_of","i","c",[[0,"ab"]],"ae"),"ab":literal("one"),"ae":literal("three")}
D.append(doc(6,{"d":plain(s,"a")},g(1,10),"a3b-pair",decl=[["c",2]]))
for i,op,a,b,w,c in [(7,"add","one","x",30,2),(8,"sub","three","one",40,1),(11,"compare","x","three",40,1)]:
 D.append(doc(i,{"d":plain({"a":literal(a),"b":literal(b),"r":n("prim",op,["a","b"])},"r")},g(w,c)))
D.append(doc(9,{"d":plain({"a":literal("x"),"b":literal("one"),"r":n("tuple",["a","b"])},"r")},g(4,1)))
D.append(doc(10,{"d":plain({"x":local("d.p"),"r":n("case","c",0,"x")},"r")},g(20,1),decl=[["c",2]]))
D.append(doc(12,{"d":plain({"x":local("d.p")},"x")},{"W":20}))
D.sort(key=lambda x:x["start"])
(out/"DOCUMENTS.jsonl").write_text("".join(json.dumps(x,ensure_ascii=False,separators=(",",":"))+"\n" for x in D),encoding="utf-8")
