"""Build Lean modules from source in a new empty folder, in parallel by dependency.
usage: build.py LEAN SRC ORDER WORK [stop-after-failure=1]
Order is taken from the `import` lines themselves; ORDER only names the files."""
import sys,os,re,subprocess,time,shutil,hashlib
from concurrent.futures import ThreadPoolExecutor,wait,FIRST_COMPLETED
lean,src,order,work=map(os.path.abspath,sys.argv[1:5])
assert not os.path.exists(work); os.makedirs(work)
files=[l.strip() for l in open(order) if l.strip()]
names=[os.path.basename(f)[:-5] for f in files]
assert len(set(names))==len(names),"duplicate module name"
flat=work+"/src"; out=work+"/olean"; os.mkdir(flat); os.mkdir(out)
deps={}
for f,n in zip(files,names):
    shutil.copyfile(os.path.join(src,f),f"{flat}/{n}.lean")
    t=open(f"{flat}/{n}.lean").read()
    deps[n]=[m for l in t.splitlines() if l.startswith("import ") for m in l.split()[1:]]
ext={d for ds in deps.values() for d in ds}-set(names)
print("modules",len(names),"outside imports",sorted(ext))
def run(n):
    t=time.time()
    r=subprocess.run(["bash","-c",'ulimit -v 4000000; exec timeout 120 "$@"',"_",lean,"-j1","-DwarningAsError=false","-o",f"{out}/{n}.olean",f"{flat}/{n}.lean"],
      cwd=flat,env={"PATH":"/usr/bin:/bin","LEAN_PATH":out},capture_output=True,text=True)
    return n,r.returncode,time.time()-t,(r.stdout+r.stderr).strip()
done=set();started=set();fail=[];tot=0;t0=time.time();warn=0
log=open(work+"/log.txt","w")
with ThreadPoolExecutor(3) as ex:
    fut=set()
    while True:
        if not fail:
            for n in names:
                if n not in started and all(d in done or d in ext for d in deps[n]):
                    started.add(n); fut.add(ex.submit(run,n))
        if not fut: break
        d,fut=wait(fut,return_when=FIRST_COMPLETED)
        for f in d:
            n,c,t,o=f.result(); tot+=t
            log.write(f"{n} exit {c} {t:.2f}s\n{o}\n"); warn+= "warning" in o
            if c==0: done.add(n)
            else: fail.append(n); print("FAIL",n,c,o[:400])
            if "axioms" in o: print(n,":",o)
print("built",len(done),"failed",len(fail),"not started",len(names)-len(started),"with warnings",warn,f"wall {time.time()-t0:.0f}s cpu-sum {tot:.0f}s")
sys.exit(bool(fail) or len(done)!=len(names))
