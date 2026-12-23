import json,hashlib,pathlib,resource,subprocess,tempfile,time,fcntl
from panel import canonical,bits
ROOT=pathlib.Path('../../..');EXE=ROOT/'workshop-base356/build/evaluator';CAP=32*2**20+1
assert hashlib.sha256(EXE.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def lim():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def make(f,n):
 ds={};pool={'zero':0,'one':1,'empty':['tuple',[]]};s={};decl=[];W=10000000;C=10000000
 def put(k,a):assert k not in s;s[k]=a;return k
 def read(k,b='main.x'):return put(k,['local',b])
 def lit(k,k2):return put(k,['literal',k2])
 def fn(name,params,root=None,rules=None):
  nonlocal s
  ds[name]={'parameters':params,'sites':s};s={}
  if root is not None:ds[name]['root']=root
  else:ds[name]['rules']=rules
 def dag(depth):
  x='one'
  for j in range(depth):pool['tree'+str(j)]=['tuple',[x,x]];x='tree'+str(j)
  return x
 if f=='input-tree':
  x=dag(n);fn('main',['x'],read('r'));expected=[2,0];answer_chars=4*2**n-3
 elif f=='unmatched':
  x=dag(6);fn('main',['x'],put('r',['call','helper',[read('a'+str(i))for i in range(n)]]))
  rr=[{'patterns':[['con','option',0,[]]for _ in range(n)],'body':lit('r','one')}]
  fn('helper',['p'+str(i)for i in range(n)],rules=rr);expected=[n+2,0];answer_chars=None
 elif f=='fixed-loop':
  pool['count']=n;x='count'
  fn('main',['x'],put('r',['call','go',[read('a'),lit('b','one')]]))
  test=put('test',['prim','compare',[read('n0','go.n'),lit('z','zero')]])
  dec=put('dec',['prim','sub',[read('n1','go.n'),lit('one','one')]])
  tup=put('pair',['tuple',[read('v0','go.v'),read('v1','go.v')]])
  rec=put('rec',['call','go',[dec,tup]]);out=read('out','go.v')
  fn('go',['n','v'],put('branch',['case_of',test,'order',[[0,rec],[1,out],[2,rec]],None]))
  # Shared sites rec used twice in mutually exclusive branches; B08 may reject? use else if needed.
  W0=4;C0=0
  for j in range(n,-1,-1):
   a=bits(j);p=bits(2*(a+3));W0+=2+a+1+4+4*p+(2*a if a==1 else 0);C0+=2
   if j:W0+=2+a+1+a+4*p+2*(a+1)+7+1;C0+=bits(j-1)+3
   else:W0+=1
  expected=[W0,C0];answer_chars=4*2**n-3
 elif f=='nested-cut':
  x='one';W=1
  root=read('seed')
  for j in range(n):root=put('case'+str(j),['case_of',root,'option',[[0,lit('a'+str(j),'one')],[1,lit('b'+str(j),'zero')]],None])
  fn('main',['x'],root);expected=[1,0];answer_chars=None
 elif f=='context-name':
  x='one';decl=[['x'*n,1]];root=read('return')
  for j in range(16):root=put('let'+str(j),['let',read('r'+str(j)),root])
  fn('main',['x'],root);expected=[18,0];answer_chars=1
 else:raise ValueError(f)
 d={'batch':'DOT0401','start':f+'-'+str(n),'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','scope':'serial-root','schedule':'no-external-interruption'},'pool':pool,'admissions':{'input':x},'offered':['input'],'grant':{'W':W,'C':C},'declarations':decl,'program':{'entry':'main','definitions':ds},'selection':['main','entry',1],'builtin_pool':[]}
 return d,expected,answer_chars
def capture(d,pred,chars):
 b=canonical(d)
 with tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e,(ROOT/'loom-workshop-r5/build.lock').open('rb')as lock:
  fcntl.flock(lock,fcntl.LOCK_EX);t=time.monotonic();rc=None;fault=None
  try:rc=subprocess.run([str(EXE.resolve()),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=lim,timeout=5).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  wall=time.monotonic()-t;e.seek(0);err=e.read();o.seek(0);h=hashlib.sha256();n=0;W=C=E=0;proj=None;last=None;parse=None
  for l in o:
   n+=len(l);h.update(l)
   if parse:continue
   try:a=json.loads(l);last=a['kind']
   except ValueError:parse='truncated';continue
   if last=='private-event':W+=a['event_debit'][0];C+=a['event_debit'][1];E+=1
   elif last=='public-projection':proj=a['projection']
  if n>=CAP:fault='stream-cap'
 z=dict(start=d['start'],input_bytes=len(b),input_sha256=hashlib.sha256(b).hexdigest(),expected=pred,expected_chars=chars,exit=rc,fault=fault,parse=parse,wall=round(wall,6),bytes=n,sha256=h.hexdigest(),stderr=err[:400].decode(errors='replace'),paid=[W,C],events=E,last=last,projection=proj is not None)
 if proj is not None:
  result=proj.get('result');z.update(result_chars=len(str(result)),result_sha256=hashlib.sha256(str(result).encode()).hexdigest(),stop=proj.get('stop'),projection_keys=list(proj))
 z['match']=bool(rc==0 and not err and not parse and not fault and proj is not None and [W,C]==pred and (chars is None or z['result_chars']==chars))
 return z
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 for f,ns in [('input-tree',[1,4,8,12,15,16]),('unmatched',[1,8,32]),('fixed-loop',[4,8,12]),('nested-cut',[16,64,400]),('context-name',[100,10000])]:
  for n in ns:
   print(json.dumps(capture(*make(f,n)),ensure_ascii=False),flush=True)
