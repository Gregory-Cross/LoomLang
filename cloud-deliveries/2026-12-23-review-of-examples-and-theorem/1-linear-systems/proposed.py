"""PROPOSED first example: rows (1,2,3),(4,5,6),(7,8,9). Writes start documents, runs them on the real evaluator. usage: proposed.py DELIVERY EVALUATOR"""
import sys,json
sys.argv=[sys.argv[0],sys.argv[1],sys.argv[2],"0","0"]
from realrun import *
A=[[1,2,3],[4,5,6],[7,8,9]]; Path("starts-proposed").mkdir(exist_ok=True)
for name,v in [("no-solution",full(A,[1,1,2],con([1,-2,1]),n=3)),("same-y-other-b",full(A,[1,1,1],con([1,-2,1]),n=3)),("solution",full(A,[1,1,1],sol(1,[-1,1,0]),n=3)),
               ("wrong-y",full(A,[1,1,2],con([1,-2,2]),n=3)),("thirds",full([[1,1],[1,-2]],[1,0],sol(3,[2,1]),n=2))]:
    m=M["full"].run(v); d=encode("full",v,m[1],m[2],name); d["batch"]="linear"; f=Path("starts-proposed")/(name+".json"); f.write_text(json.dumps(d,ensure_ascii=False)+"\n")
    g=real(d,"ordinary",f.read_bytes()); print(name,g,"oracle:",judge_full(v),"agrees with loomlite:",tuple(g)==(show(m[0]),)+m[1:])
