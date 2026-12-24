"""Regenerate original cloud pair inputs and run with the reference evaluator only."""
import sys, pathlib, os, types, json, hashlib, subprocess, threading, time, fcntl, resource, re
Q=pathlib.Path(__file__).resolve().parent.parent
C=Q/'inputs/cloud-deliveries/2026-12-23-long-runs/tools'
sys.path.insert(0,str(C)); import long_programs as G
sys.modules['rig']=types.ModuleType('rig') # rig imports unbound lab; deliberately no use of rig
LOCK=Q.parent/'loom-workshop-r5/build.lock'
def pairs(n, graph):
    src=(C/'rules.py').read_text()
    if (n,graph)!=(1000,30):
        changes={'N = 1000':f'N = {n}', 'Q.make("edges", 30)':f'Q.make("edges", {graph})',
                 '"edges-30-1"':f'"edges-{graph}-1"', 'range(30)':f'range({graph})','[0] * 30':f'[0] * {graph}'}
        for old,new in changes.items():
            assert old in src,old
            src=src.replace(old,new)
    ns={'__name__':'generate_only'}
    exec(compile(src,'bound rules.py with size-only substitutions','exec'),ns)
    return ns['PAIRS']
def run(j,expect,observer='ordinary'):
    raw=G.raw(j);return runraw(raw,expect,observer)
def runraw(raw,expect,observer='ordinary'):
    j=json.loads(raw);argv=[str(Q/'build/evaluator'),j['batch']+'/'+j['start'],observer,'program-stdin',str(len(raw))]
    h=hashlib.sha256();n=lines=0;paid=None;projection=None;events=0;limit='';error=None
    resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
    with open(LOCK,'a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        t=time.monotonic();p=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd='/',env={})
        def timeout():
            nonlocal limit
            limit='time';p.kill()
        timer=threading.Timer(45,timeout);timer.start()
        err={}
        def drain():
            b=p.stderr.read();err.update(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
        thread=threading.Thread(target=drain,daemon=True);thread.start()
        def feed():
            try:p.stdin.write(raw);p.stdin.close()
            except BrokenPipeError:pass
        feeder=threading.Thread(target=feed,daemon=True);feeder.start()
        try:
            while b:=p.stdout.readline(16*1024*1024+1):
                h.update(b);n+=len(b);lines+=1
                if len(b)>16*1024*1024:limit='line';p.kill();break
                if b'"committed_pair"' in b and b'"kind":"private-event"' in b:
                    k=re.search(rb'"committed_pair"\s*:\s*(\[[0-9, ]+\])',b)
                    if k:paid=json.loads(k[1]);events+=1
                # tolerate whitespace around "kind"
                if b'public-projection' in b:
                    r=json.loads(b)
                    if r.get('kind')=='public-projection':projection=r.get('projection')
        except (ValueError,MemoryError) as e:
            error=type(e).__name__;p.kill()
        finally:
            code=p.wait();thread.join(2);feeder.join(2);timer.cancel()
            fcntl.flock(lock,fcntl.LOCK_UN)
    # publish only public projection result, no raw records
    result=projection.get('result') if isinstance(projection,dict) else None
    # both numbers and public canonical result values expected
    correct=result==expect or (expect=='truth.1(⟨⟩)' and isinstance(result,str) and result.startswith('truth.1('))
    if expect is None:correct=(code==0 and result is not None)
    reason=None
    if isinstance(projection,dict) and result is None:
        # public projection is a public observation; only keys indicating diagnostic matter.
        reason={k:v for k,v in projection.items() if k in ('stop','diagnostic','reason','refused','code','status') and isinstance(v,(str,int,bool))}
    return dict(exit=code,stderr=err,lines=lines,bytes=n,sha256=h.hexdigest(),start_bytes=len(raw),start_sha256=hashlib.sha256(raw).hexdigest(),paid=paid,result=result,reason=reason,expected=expect,correct=correct and code==0 and not limit,seconds=round(time.monotonic()-t,4),limit=limit,error=error)
def main():
    for n,g in [(int(sys.argv[1]),int(sys.argv[2]))]:
        for name,two in pairs(n,g).items():
            for arm,j in enumerate(two):
                r=run(j,'truth.1(⟨⟩)')
                print(json.dumps(dict(size=n,graph=g,rule=name,arm=arm,**r),ensure_ascii=False),flush=True)
if __name__=='__main__': main()
