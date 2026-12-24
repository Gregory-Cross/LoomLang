"""c_long.py CHECKER_DIR: right texts at the limits (long lines, big counts, grants), checker beside image and evaluator."""
import json,sys
from pathlib import Path
S=Path(__file__).resolve().parent; sys.path.insert(0,sys.argv[1]); sys.dont_write_bytecode=True; sys.set_int_max_str_digits(0)
import both,a1_emit,checker
H=S/"x/2026-12-24-checker-and-limits/a/holes"; todo=[]
for n in ("no-24-value-too-long","no-25-line-too-long","yes-big-count","yes-big-grant"):
    d=json.loads((H/(n+".json")).read_text()); d["context"]["descriptors"]["profile"]="a4-pair"; todo.append((n,d))
base=json.loads((H/"yes-bank.json").read_text()); base["context"]["descriptors"]["profile"]="a4-pair"
def one(lit,k,grant=10**9):
    d=json.loads(json.dumps(base)); d.update(pool={"x"*k:lit},admissions=dict(h="x"*k),offered=["h"],builtin_pool=[],declarations=[],grant=dict(W=grant,C=grant),selection=["d","entry",1],program=dict(entry="d",definitions=dict(d=dict(parameters=["p"],root="r",sites=dict(r=["local","d.p"]))))); return d
def longest(d): return max(len(l) for l in both.evaluated(d,"ordinary")[1].splitlines(True))
a=longest(one(5,1000)); b=longest(one(5,2000)); per=(b-a)//1000
k=1000+(4_000_000-a)//per
for x in (k-1,k,k+1): todo.append((f"label of {x} letters, longest line {longest(one(5,x))}",one(5,x)))
for n,d in todo:
    t=a1_emit.emit(a1_emit.written(d),"production")[0]; ok,r=checker.examine(t,d); e=both.evaluated(d,"ordinary"); c=both.compiled(both.image(d,"production"),d,"ordinary")
    print(n,"| checker","yes" if ok else r.decode()[:90],"| image exit",c[0],len(c[1]),c[2][:70].strip(),"| yes is right" if ok and r==c[1]==e[1] and c[0]==0 else "| WRONG YES" if ok else "| no")
