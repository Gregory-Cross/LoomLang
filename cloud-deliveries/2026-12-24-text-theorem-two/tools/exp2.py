"""Storage refused at the n-th request, for every n; and a small stack. usage: exp2.py TREE EVALUATOR FAIL.SO"""
from image import *
from three import three
import os, secrets, collections, resource
from concurrent.futures import ThreadPoolExecutor
SO=os.path.abspath(sys.argv[3])
s=three["nested"]; right=evaluator(s)["ordinary"]
program=compiled.build("nested",s,"production",[]); wire=compiled.emit.prepare(raw(s),"ordinary")[1]
def child(program,wire,**more):
    ready,w1=os.pipe(); live,w2=os.pipe()
    env=dict(LOOM_M1_READY=str(w1),LOOM_M2_LIVE=str(w2),LOOM_M2_CHALLENGE=secrets.token_hex(16),**more)
    return run.ask([str(program)],wire,ready,live,env=env,pass_fds=(w1,w2))[:3]
def kind(n):
    code,out,why=child(program,wire,LD_PRELOAD=SO,FAIL_AT=str(n))
    whole=out.count(b"\n")
    if out==right[1]: r="the same record"
    elif right[1].startswith(out): r="a beginning of it"
    else: r="ANOTHER, whole record: last line "+out.splitlines()[-1][-60:].decode() if b"public-projection" in out else "other"
    return code,r,why.strip().replace("m1 child: ","")
with ThreadPoolExecutor(4) as e: rows=list(e.map(kind,range(1,400)))
for k,v in sorted(collections.Counter(rows).items(),key=str): print(v,"times:",k)
big=start({"r":["prim","add",["a","b"]],"a":["local","main.x"],"b":["local","main.x"]},"r",W=10**9,C=10**9,x=1<<100000)
print("evaluator on the long sum:",evaluator(big)["ordinary"][0],evaluator(big)["ordinary"][2][:200], evaluator(big)["ordinary"][1][-150:])
# a wide body: 2,000 additions, and the same image with little stack
sites={}; pool={"one":1}
def tree(n):
    k=f"n{len(sites)}"; sites[k]=None
    if n==0: sites[k]=["literal","one"]
    else: sites[k]=["prim","add",[tree(n//2),tree(n-1-n//2)]]
    return k
w=start({},"q",W=10**9,C=10**9,pool=pool); r=tree(2000); w["program"]["definitions"]["main"]["sites"]=sites; w["program"]["definitions"]["main"]["root"]=r; w["selection"]=["main",r,1]
p=compiled.build("wide",w,"production",[]); wr=compiled.emit.prepare(raw(w),"ordinary")[1]; want=evaluator(w)["ordinary"]
print("wide, frame of",24*4002,"bytes: usual stack:",(lambda a:(a[0],a[1]==want[1]))(child(p,wr)))
import subprocess
sh="/bin/sh"
def small(kb):
    ready,w1=os.pipe(); live,w2=os.pipe()
    env=dict(LOOM_M1_READY=str(w1),LOOM_M2_LIVE=str(w2),LOOM_M2_CHALLENGE=secrets.token_hex(16))
    a=run.ask([sh,"-c",f"ulimit -s {kb}; exec '{p}'"],wr,ready,live,env=env,pass_fds=(w1,w2))[:3]
    return a[0],a[1]==want[1],a[1].count(b"\n"),a[2][:80]
print("wide, stack of 96 KiB:",small(96)); print("wide, stack of 256 KiB:",small(256))
