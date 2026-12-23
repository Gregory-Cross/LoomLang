"""Independent E3 full-funded graph value + W/C/E model and bounded Linux runner for author rework. No hidden solver."""
from dataclasses import dataclass
from pathlib import Path
import sys,json,hashlib,copy,time,signal,resource,fcntl,tempfile,subprocess,collections,base64,gzip,lzma,io,re
P=Path(__file__).resolve().parent;R=P.parent.parent;BASE='ab2a48840235c68c2751e0c099da7fda45f4dedf';EH='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad';BIN=R/'workshop-base356/build/evaluator';LOCK=R/'loom-workshop-r5/build.lock';DESK=R/'queue-check.lock'
MEM=1<<30;CAP=128<<20;TIME=4.8
sys.setrecursionlimit(10000)
sha=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:(json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
@dataclass(frozen=True)
class Case:
 ch:str;j:int;v:object
NONE=Case('option',0,());TRUE=Case('truth',1,());FALSE=Case('truth',0,())
nat=lambda x:type(x)is int and x>=0
bits=lambda x:max(1,x.bit_length())
h=lambda x:bits(x) if nat(x) else 1
def show(x):
 if type(x)is int:return x
 if isinstance(x,Case):return f'{x.ch}.{x.j}({show(x.v)})'
 if type(x)is tuple:return '⟨'+','.join(str(show(v))for v in x)+'⟩'
 return str(x)
def decode_packed(x):
 if type(x)is int:return x
 if type(x)is dict:
  a=x['case'];return Case(a[0],a[1],decode_packed(a[2]))
 if type(x)is list:
  if x and x[0]=='case':return Case(x[1],x[2],decode_packed(x[3]))
  if x and x[0]=='tuple':return tuple(map(decode_packed,x[1:]))
  return tuple(map(decode_packed,x))
 raise ValueError(x)
def poolvalue(pool,k,seen):
 if k in seen:return seen[k]
 x=pool[k]
 if nat(x):v=x
 elif x[0]=='natural':v=int(x[2][::-1],2)
 elif x[0]=='case':v=Case(x[1],x[3],poolvalue(pool,x[4],seen))
 else:v=tuple(poolvalue(pool,z,seen)for z in x[1])
 seen[k]=v;return v
def install(d,x):
 p=d['pool'];counts=dict(d['declarations']);counts.update(option=2,truth=2,order=3);seen={};by={poolvalue(p,k,seen):k for k in p}
 def put(v):
  if v in by:return by[v]
  if nat(v):a=v
  elif isinstance(v,Case):a=['case',v.ch,counts[v.ch],v.j,put(v.v)]
  else:a=['tuple',[put(t)for t in v]]
  k='v'+str(len(p));while_collision=0
  while k in p:while_collision+=1;k='v'+str(len(p))+'_'+str(while_collision)
  p[k]=a;by[v]=k;return k
 return put(x)
def doc(program,value,key,declarations,pool=None,builtin=None,grant=None):
 pool=copy.deepcopy(pool) if pool is not None else {str(i):i for i in range(12)}|{'empty':['tuple',[]],'none':['case','option',2,0,'empty'],'true':['case','truth',2,1,'empty'],'false':['case','truth',2,0,'empty']}
 d=dict(batch='DOT0393',start=key,context=dict(admission='demo',admission_map='map',build='dot-linux-reference',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='0393-rework',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={},offered=['input'],grant=grant or {'W':10**7,'C':10**7},declarations=declarations,program=program,selection=[program['entry'],'entry',1],builtin_pool=builtin or []);d['admissions']['input']=install(d,value);return d
class Cap(Exception):pass
class Fail(Exception):pass
class Model:
 def __init__(self,d,mutation=None,Wcap=10**7,Ecap=10**6,trace=False):
  self.d=d;self.D=d['program']['definitions'];self.p={};self.m=mutation;self.W=self.C=self.E=0;self.Wcap=Wcap;self.Ecap=Ecap;self.reached=collections.defaultdict(set) if trace else None;self.calls=collections.Counter();self.result=None
 def pay(self,w,c,r):
  self.W+=w;self.C+=c;self.E+=1
  if self.W>self.Wcap or self.E>self.Ecap:raise Cap('meter')
  return r
 def getpool(self,k):return poolvalue(self.d['pool'],k,self.p)
 def match(self,p,x,out):
  if p[0]=='var':out[p[1]]=x;return True
  return isinstance(x,Case) and x.ch==p[1] and x.j==p[2] and (x.v==() if not p[3] else self.match(p[3][0],x.v,out))
 def call(self,name,args):
  while True:
   self.calls[name]+=1;d=self.D[name]
   if 'root'in d:root=d['root'];env={name+'.'+k:v for k,v in zip(d['parameters'],args)}
   else:
    for j,r in enumerate(d['rules']):
     tmp={}
     if len(args)==len(r['patterns']) and all(self.match(p,x,tmp) for p,x in zip(r['patterns'],args)):
      root=r['body'];env={f'{name}.r{j}.{k}':v for k,v in tmp.items()};break
    else:raise Fail(name)
   out=self.eval(name,root,env,True)
   if type(out)is Tail:name,args=out.name,out.args
   else:return out
 def eval(self,n,s,env,tail=False):
  # Mutation of exact predicate expression, or force analysis arm; all ordinary graph semantics otherwise unchanged.
  m=self.m
  if m and m[0]==n and m[1]==s and m[2]=='value':return self.pay(1,0,m[3])
  a=self.D[n]['sites'][s];op=a[0]
  if op=='local':return self.pay(1,0,env[a[1]])
  if op=='literal':return self.pay(1,0,self.getpool(a[1]))
  if op=='let':return self.eval(n,a[2],env|{n+'.'+s:self.eval(n,a[1],env)},tail)
  if op=='case_of':
   x=self.eval(n,a[1],env);tag=x.j if isinstance(x,Case) and x.ch==a[2]else None
   if self.reached is not None:self.reached[n,s].add(tag)
   if m and m[:3]==(n,s,'arm'):tag=m[3];x=Case(a[2],tag,())
   if tag is None:return NONE
   for j,(k,b) in enumerate(a[3]):
    if tag==k:return self.eval(n,b,env|{f'{n}.{s}.b{j}':x.v},tail)
   return self.eval(n,a[4],env,tail) if a[4] is not None else NONE
  if op=='call':
   args=[self.eval(n,k,env) for k in a[2]];self.pay(1,0,None)
   return Tail(a[1],args) if tail else self.call(a[1],args)
  if op=='tuple':
   xs=tuple(self.eval(n,k,env)for k in a[1]);return self.pay(sum(map(h,xs))+len(xs)+1,len(xs)+1,xs)
  if op=='case':x=self.eval(n,a[3],env);return self.pay(h(x)+2,2,Case(a[1],a[2],x))
  if op=='length':
   x=self.eval(n,a[1],env)
   return self.pay(1+bits(len(x)),bits(len(x)),len(x))if type(x)is tuple else self.pay(h(x)+1,0,NONE)
  if op=='get':
   x,y=(self.eval(n,k,env)for k in a[1:]);return self.pay(2+bits(y),0,x[y]) if type(x)is tuple and nat(y)and y<len(x) else self.pay(h(x)+h(y)+1,0,NONE)
  if op=='prim':
   k=a[1];x,y=(self.eval(n,i,env)for i in a[2]);
   if not(nat(x)and nat(y)):return self.pay(h(x)+h(y)+1,0,NONE)
   u,v=bits(x),bits(y);b=max(u,v);p=bits(2*(u+v+2))
   if k=='compare':return self.pay(u+v+4+4*p+(2*b if u==v else 0),2,Case('order',0 if x<y else 1 if x==y else 2,()))
   z=x+y if k=='add'else max(0,x-y);w=u+v+(b+1 if k=='add'else u)+4*p+2*(b+1);return self.pay(w,bits(z),z)
  raise ValueError(op)
 def run(self):
  x=self.getpool(self.d['admissions'][self.d['offered'][0]]);self.pay(1,0,None);self.result=self.call(self.d['program']['entry'],[x]);return self.result
@dataclass
class Tail:name:str;args:list

def timeout(sig,frame):raise Cap('time')
def modeled(d,mut=None,timeout_s=2,trace=False,Wcap=10**7,Ecap=10**6):
 m=Model(d,mut,Wcap,Ecap,trace);old=signal.signal(signal.SIGALRM,timeout);signal.setitimer(signal.ITIMER_REAL,timeout_s)
 try:out=m.run();res=dict(status='RETURN',result=show(out),W=m.W,C=m.C,E=m.E)
 except (Cap,RecursionError) as e:res=dict(status='CAP',reason=str(e),W=m.W,C=m.C,E=m.E)
 except Fail as e:res=dict(status='FAILURE',reason=str(e),W=m.W,C=m.C,E=m.E)
 finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old)
 return res,m

def native(d,obs='ordinary',cap=CAP,seconds=TIME,raw_override=None):
 def limits():resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(cap,cap))
 raw=raw_override if raw_override is not None else enc(d);key=d['batch']+'/'+d['start'];rc=None;fault=None;t=time.monotonic();
 with LOCK.open('ab') as lock,tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:rc=subprocess.run([str(BIN),key,obs,'program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=seconds,preexec_fn=limits).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as ex:fault='launch-'+type(ex).__name__
  child=time.monotonic()-t;sz=o.tell();es=e.tell();o.seek(0);e.seek(0);err=e.read();H=hashlib.sha256();E=W=C=0;proj=None;bad=None;pre=None
  if sz>=cap or es>=cap:fault='stream-cap'
  elif fault is None and (rc is None or rc<0 or rc==4):fault='signal-storage-or-launch'
  if fault:
   for b in iter(lambda:o.read(1<<20),b''):H.update(b)
  else:
   for l in o:
    H.update(l)
    try:x=json.loads(l)
    except ValueError:bad='invalid-json';continue
    if x['kind']=='private-event':E=x.get('committed_prefix_after',E);W,C=x.get('committed_pair',[W,C])
    elif x['kind']=='public-projection':proj=x['projection']
    elif x['kind']=='pre-entry':pre=x['report']
  fcntl.flock(lock,fcntl.LOCK_UN)
 r=dict(status='CAP' if fault else 'RETURN' if rc==0 and proj is not None and 'result'in proj and not err and not bad else 'OTHER',exit=rc,cap=fault,observer=obs,stdout_bytes=sz,stderr_bytes=es,stdout_sha256=H.hexdigest(),stderr_sha256=sha(err),stderr_head=err[:200].decode('utf8','replace'),child_s=round(child,6),elapsed_s=round(time.monotonic()-t,6),input_sha256=sha(raw),projection=proj,pre=pre)
 if not fault:r.update(W=W,C=C,E=E,result=proj.get('result') if proj else None)
 return r

def archive(folder,name):
 for f in ('ARCHIVES.json','ARCHIVE.json'):
  if not (folder/f).is_file():continue
  m=json.load(open(folder/f));rows=m.get('archives',m.get('files',[]));r=next((x for x in rows if x['path']==name),None)
  if not r:continue
  a=[]
  for t in r['chunks']:
   b=(folder/t['path']).read_bytes();assert len(b)==t['bytes']and sha(b)==t['sha256'];a.append(base64.b64decode(b))
  v=gzip.decompress(b''.join(a));assert len(v)==r['bytes']and sha(v)==r['sha256'];return v
 raise ValueError(name)

def native_bindings():
 assert sha(BIN.read_bytes())==EH
 d=next((P.parent/'inputs/dot-deliveries').glob('*0302*/evaluator/DEPENDENCIES.json'));m=json.load(open(d));locks=[r for r in m['files']if r['path']=='reference/ocaml/run.py'or r['path'].startswith('reference/ocaml/src/')];assert len(locks)==19
 for r in locks:
  b=subprocess.check_output(['git','--git-dir='+str(R/'public-queue-r4/repo.git'),'show',BASE+':'+r['path']]);assert sha(b)==r['sha256'] and len(b)==r['bytes'],r['path']
 (P/'NATIVE-BINDINGS.json').write_bytes(enc(dict(base=BASE,binary_sha256=EH,source_locks=locks)))
if __name__=='__main__':native_bindings()
