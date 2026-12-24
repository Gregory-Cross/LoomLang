import sys, json; sys.path.insert(0,"in/cloud-deliveries/2026-12-24-honest-rivals/rivals")
import loomkit as L
doc=json.load(open("s-proth/examples/17-binary-equations/program.json"))
def bad(m,n=1):
  k=(m+1)*2*41; g=L.run("loom-linux/evaluator", L.start(doc,(n,(2,)+(0,)*(m-1),1,2**m-1),"a4-pair",10*k,4*k)); return str(g["answer"]).startswith("Stop"),g
lo,hi=8,1024
while hi-lo>1:
  mid=(lo+hi)//2
  if bad(mid)[0]: hi=mid
  else: lo=mid
print("n=1: enough at m =",lo,"cut at",hi,bad(lo)[1],bad(hi)[1])
