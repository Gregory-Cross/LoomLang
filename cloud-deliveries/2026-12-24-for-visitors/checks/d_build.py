"""build.py FOLDER: compile its Lean files from nothing, in dependency order, three at a time, against later/E4-shelf."""
import sys,re,subprocess,os,pathlib,time,concurrent.futures as cf
S=pathlib.Path(__file__).resolve().parents[1]; F=pathlib.Path(sys.argv[1]).resolve(); L=S/"later/reference/lean"
for o in F.glob("*.olean"): o.unlink()
env={**os.environ,"LEAN_PATH":":".join([str(F)]+[str(L/d/".lake/build/lib/lean") for d in ("E3","E3-shelf","E4","E4-shelf")]),"LEAN_NUM_THREADS":"1"}
lean=S/"lean/lean-4.34.0-linux/bin/lean"
deps={f.stem:[i for i in re.findall(r"^import (\S+)",f.read_text(),re.M) if (F/(i+".lean")).exists()] for f in F.glob("*.lean")}
done,run={}, {}; bad=False
def one(n):
    t=time.time(); p=subprocess.run([lean,"-j1","-s65536","-o",F/(n+".olean"),F/(n+".lean")],cwd=F,env=env,capture_output=True,text=True); return p.returncode,p.stdout+p.stderr,time.time()-t
with cf.ThreadPoolExecutor(3) as ex:
    while len(done)<len(deps) and not bad:
        for n in deps:
            if n not in done and n not in run and all(d in done for d in deps[n]): run[n]=ex.submit(one,n)
        cf.wait(run.values(),return_when=cf.FIRST_COMPLETED)
        for n in [n for n,f in run.items() if f.done()]:
            c,out,t=run.pop(n).result(); done[n]=c; bad|=bool(c); print(n,"exit",c,f"{t:.1f}s",("\n"+out[:1500]) if c or "sorry" in out else "",flush=True)
            if n in ("ColourAllowance639","SignedCalls644"): print(out)
