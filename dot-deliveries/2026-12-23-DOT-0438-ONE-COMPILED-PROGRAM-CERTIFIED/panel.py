"""Generate finite source documents independently of writer or checker."""
import json,random,pathlib
def make(name,expr):
 sites={}
 def visit(e):
  s="n"+str(len(sites));sites[s]=None;op=e[0]
  if op in ("local","literal"):item=list(e)
  elif op in ("add","sub"):item=["prim",op,[visit(e[1]),visit(e[2])]]
  elif op=="tuple":item=["tuple",[visit(c)for c in e[1]]]
  else:item=[op,*[visit(x) for x in e[1:]]]
  sites[s]=item;return s
 root=visit(expr)
 return {"batch":"DOT438","start":name,"context":{"admission":"A0","admission_map":"M0","build":"B0","descriptors":{"canonical":"K0","hash":"H0","profile":"a3a-pair"},"export":"b","program":"P"+name,"schedule":"no-external-interruption","scope":"serial-root"},"declarations":[],"grant":{"W":1000000,"C":1000000},"offered":["h0"],"pool":{"v0":2,"v1":3,"v2":0,"v3":1,"v4":9},"builtin_pool":[],"selection":["d",root,1],"admissions":{"h0":"v0"},"program":{"entry":"d","definitions":{"d":{"parameters":["p"],"root":root,"sites":sites}}}}
p=("local","d.p"); lit=lambda s:("literal",s)
def main():
 rng=random.Random(43801)
 def nat(depth):
  if depth==0 or rng.randrange(4)==0:return p if rng.randrange(2)==0 else lit(rng.choice(["v0","v1","v2","v3","v4"]))
  k=rng.randrange(4)
  if k<2:return ("add" if k==0 else"sub",nat(depth-1),nat(depth-1))
  tup=("tuple",tuple(nat(depth-1)for _ in range(rng.randrange(1,4))))
  return ("length",tup) if k==2 else ("get",tup,lit("v2")) # index zero; all tuples nonempty
 five=[("leaf",p),("sum",("add",p,lit("v1"))),("nested",("sub",("add",p,lit("v4")),lit("v3"))),
       ("tuple",("tuple",(p,("add",p,lit("v1"))))),("index",("get",("tuple",(nat(1),nat(1))),lit("v2")))]
 panel=[make(name,e)for name,e in five]+[make(f"draw{i:03}",nat(1+i%3))for i in range(500)]
 path=pathlib.Path(__file__).parent/"DOCS.jsonl"
 with path.open("w")as f:
  for d in panel:f.write(json.dumps(d,separators=(",",":"))+"\n")
if __name__=="__main__":main()
