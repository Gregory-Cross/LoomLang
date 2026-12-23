"""Run one own frozen start under shared flock, process and capture caps."""
import sys, pathlib, json, hashlib, subprocess,resource,fcntl,time,os
if len(sys.argv)!=5:raise SystemExit('native_read.py evaluator expected_sha256 start lock')
evalpath,expected,startpath,lockpath=map(pathlib.Path,sys.argv[1:])
actual=hashlib.sha256(evalpath.read_bytes()).hexdigest()
assert actual==str(expected),(actual,expected)
start=startpath.read_bytes();d=json.loads(start)
key=d['batch']+'/'+d['start']
suffix=startpath.stem
outpath=pathlib.Path(suffix+'-native.jsonl')
errpath=pathlib.Path(suffix+'-native.stderr')
LIMIT=128*1024*1024
def caps():
    resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824))
    resource.setrlimit(resource.RLIMIT_FSIZE,(LIMIT,LIMIT))
fd=open(lockpath,'a+b')
deadline=time.monotonic()+60
while True:
    try:fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB);break
    except BlockingIOError:
        if time.monotonic()>deadline:raise RuntimeError('lock wait timeout')
        time.sleep(.05)
try:
    with outpath.open('wb') as out,errpath.open('wb') as err:
        try:
            r=subprocess.run([str(evalpath),key,'ordinary','program-stdin',str(len(start))],input=start,stdout=out,stderr=err,timeout=4.8,preexec_fn=caps)
            status=r.returncode
        except subprocess.TimeoutExpired:status='timeout'
finally:
    fcntl.flock(fd,fcntl.LOCK_UN);fd.close()
raw=outpath.read_bytes();err=errpath.read_bytes()
result=dict(status=status,executable_sha256=actual,input_sha256=hashlib.sha256(start).hexdigest(),stdout_sha256=hashlib.sha256(raw).hexdigest(),stderr_sha256=hashlib.sha256(err).hexdigest(),bytes=len(raw),stderr_bytes=len(err))
if status==0 and not err and raw.endswith(b'\n'):
    records=[json.loads(line) for line in raw.splitlines()]
    projs=[r for r in records if r.get('kind')=='public-projection']
    events=[r for r in records if r.get('kind')=='private-event']
    result['projection_count']=len(projs);result['private_events']=len(events)
    if len(projs)==1 and records[-1]==projs[0]:
        result['projection']=projs[0].get('projection')
        paid=[e for e in events if 'commit' in e.get('terminal',{})]
        result['paid_events']=len(paid)
        # Source records can place the event debit at top level. Fall back to
        # commit event_debit only if the shape calls for this, never infer from row names.
        debits=[e.get('event_debit',e.get('terminal',{}).get('commit',{}).get('event_debit')) for e in paid]
        if all(type(x) is list and len(x)==2 and all(type(y) is int and y>=0 for y in x) for x in debits):
            result['summed_event_debit']=[sum(x[i] for x in debits) for i in range(2)]
        else:
            result['debit_shape_unresolved']=True
            if paid:result['last_paid_keys']=list(paid[-1].keys());result['last_commit']=paid[-1]['terminal']['commit']
else:result['incomplete']=True
print(json.dumps(result,ensure_ascii=False))
pathlib.Path(suffix+'-native-summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
