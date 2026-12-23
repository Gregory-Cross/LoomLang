"""Reviewer's own build of the reference evaluator on Linux; reproduces every bound suite digest."""
import sys,os,subprocess,hashlib,concurrent.futures as cf
from pathlib import Path
sys.dont_write_bytecode=True
repo,opt,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
sys.path.insert(0,str(repo/'reference/ocaml'))
import run
out.mkdir(parents=True)
locks=run.lock_entries(run.SOURCE_LOCK+run.SWITCH_LOCKS["regular"],18)
names=run.stage_sources(out,False,locks)
print(len(names),"staged")
files=[n for m in run.MODULES for n in ([m+".mli"] if m in run.INTERFACES else [])+[m+".ml"]]
subprocess.run([opt,"-c",*files],cwd=out,check=True)
subprocess.run([opt,"-o","evaluator",*[m+".cmx" for m in run.MODULES]],cwd=out,check=True)
ev=str(out.resolve()/'evaluator')
print("sha256",hashlib.sha256(open(ev,'rb').read()).hexdigest())
def go(a):
    p=subprocess.run([ev,*a],capture_output=True,stdin=subprocess.DEVNULL)
    if p.returncode or p.stderr: raise SystemExit(f"exit {p.returncode} {p.stderr[:200]} {a[:2]}")
    return p.stdout
bad=0
with cf.ThreadPoolExecutor(os.cpu_count()) as ex:
    for s,(starts,count) in run.SUITES.items():
        plan=[(n,o,*r) for n,obs,*r in starts({}) for o in obs]
        b=b"".join(ex.map(go,plan)); want=run.REFERENCE_RECORDS[s][None]
        ok=len(plan)==count and (len(b),hashlib.sha256(b).hexdigest())==want
        bad+=not ok; print(s,len(plan),len(b),"SAME" if ok else "DIFFERENT")
sys.exit(bool(bad))
