"""argv: folder of starts, runs, out. Interleaved runs, wall seconds, process start included. Build each program once per tree."""
import importlib.util,json,os,pathlib,subprocess,sys,time,statistics,resource
S=pathlib.Path(os.environ["S"]); N=int(sys.argv[2]); res={}
only=sys.argv[4].split(",") if len(sys.argv)>4 else None
def mod(tree):
    spec=importlib.util.spec_from_file_location("lc_"+tree,S/tree/"compiler/linux-compile.py"); m=importlib.util.module_from_spec(spec); 
    for k in [k for k in sys.modules if k.startswith("a1_") or k in("calls","arms","choices","shared","a2_export","a2_subject","call_twins")]: del sys.modules[k]
    sys.path[:]=[p for p in sys.path if "/compiler/m2" not in p]; spec.loader.exec_module(m); return m
starts=sorted(pathlib.Path(sys.argv[1]).glob("*.json")); jobs=[]
for p in starts:
    if only and p.stem not in only: continue
    raw=p.read_bytes(); d=json.loads(raw); n=p.stem
    ev=[str(S/"ev/evaluator"),d["batch"]+"/"+d["start"],"ordinary","program-stdin",str(len(raw))]
    jobs+=[(n,"evaluator",ev,raw,"/dev/null",None),(n,"evaluator, file",ev,raw,str(S/"work/out"),None)]
for tree,flag in (("full","-O0"),("lazy","-O0"),("quiet","-O0"),("quiet","-O2")):
    m=mod(tree); import a1_emit
    for p in starts:
        if only and p.stem not in only: continue
        raw=p.read_bytes(); f=S/"work"/f"b-{p.stem}-{tree}{flag}"
        import shutil; shutil.rmtree(f,ignore_errors=True)
        t=time.time()
        if flag=="-O2":   # recompile the finished text
            src=S/"work"/f"b-{p.stem}-quiet-O0"; shutil.copytree(src,f); (f/"program").unlink()
            fl=[x if x!="-O0" else "-O2" for x in m.FLAGS]
            subprocess.run(["gcc",*fl,"-isystem",str(m.M2.parent/"linux"),"-isystem",str(m.M2/"editions/E3/tests/linux"),*sorted(x.name for x in f.glob("*.c")),"-o","program"],cwd=f,check=True)
        else: m.build(raw,f)
        res.setdefault(p.stem,{})["build "+tree+flag]=[round(time.time()-t,2)]
        offer=a1_emit.prepare(raw,"ordinary")[1]; name={"full":"compiled","lazy":"compiled, each line once","quiet":"compiled, answer and price only"}[tree]+(" -O2" if flag=="-O2" else "")
        jobs.append((p.stem,name,[str(f/"program")],offer,"/dev/null","child"))
        if tree=="full": jobs.append((p.stem,name+", file",[str(f/"program")],offer,str(S/"work/out"),"child"))
T=S/"twins"
if (T/"cmds.json").exists():
    for n,name,cmd in json.load(open(T/"cmds.json")):
        if n not in {p.stem for p in starts}: continue
        if only and n not in only: continue
        jobs.append((n,name,cmd,b"","/dev/null",None))
def run(j):
    n,name,cmd,given,sink,kind=j; f=open(S/"work/in","w+b"); f.write(given); f.seek(0); out=open(sink,"wb"); env=dict(os.environ); fds=()
    if kind: r,w=os.pipe(); env={"LOOM_M1_READY":str(w)}; fds=(w,)
    t=time.perf_counter(); q=subprocess.Popen(cmd,stdin=f,stdout=out,stderr=subprocess.PIPE,env=env,pass_fds=fds); said=q.stderr.read(); q.wait(); t=time.perf_counter()-t
    if kind: os.close(w); os.close(r)
    if q.returncode: sys.exit((n,name,q.returncode,said[:200]).__repr__())
    res[n].setdefault(name,[]).append(round(t,4))
for k in range(N):
    for j in jobs: run(j)
json.dump(res,open(sys.argv[3],"w"),indent=1)
for n in res:
    print(n)
    for k,v in res[n].items(): print("   %-45s %9.4f  (%.4f-%.4f)"%(k,statistics.median(v),min(v),max(v)))
