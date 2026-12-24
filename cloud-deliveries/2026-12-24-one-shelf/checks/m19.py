import sys,json,concurrent.futures as F
S=sys.argv[1]; sys.path.insert(0,S+"/in/cloud-deliveries/2026-12-24-honest-rivals/rivals"); import loomkit as L
P={"e4":("lean/examples/19-primes-below/program.json","a4-pair"),"old3":("lean/examples/19-primes-below/edition-3/program.json","a3b-pair"),"a":(sys.argv[2],"a3b-pair")}
def j(x):
    k,n=x; f,p=P[k]; f=f if f[0]=="/" else S+"/"+f; g=L.run(S+"/loom-linux/evaluator",L.start(json.load(open(f)),n,p)); return n,k,g["answer"],g.get("work"),g.get("construction"),g.get("lines"),g["seconds"]
with F.ThreadPoolExecutor(3) as e:
    for r in e.map(j,[(k,n) for n in map(int,sys.argv[3:]) for k in P]): print(*r)
