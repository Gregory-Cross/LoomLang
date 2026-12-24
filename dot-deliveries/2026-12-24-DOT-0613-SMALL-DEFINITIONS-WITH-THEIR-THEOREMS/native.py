import json,sys,tempfile,resource,fcntl,subprocess,signal,hashlib,time
from pathlib import Path
from drawer import install,intern,NAMES
def empty():
 return {'program':{'entry':'main','definitions':{}},'declarations':[],'pool':{},'builtin_pool':[]}
def program(k):
 d=empty();d,n=install(d,k)
 s={'s0':['call',n,['s1'] if k=='mask' else ['s1','s4']], 's1':['get','s2','s3'],'s2':['local','main.x'],'s3':['literal',intern(d['pool'],0)]}
 if k!='mask':s.update(s4=['get','s5','s6'],s5=['local','main.x'],s6=['literal',intern(d['pool'],1)])
 d['program']['definitions']['main']={'parameters':['x'],'root':'s0','sites':s}
 return d
def start(p,vs,profile='a4-pair'):
 p=json.loads(json.dumps(p));pool=p['pool']
 root=intern(pool,('tuple',*vs));n=p['program']['entry']
 return {**p,'batch':'drawer','start':'own','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':profile},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'admissions':{'input':root},'offered':['input'],'grant':{'W':10**8,'C':10**8},'selection':[n,'entry',1]}
def run(d,ev,lock):
 b=json.dumps(d,separators=(',',':')).encode();h=hashlib.sha256();size=lines=0;last=None;reason=None;paid=[0,0]
 def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
 with open(lock,'r') as lk,tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
  inp.write(b);inp.seek(0)
  def stop(*_):raise TimeoutError("lock wait cap")
  signal.signal(signal.SIGALRM,stop);signal.alarm(180)
  try:fcntl.flock(lk,fcntl.LOCK_EX)
  finally:signal.alarm(0)
  t=time.monotonic()
  p=subprocess.Popen(['timeout','--kill-after=2s','60',ev,d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
  while True:
   z=p.stdout.readline((8<<20)+1)
   if not z:break
   lines+=1;size+=len(z);h.update(z)
   if size>2<<30 or len(z)>8<<20:reason='stream cap';p.stdout.close();break
   last=json.loads(z,parse_int=lambda s:int(s) if len(s)<=100 else s)
   if last.get('kind')=='private-event':
    paid=[a+b for a,b in zip(paid,last.get('event_debit',[0,0]))]
  rc=p.wait();fcntl.flock(lk,fcntl.LOCK_UN)
  end=last.get('projection') if last and last.get('kind')=='public-projection' else None
  if rc:reason=reason or ('time cap' if rc in (124,137) else 'nonzero exit')
  if not end or end.get('stop') is not None:reason=reason or 'no complete answer'
  return dict(complete=reason is None,result=end.get('result') if end else None,paid=paid,reason=reason,exit=rc,lines=lines,bytes=size,sha256=h.hexdigest(),seconds=round(time.monotonic()-t,6),start_sha256=hashlib.sha256(b).hexdigest())
def want(k,a,b=None):
 if type(a)!=int or (k!='mask' and type(b)!=int) or (k in ('quotient','remainder') and b==0):return 'option.0(⟨⟩)'
 v={'eq':lambda:int(a==b),'lt':lambda:int(a<b),'le':lambda:int(a<=b),'min':lambda:min(a,b),'max':lambda:max(a,b),'mul':lambda:a*b,'quotient':lambda:a//b,'remainder':lambda:a%b,'bit':lambda:(a>>b)&1,'mask':lambda:(1<<a)-1}[k]()
 return f'option.1({v})'
def cases(k):
 if k=='mask':return [[0],[3],[32],[('tuple',)]]
 return [[0,0],[3,5],[5,3],[8,8],[1025,33],[('tuple',),3],[3,('tuple',)]]
if __name__=='__main__':
 for k in NAMES:
  p=program(k)
  for vs in cases(k):
   if len(sys.argv)>3 and k not in sys.argv[3:]:continue
   d=start(p,vs);r=run(d,*sys.argv[1:3]);print(json.dumps(dict(name=k,args=vs,expected=want(k,*vs),**r)),flush=True)
