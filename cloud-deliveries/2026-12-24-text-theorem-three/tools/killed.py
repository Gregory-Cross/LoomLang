"""A right program whose frame doesn't fit on a small stack: what does the run itself say? usage: killed.py TREE EVALUATOR"""
from image import *
import resource, subprocess
N=2500; sites={"r0":["local","main.x"]}
for i in range(N): sites[f"r{i+1}"]=["prim","add",[f"r{i}",f"l{i}"]]; sites[f"l{i}"]=["local","main.x"]
s=start(sites,f"r{N}",W=50,C=10**9); s["selection"]=["main","entry",1]
prog=compiled.build("killed",s,"production",[])
exe=next(str(x) for x in (prog if isinstance(prog,(list,tuple)) else [prog]) if Path(str(x)).is_file())
keep=resource.getrlimit(resource.RLIMIT_STACK)
for kib in (8192,96):
    resource.setrlimit(resource.RLIMIT_STACK,(kib*1024,keep[1]))
    c,out,err=compiled.child(prog,compiled.emit.prepare(raw(s),"ordinary")[1])
    print(kib,"KiB of stack: exit",c,"| lines:",out.count(b"\n"),"| stderr:",repr(str(err)[:80]))
