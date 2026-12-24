# the counterexample of 0609 on the evaluator itself, with the shelf's program (E4)
import sys, json; sys.path.insert(0,"in/cloud-deliveries/2026-12-24-honest-rivals/rivals")
import loomkit as L
doc=json.load(open("s-proth/examples/17-binary-equations/program.json"))
def go(n,rows,kind,w,W,C): return L.run("loom-linux/evaluator", L.start(doc,(n,tuple(rows),kind,w),"a4-pair",W,C))
for m in (657,1024):
  k=(m+1)*2*41; D=1+m+10; f=128*D*(4+(m+1)*6)
  r=[2]+[0]*(m-1); w=2**m-1
  print(m,"earlier",10*k,4*k,go(1,r,1,w,10*k,4*k)); 
  g=go(1,r,1,w,f,f); print(m,"theirs",f,g)
