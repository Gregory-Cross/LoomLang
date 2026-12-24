"""build one start with a tree's own script, run it, print last line, stderr, seconds. argv: tree start [stackbytes]"""
import importlib.util,pathlib,sys,os,time,resource,shutil,json
S=pathlib.Path(os.environ["S"]); T=S/sys.argv[1]
spec=importlib.util.spec_from_file_location("lc",T/"compiler/linux-compile.py"); lc=importlib.util.module_from_spec(spec); spec.loader.exec_module(lc)
if len(sys.argv)>3: resource.setrlimit(resource.RLIMIT_STACK,(int(sys.argv[3]),resource.getrlimit(resource.RLIMIT_STACK)[1]))
raw=pathlib.Path(sys.argv[2]).read_bytes(); f=S/"work"/("r%d"%os.getpid()); t=time.time(); calls=lc.build(raw,f); t1=time.time()
b=lc.compiled(f,raw,"ordinary"); out=b""
while b.open: b.read(); out=(out+b.held)[-3000:]
b.end(False,1e18); print(sys.argv[1],pathlib.Path(sys.argv[2]).name,"room",calls,"build %.1f run %.2f cpu %.2f"%(t1-t,time.time()-t1,b.cpu),"bytes",b.size,"exit",b.exit,out.split(b"\n")[-2][-160:] if out else "",b.said[:100]); shutil.rmtree(f)
