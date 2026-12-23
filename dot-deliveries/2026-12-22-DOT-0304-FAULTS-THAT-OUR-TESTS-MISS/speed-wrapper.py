"""Optional faster timeout wait; no changes to executable, argv, inputs, outputs or cap."""
import os,signal,subprocess,time
import runner
original_run=subprocess.run

def fast_run(args,*,input=None,stdout=None,stderr=None,timeout=None,check=False,**kwargs):
    if timeout!=runner.TIME or input is None or stdout==subprocess.PIPE or stderr==subprocess.PIPE:
        return original_run(args,input=input,stdout=stdout,stderr=stderr,timeout=timeout,check=check,**kwargs)
    # Exactly the same Popen arguments; use a blocking communicate and a per-child timer
    # rather than the standard library's PID wait polling. Kill only our own child on timeout.
    with subprocess.Popen(args,stdin=subprocess.PIPE,stdout=stdout,stderr=stderr,**kwargs) as p:
        old=signal.getsignal(signal.SIGALRM)
        def elapsed(signum,frame):raise subprocess.TimeoutExpired(args,timeout)
        signal.signal(signal.SIGALRM,elapsed);signal.setitimer(signal.ITIMER_REAL,timeout)
        try:
            status=p.communicate(input)
            result=subprocess.CompletedProcess(args,p.returncode,*status)
        except subprocess.TimeoutExpired:
            p.kill();p.wait();raise
        finally:
            signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
        if check:result.check_returncode()
        return result

def install():runner.subprocess.run=fast_run
def restore():runner.subprocess.run=original_run

if __name__=="__main__":
 import argparse,resource
 from pathlib import Path
 p=argparse.ArgumentParser();p.add_argument("mode",choices=["validate","campaign"])
 for n in ("prepared","base","prefix","delivery","work","lock"):p.add_argument("--"+n,type=Path,required=True)
 a=p.parse_args()
 for n in ("prepared","base","prefix","delivery","work","lock"):setattr(a,n,getattr(a,n).resolve())
 resource.setrlimit(resource.RLIMIT_AS,(runner.MEM,runner.MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(runner.CAP+1,runner.CAP+1))
 if a.mode=="campaign":
    install();runner.campaign(a)
 else:
    entries=runner.bank(a.prepared,a.delivery)
    base=runner.baseline(a,entries); results=[]
    def sig(x):return {k:v for k,v in x.items() if k!="wall"}
    for id,exe in [("base",a.base/"evaluator"),("M176",a.work/"variants/M176.exe"),("M177",a.work/"variants/M177.exe")]:
      old=[];fast=[]
      with runner.lock(a.lock):
        if id=="base":old=[base[x["id"],o] for x in entries for o in runner.OBS]
        else:
          restore();t=time.monotonic()
          old=[runner.stat_capture(exe,x["raw"],x["key"],o) for x in entries for o in runner.OBS]
        oldtime=sum(x["wall"] for x in old)
        install();t=time.monotonic()
        fast=[runner.stat_capture(exe,x["raw"],x["key"],o) for x in entries for o in runner.OBS]
        fasttime=time.monotonic()-t
        restore()
      diffs=[i for i,(a1,b1) in enumerate(zip(old,fast,strict=True)) if sig(a1)!=sig(b1)]
      results.append(dict(id=id,runs=len(old),original_total_child_wall=round(oldtime,4),fast_wall=round(fasttime,4),differences=diffs))
      print(results[-1],flush=True)
    runner.dump(a.work/"speed-validation.json",results)
    raise SystemExit(any(x["differences"] for x in results))
