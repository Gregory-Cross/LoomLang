"""Run exact hash-bound funded certificates, stream all stdout, bounded one process at a time."""
import json,hashlib,pathlib,subprocess,time,sys,resource,tempfile,collections,fcntl,threading,os,signal
exe=pathlib.Path(sys.argv[1]).resolve(); D=pathlib.Path(sys.argv[2]); out=pathlib.Path(sys.argv[3]); lock=pathlib.Path(sys.argv[4])
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='0eecc881f264794738ca3839abd544d812991d2c64ffaee5455f4b093035fcbb'
expect=[x for f in ('RESULTS.jsonl','SUPPLEMENT.jsonl') for x in map(json.loads,(D/f).open()) if x['profile']=='a4-pair']
# Small controls first; larger proof candidates follow ascending event count.
expect.sort(key=lambda x:x['events'])
journal=out/'CERTS.jsonl'; completed={json.loads(l)['name'] for l in journal.open()} if journal.exists() else set()
begin=time.monotonic()
for want in expect:
 name=want['name']
 if name in completed: continue
 if time.monotonic()-begin>=600:break
 p=D/'starts'/(name+'-a4-pair.json'); raw=p.read_bytes(); doc=json.loads(raw)
 assert hashlib.sha256(raw).hexdigest()==want['start_sha256']
 with lock.open('a+b') as L:
  fcntl.flock(L,fcntl.LOCK_EX)
  t=time.monotonic();h=hashlib.sha256();nb=lines=W=C=E=nonjson=0;first=[];last=collections.deque(maxlen=10); result=pre=None; terminal=False;timed=[False]
  with tempfile.TemporaryFile()as e:
   proc=subprocess.Popen([str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=e)
   def abort():
    timed[0]=True
    try:proc.kill()
    except ProcessLookupError:pass
   timer=threading.Timer(min(250, max(1,600-(time.monotonic()-begin))),abort);timer.start()
   try: proc.stdin.write(raw);proc.stdin.close()
   except BrokenPipeError:pass
   for line in proc.stdout:
    h.update(line);nb+=len(line);lines+=1
    if len(first)<10:first.append(line)
    last.append(line)
    try:r=json.loads(line)
    except ValueError:nonjson+=1;continue
    if r.get('kind')=='private-event':W,C=r.get('committed_pair',[W,C]);E=r.get('committed_prefix_after',E)
    if r.get('kind')=='pre-entry':pre=r.get('report')
    if r.get('kind')=='public-projection':result=r.get('projection',{}).get('result');terminal=True
   pid,status,usage=os.wait4(proc.pid,0);proc.returncode=rc=os.waitstatus_to_exitcode(status)
   timer.cancel();e.seek(0);err=e.read()
  row=dict(name=name,exit=rc,result=result,W=W,C=C,E=E,bytes=nb,lines=lines,record_sha256=h.hexdigest(),seconds=round(time.monotonic()-t,6),peak_rss_kib=usage.ru_maxrss,user_cpu=usage.ru_utime,sys_cpu=usage.ru_stime, stderr_sha256=hashlib.sha256(err).hexdigest(),stderr_bytes=len(err),stderr_head=err[:200].decode('utf8','backslashreplace'),pre=pre,nonjson=nonjson,terminal=terminal,timeout=timed[0],model_result=want['result'],model_W=want['W'],model_C=want['C'],model_E=want['events'], match=(rc==0 and terminal and pre is None and not err and not nonjson and (result,W,C,E)==(want['result'],want['W'],want['C'],want['events'])))
  # First/last ten lines (bounded for tiny output, at most 20 exact lines).
  for label,ls in [('first',first),('last',last)]:
   b=b''.join(ls);(out/'samples'/f'{name}-{label}.jsonl').write_bytes(b)
  with journal.open('a') as jf:jf.write(json.dumps(row,ensure_ascii=False)+'\n');jf.flush();os.fsync(jf.fileno())
  print(json.dumps(row,ensure_ascii=False),flush=True)
