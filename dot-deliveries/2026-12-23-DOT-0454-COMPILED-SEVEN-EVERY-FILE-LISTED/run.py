"""0450 streaming actual equivalence harness. Only execute after authorization and sealed source stage."""
import os, sys, resource, subprocess, hashlib, json, pathlib, tempfile, threading, time
Q=pathlib.Path(__file__).resolve().parent.parent
D=Q/'inputs/dot-deliveries'
a=next(D.glob('*0435*'))
b=next(D.glob('*0444*'))
PEER=Q/'tools'
source=Q/'source'
ev=Q/'native-build/evaluator'
work=Q/'native-objects'
os.environ.update(LOOM_TREE=str(source),LOOM_WORK=str(work),LOOM_EVALUATOR=str(ev))
sys.path.insert(0,str(PEER))
import both
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
sys.dont_write_bytecode=True
work.mkdir(exist_ok=True)
def sha(x):return hashlib.sha256(x).hexdigest()
def run(args,raw,cap,env=None,fds=()):
    t=time.monotonic(); expired=False; count=lines=0; last=b''; tail=b''; h=hashlib.sha256()
    with tempfile.TemporaryFile() as err, tempfile.TemporaryFile() as inp:
        inp.write(raw);inp.seek(0)
        child=subprocess.Popen(args,stdin=inp,stdout=subprocess.PIPE,stderr=err,env=env,pass_fds=fds)
        def kill():
            nonlocal expired
            expired=True
            try:child.kill()
            except ProcessLookupError:pass
        timer=threading.Timer(cap,kill);timer.start()
        while True:
            data=child.stdout.read(65536)
            if not data:break
            count+=len(data);h.update(data);lines+=data.count(b'\n')
            # Capture last complete record up to cap, stream whole answer regardless.
            tail+=data
            if len(tail)>2_000_000:
                tail=tail[-2_000_000:]
        _,status,usage=os.wait4(child.pid,0)
        child.returncode=os.waitstatus_to_exitcode(status);timer.cancel()
        err.seek(0);er=err.read(8192)
    try:last=json.loads(tail.splitlines()[-1])
    except (IndexError,ValueError):last=None
    terminal=bool(isinstance(last,dict) and last.get('kind')=='public-projection')
    return dict(exit=child.returncode,sha256=h.hexdigest(),bytes=count,lines=lines,terminal=terminal,
                elapsed=time.monotonic()-t,rss_kib=usage.ru_maxrss,cpu_user=usage.ru_utime,cpu_sys=usage.ru_stime,
                timed_out=expired,stderr=er.decode(errors='replace')[:500])
def compiled(image,doc,cap,observer):
    offer=both.a1_emit.prepare(both.a1_emit.written(doc),observer)[1]
    rr,rw=os.pipe();lr,lw=os.pipe()
    env={'PATH':'/usr/bin','LOOM_M1_READY':str(rw),'LOOM_M2_LIVE':str(lw),'LOOM_M2_CHALLENGE':'0'*32}
    try:
        res=run([str(image)],offer,cap,env,(rw,lw))
        os.close(rw);rw=None;os.close(lw);lw=None
        live=os.read(lr,8192)
        try: ld=json.loads(live)
        except ValueError:ld=None
        res['live']=ld
        res['live_closed']=bool(ld and ld.get('evidence')=='ok' and ld.get('blocks_allocated')==ld.get('blocks_freed') and ld.get('final_acquired')==ld.get('final_released'))
        return res
    finally:
        for f in (rr,rw,lr,lw):
            if f is not None:os.close(f)
def model_rows(directory,names):
    rows=[]
    for n in names:rows.extend(json.loads(l) for l in (directory/n).read_text().splitlines())
    return rows
cases=[]
for m in model_rows(a,['RESULTS.jsonl','SUPPLEMENT.jsonl']):
    if m.get('profile')!='a4-pair':continue
    p=a/'starts'/(m['name']+'-a4-pair.json')
    if p.exists():cases.append((m['name'],p,m))
for m in model_rows(b,['RESULTS.jsonl']):
    name=m['kind']+str(m['digits'])
    p=b/'starts'/(name+'.json')
    if p.exists():cases.append((name,p,m))
cases.sort(key=lambda it:(it[2].get('events',10**12),it[0]))
# fixed controls may be selected for independent replay only after actual initial rows
wanted=set(os.environ.get('LOOM_CASES','').split(','))- {''}
if wanted:cases=[c for c in cases if c[0] in wanted]
reps=int(os.environ.get('LOOM_REPS','3')); budget=int(os.environ.get('LOOM_PANEL_SECONDS','600'))
observer=os.environ.get('LOOM_OBSERVER','ordinary')
st=time.monotonic()
for name,p,m in cases:
    if time.monotonic()-st>=budget:
        print(json.dumps(dict(name=name,status='NOT_RUN aggregate bound')),flush=True);continue
    raw=p.read_bytes();doc=json.loads(raw)
    assert sha(raw)==m['start_sha256'],name
    key=doc['batch']+'/'+doc['start']
    # peer build helper preserves exact generated C; timeout of whole panel independently enforced externally
    before=time.monotonic()
    try:image=both.image(doc,'production')
    except ValueError as ex:
        print(json.dumps(dict(name=name,status='COMPILER_REFUSAL',words=str(ex)[:400],build_seconds=time.monotonic()-before)),flush=True);continue
    except Exception as ex:
        print(json.dumps(dict(name=name,status='BUILD_ERROR',words=str(ex)[:400],build_seconds=time.monotonic()-before)),flush=True);continue
    build_elapsed=time.monotonic()-before
    for rep in range(reps):
        remaining=budget-(time.monotonic()-st)
        if remaining<=0:break
        cap=min(600,max(.1,remaining/2))
        ref=run([str(ev),key,observer,'program-stdin',str(len(raw))],raw,cap)
        got=compiled(image,doc,cap,observer)
        equal=(not ref['timed_out'] and not got['timed_out'] and ref['exit']==got['exit']==0 and ref['terminal'] and got['terminal'] and got['live_closed'] and ref['bytes']==got['bytes'] and ref['sha256']==got['sha256'])
        print(json.dumps(dict(name=name,rep=rep+1,observer=observer,input_sha256=sha(raw),image_sha256=sha(image.read_bytes()),build_seconds=build_elapsed,ref=ref,compiled=got,exact_complete_match=equal),ensure_ascii=False),flush=True)
