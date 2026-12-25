"""Healthy fixed positive Pell examples, exact E4 source and ordinary transport.
No private output line is kept or displayed; only public result and aggregate bill.
"""
import hashlib,importlib.util,json,os,sys,pathlib,fcntl,resource,subprocess,time,threading,tempfile,signal
D=pathlib.Path(__file__).resolve().parent
E,T,A,L=map(pathlib.Path,sys.argv[1:5])
assert hashlib.sha256(A.read_bytes()).hexdigest()=='ba6a3905d9f26f7f53649ab72b65f02a9290c4e62701493ae53797027b031599'
assert hashlib.sha256(T.read_bytes()).hexdigest()=='da406d607507a13d4b9e64f1aa8c6893639bc994e7dbc2513553a175229b6565'
assert hashlib.sha256(E.read_bytes()).hexdigest()=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
spec=importlib.util.spec_from_file_location('shelf',A);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
t=json.loads(T.read_bytes());data=json.loads((D/'MODEL-RESULTS.json').read_bytes());frozen=[];starts=[]
for r in data:
 d,x,y,mode,a0,period=r['input']; assert mode==0
 x={'data':{'question':{'d':d,'claim':'plus','x':x,'y':y},'evidence':{'a0':a0,'period':period}},'grant':dict(zip(['W','C'],r['local_conditional_budget']))}
 doc,b,claim=m.make_start(t,'pell',x,profile='a4-pair');assert claim==r['result']; frozen.append({'d':d,'input':x,'start_sha256':hashlib.sha256(b).hexdigest(),'expected_result':claim,'expected_paid':r['model_paid']}); starts.append((doc,b,claim))
(D/'RUN-FREEZE.json').write_text(json.dumps(frozen,indent=2)+'\n')
print('frozen',len(starts),hashlib.sha256((D/'RUN-FREEZE.json').read_bytes()).hexdigest(),flush=True)
seen={r['d'] for r in map(json.loads,(D/'OBSERVATIONS.jsonl').read_text().splitlines())} if (D/'OBSERVATIONS.jsonl').exists() else set()
remaining=[(r,start) for r,start in zip(frozen,starts) if r['d'] not in seen]
for at in range(0,len(remaining),8):
 with open(L,'a+b') as lock:
  def alarm(s,f):raise TimeoutError('shared lock timeout')
  signal.signal(signal.SIGALRM,alarm);signal.alarm(180)
  try:fcntl.flock(lock,fcntl.LOCK_EX)
  finally:signal.alarm(0)
  for r,(doc,b,claim) in remaining[at:at+8]:
   assert hashlib.sha256(E.read_bytes()).hexdigest()=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
   with tempfile.TemporaryFile() as inp:
    inp.write(b);inp.seek(0);s=time.monotonic();p=subprocess.Popen([str(E),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=m.linux_limit)
    count=[0,0];bytes_out=0;lines=0;dig=hashlib.sha256();end=None;caps=[];errors=[];err_bytes=0;err_dig=hashlib.sha256()
    def drain():
     global bytes_out,lines,end
     try:
      for ln in p.stdout:
       bytes_out+=len(ln);lines+=1;dig.update(ln)
       if bytes_out>m.MAX_STDOUT:caps.append('stdout-cap');p.kill();break
       a=json.loads(ln)
       if a.get('kind')=='private-event':
        for j,v in enumerate(a['event_debit']):count[j]+=v
       elif a.get('kind')=='public-projection':
        assert end is None;end=a['projection'].get('result')
     except Exception:errors.append('read-or-parse');p.kill()
    def errdrain():
     global err_bytes
     for chunk in iter(lambda:p.stderr.read(65536),b''):
      err_bytes+=len(chunk);err_dig.update(chunk)
      if err_bytes>m.MAX_STDERR:caps.append('stderr-cap');p.kill();break
    th=[threading.Thread(target=drain),threading.Thread(target=errdrain)]
    for h in th:h.start()
    try:p.wait(timeout=m.TIME)
    except subprocess.TimeoutExpired:caps.append('timeout');p.kill();p.wait()
    for h in th:h.join()
    z={'d':r['d'],'grant':r['input']['grant'],'result':end,'paid':count,'match':end==claim and count==r['expected_paid'] and p.returncode==0 and not caps and not errors,'exit':p.returncode,'caps':caps,'errors':errors,'bytes':bytes_out,'lines':lines,'sha256':dig.hexdigest(),'stderr_bytes':err_bytes,'stderr_sha256':err_dig.hexdigest(),'seconds':round(time.monotonic()-s,3)}
    with (D/'OBSERVATIONS.jsonl').open('a') as f:f.write(json.dumps(z,separators=(',',':'))+'\n')
    print(z,flush=True)
