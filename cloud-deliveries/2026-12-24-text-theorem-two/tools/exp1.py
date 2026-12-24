"""Part one: real runs of changed texts and of rare cases. usage: exp1.py TREE EVALUATOR"""
from image import *
from three import three
import subprocess, os, resource
s=three["nested"]; right=evaluator(s)["ordinary"]
line=lambda i:f"if(!a1_step(r,&f,{i})) goto stop;\n"
def tell(name,got,want=right):
    code,out,why=got
    ls=out.count(b"\n")
    print(f"{name}\n   exit {code}, {'the same record' if out==want[1] else 'ANOTHER RECORD'}, {ls} lines of {want[1].count(b'\n')}; {why.strip()[:110]}",flush=True)
def edit(name,edits): tell(name,image(s,edits,name)["ordinary"])
edit("nothing",[])
edit("`written` names row 2 twice, row 4 never",[("written[]={2,4,0}","written[]={2,2,0}")])
edit("`written` in the other order",[("written[]={2,4,0}","written[]={4,2,0}")])
edit("a literal's step before the entry's",[(line(0)+line(1)+line(2),line(2)+line(0)+line(1))])
d=text(s).split('program={"')[1][:64]
edit("one character of the digest",[(d,("1" if d[0]!="1" else "2")+d[1:])])
edit("step 0 twice, its cell emptied between",[(line(0),line(0)+"if(!a1_release(r,&f,0,false)) return M1_INVALID;\n"+line(0))])
# a line that is too long: no lack of storage, a proper program
b=start({"r":["prim","add",["a","b"]],"a":["local","main.x"],"b":["local","main.x"]},"r",W=10**9,C=10**9,x=1<<100000)
tell("x + x, x of 100,001 digits",image(b,[],"big")["ordinary"],evaluator(b)["ordinary"])
b=start({"r":["prim","add",["a","b"]],"a":["local","main.x"],"b":["local","main.x"]},"r",W=10**9,C=10**9,x=1<<10000)
tell("x + x, x of 10,001 digits",image(b,[],"big2")["ordinary"],evaluator(b)["ordinary"])
