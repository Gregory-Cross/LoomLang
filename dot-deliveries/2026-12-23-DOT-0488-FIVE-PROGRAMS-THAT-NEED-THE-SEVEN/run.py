import pathlib,hashlib,json,subprocess,resource,fcntl,time,collections,threading,os
from oracle import check
D=pathlib.Path(__file__).parent;Q=D.parent
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def run(f,o):
 b=f.read_bytes();d=json.loads(b);answer=None;h=hashlib.sha256();n=nl=0;tot=collections.defaultdict(lambda:[0,0,0]);err=[];settled=None;sites=collections.defaultdict(lambda:[0,0,0])
 def read():
  nonlocal n,nl,answer,settled
  for line in p.stdout:
   h.update(line);n+=len(line);nl+=1;x=json.loads(line)
   if x.get('phase')=='Commit' and 'committed_pair' in x:
    u=tot[x['event']];w,c=x['event_debit'];u[0]+=w;u[1]+=c;u[2]+=1;settled=x['settled'];v=sites[x['site']];v[0]+=w;v[1]+=c;v[2]+=1
   if x.get('kind')=='public-projection':answer=x['projection'].get('result')
 def errors():
  for line in p.stderr:err.append(line)
 start=time.monotonic();p=subprocess.Popen([str(Q/'build/evaluator'),d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 t=threading.Thread(target=read);t.start();z=threading.Thread(target=errors);z.start()
 p.stdin.write(b);p.stdin.close()
 timed=False
 try:p.wait(timeout=30)
 except subprocess.TimeoutExpired:timed=True;p.kill();p.wait()
 t.join();z.join()
 expected=check(f.parent.name,json.loads((f.parent/(f.stem+'-data.json')).read_text()))
 exp='truth.'+str(int(expected))+'(⟨⟩)'
 sums=[sum(v[i] for v in tot.values()) for i in range(2)]
 if settled:assert sums==[d['grant']['W']-settled[0],d['grant']['C']-settled[1]]
 return dict(program=f.parent.name,case=f.stem,observer=o,input_sha256=hashlib.sha256(b).hexdigest(),sha256=h.hexdigest(),bytes=n,lines=nl,exit=p.returncode,timeout=timed,result=answer,expected=exp,match=(answer==exp and p.returncode==0 and not timed),seconds=round(time.monotonic()-start,4),charges=tot,site_charges=sites,total=sums,stderr_bytes=sum(map(len,err)),stderr_sha256=hashlib.sha256(b''.join(err)).hexdigest())
with open(Q.parent/'loom-workshop-r5/build.lock','a+') as lock:
 for f in sorted(D.glob('*/*-data.json')):
  case=f.name.removesuffix('-data.json')
  for o in ('ordinary','linked-exact'):
   fcntl.flock(lock,fcntl.LOCK_EX)
   try:r=run(f.with_name(case+'.json'),o)
   finally:fcntl.flock(lock,fcntl.LOCK_UN)
   print(json.dumps(r,ensure_ascii=False),flush=True)
