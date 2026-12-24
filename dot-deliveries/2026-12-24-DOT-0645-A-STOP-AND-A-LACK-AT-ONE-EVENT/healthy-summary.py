# Healthy public-output summary only. No raw records retained, no implementation changes.
import pathlib,resource,subprocess,json,sys,fcntl,time,signal,threading,hashlib
D=pathlib.Path(__file__).parent
exe=pathlib.Path(sys.argv[1]); lock=pathlib.Path(sys.argv[2]); target=pathlib.Path(sys.argv[3])
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
records=json.loads((D/'HEALTHY-FORECASTS.json').read_text())
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(r):
 d=r['document']; raw=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
 expired=[]; ending=None; paid=[0,0]; total=0; limit=None
 p=subprocess.Popen([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,preexec_fn=cap)
 def stop():
  expired.append(True)
  try:p.kill()
  except ProcessLookupError:pass
 timer=threading.Timer(15,stop);timer.start()
 try:
  p.stdin.write(raw);p.stdin.close()
  while True:
   line=p.stdout.readline((8<<20)+1)
   if not line:break
   total+=len(line)
   if total>8<<20 or not line.endswith(b'\n'):
    limit='record cap or incomplete';p.kill();break
   try:q=json.loads(line)
   except ValueError:limit='malformed summary stream';p.kill();break
   if 'committed_pair' in q:paid=q['committed_pair']
   if q.get('kind')=='public-projection':
    e=q['projection']
    if 'result' in e:ending={'result':e['result']}
    elif 'failure' in e:ending={'failure':True}
    elif 'stop' in e:ending={'stop':e['stop']}
  rc=p.wait(timeout=3)
 finally:
  timer.cancel()
  if p.poll() is None:p.kill();p.wait()
  p.stdout.close()
 complete=rc==0 and ending is not None and limit is None and not expired
 return {'start':d['start'],'complete':complete,'exit':rc,'limit':limit or ('timeout' if expired else None),
         'observed':{'ending':ending,'paid':paid} if complete else None,'match':complete and {'ending':ending,'paid':paid}==r['expected']}
def timeout(*args):raise TimeoutError('shared slot wait reached')
signal.signal(signal.SIGALRM,timeout)
with open(lock,'a+b') as f:
 signal.alarm(180)
 try:fcntl.flock(f,fcntl.LOCK_EX)
 finally:signal.alarm(0)
 with target.open('w') as out:
  for r in records:
   q=run(r);out.write(json.dumps(q,ensure_ascii=False)+'\n');out.flush()
   if not q['complete']:print('Incomplete',r['document']['start'],file=sys.stderr)
 print(len(records),'ordinary summaries')
