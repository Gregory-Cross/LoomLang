"""Serialize the explicit fixed-table E4 checker; no execution of generated code."""
import sys,json,hashlib,pathlib
J=json.loads(pathlib.Path(sys.argv[1]).read_text())
out=pathlib.Path(sys.argv[2]);out.mkdir(exist_ok=True)
sites={};pool={"empty":["tuple",[]],"yes":["case","truth",2,1,"empty"],"no":["case","truth",2,0,"empty"]}
def put(k,v):
 assert k not in sites,k
 sites[k]=v;return k
def lit(k,label):return put(k,["literal",label])
def nat(k,v):
 label="c"+str(v);pool[label]=v;return lit(k,label)
def read(k,binder):return put(k,["local","main."+binder])
def prim(k,o,a,b):return put(k,["prim",o,[a,b]])
def get(k,t,i):return put(k,["get",t,i])
def guard(k,subject,tag,child,failure):return put(k,["case_of",subject,"order",[[tag,child]],failure])
def adv(x,y,n):
 for _ in range(n):x,y=y,x+y
 return x,y
def guardRows(n):
 if n==len(J["rows"]):return lit("yes"+str(n),"yes")
 p,r,s,_,_=J["rows"][n];k="r"+str(n)+"_"
 ax=prim(k+"ma","mul",read(k+"a","a"),nat(k+"ca",adv(1,0,r)[0]))
 by=prim(k+"mb","mul",read(k+"b","b"),nat(k+"cb",adv(0,1,r)[0]))
 sm=prim(k+"sum","add",ax,by)
 dm=prim(k+"div","divmod",sm,nat(k+"p",p))
 rem=get(k+"rem",dm,nat(k+"one",1))
 cmp=prim(k+"cmp","compare",rem,nat(k+"zero",0))
 return guard(k+"guard",cmp,1,guardRows(n+1),lit(k+"no","no"))
boundB=guard("boundB",prim("cmpB","compare",read("checkB","b"),nat("limitB",109441)),2,guardRows(0),lit("noB","no"))
boundA=guard("boundA",prim("cmpA","compare",read("checkA","a"),nat("limitA",109441)),2,boundB,lit("noA","no"))
topA=put("a",["let",get("readA",read("inputA","p"),nat("indexA",0)),boundA])
root=put("b",["let",get("readB",read("inputB","p"),nat("indexB",1)),topA])
prog={"program":{"entry":"main","definitions":{"main":{"parameters":["p"],"root":root,"sites":sites}}},"declarations":[],"builtin_pool":[],"pool":pool}
def raw(d):return (json.dumps(d,separators=(",",":"),ensure_ascii=False)+"\n").encode()
(out/"program.json").write_bytes(raw(prog))
for i,(a,b) in enumerate([(J["a"],J["b"]),(J["a"]+1,J["b"])],1):
 vals=pool.copy()
 def addnat(n):
  label="c"+str(n);vals[label]=n;return label
 vals["input_tuple"]=["tuple",[addnat(a),addnat(b)]]
 doc={"batch":"fib690","start":f"math-{i}","context":{"admission":"fib690","admission_map":"fib690-map","build":"fib690","descriptors":{"canonical":"K0","hash":"H0","profile":"a4-pair"},"export":"b","program":"fib690","schedule":"no-external-interruption","scope":"serial-root"},"pool":vals,"admissions":{"input":"input_tuple"},"offered":["input"],"grant":{"W":100000000,"C":10000000},"declarations":[],"program":prog["program"],"selection":["main","entry",1],"builtin_pool":[]}
 (out/f"start-{i}.json").write_bytes(raw(doc))
print("sites",len(sites),"pool",len(pool))
