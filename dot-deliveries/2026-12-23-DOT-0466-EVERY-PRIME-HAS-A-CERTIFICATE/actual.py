"""Stream actual bound E4 reference runs; separately attempt pinned base native intake."""
import pathlib,os,sys,subprocess,resource,hashlib,json,time,tempfile,fcntl,threading
q=pathlib.Path(__file__).resolve().parent.parent
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
ev=q/'native-build/evaluator'
def stream(name,cap):
    raw=(q/'starts'/(name+'.json')).read_bytes();d=json.loads(raw)
    h=hashlib.sha256();nb=lines=0;tail=b'';t=time.monotonic();expired=False
    with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
        inp.write(raw);inp.seek(0)
        p=subprocess.Popen([str(ev),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],stdin=inp,stdout=subprocess.PIPE,stderr=err)
        def kill():
            nonlocal expired
            expired=True
            try:p.kill()
            except ProcessLookupError:pass
        timer=threading.Timer(cap,kill);timer.start()
        while True:
            b=p.stdout.read(65536)
            if not b:break
            h.update(b);nb+=len(b);lines+=b.count(b'\n');tail=(tail+b)[-4_000_000:]
        rc=p.wait();timer.cancel()
        err.seek(0);eb=err.read(8192)
    terminal=pre=last_event=None
    for line in tail.splitlines():
        try:z=json.loads(line)
        except ValueError:continue
        if z.get('kind')=='public-projection':terminal=z
        if z.get('kind')=='private-event':last_event={k:z.get(k) for k in ('committed_pair','committed_prefix_after','kind','site','outcome')}
        if z.get('kind')=='pre-entry':pre=z
    return dict(name=name,cap=cap,exit=rc,timed_out=expired,sha256=h.hexdigest(),bytes=nb,lines=lines,seconds=round(time.monotonic()-t,6),document_sha256=hashlib.sha256(raw).hexdigest(),
                terminal_status='PUBLIC_PROJECTION' if terminal else 'PRE_ENTRY' if pre else 'NO_TERMINAL',public_result=terminal['projection'].get('result') if terminal else None,observed_paid_totals=last_event.get('committed_pair') if last_event else None,observed_paid_event_count=last_event.get('committed_prefix_after') if last_event else None)
if __name__=='__main__':
    for x in sys.argv[1:]:
        name,cap=x.rsplit(':',1);cap=int(cap)
        with (q.parent/'loom-workshop-r5/build.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX)
            r=stream(name,cap)
            fcntl.flock(lock,fcntl.LOCK_UN)
        print(json.dumps(r,separators=(',',':')),flush=True)
