"""New source-bound E3 model, read only exact serialized program and document."""
from pathlib import Path
from dataclasses import dataclass
import collections,sys,json,hashlib,base64,gzip,resource,tempfile,subprocess,fcntl,time
D=Path(__file__).resolve().parent;R=D.parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
@dataclass(frozen=True)
class Case:ch:str;j:int;p:object
NONE=Case('option',0,())
def unpack(x):
 if type(x)==int:return x
 if type(x)==list:return tuple(map(unpack,x))
 if type(x)==dict:return Case(x['case'][0],x['case'][1],unpack(x['case'][2]))
 raise TypeError(x)
def pack(x):
 if type(x)==int:return x
 if isinstance(x,Case):return {'case':[x.ch,x.j,pack(x.p)]}
 return [pack(a)for a in x]
def show(x):
 if type(x)==int:return x
 if isinstance(x,Case):return f'{x.ch}.{x.j}({show(x.p)})'
 return '⟨'+','.join(str(show(a))for a in x)+'⟩'
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x)if type(x)==int else 1
class Cap(Exception):pass
class Fail(Exception):pass
@dataclass
class Tail:name:str;args:list
class Meter:
 def __init__(self,doc,mutation=None,Wcap=10**7,Ecap=2000000):
  self.doc=doc;self.D=doc['program']['definitions'];self.p={};self.m=mutation;self.W=self.C=self.E=0;self.Wcap=Wcap;self.Ecap=Ecap;self.rows=collections.Counter();self.changed=0
 def pay(self,row,w,c,r):
  if self.W+w>self.Wcap or self.E>=self.Ecap:raise Cap('meter')
  self.W+=w;self.C+=c;self.E+=1;self.rows[row]+=1;return r
 def getpool(self,k):
  if k in self.p:return self.p[k]
  a=self.doc['pool'][k]
  if type(a)==int:x=a
  elif a[0]=='natural':x=int(a[2][::-1],2)
  elif a[0]=='tuple':x=tuple(self.getpool(v)for v in a[1])
  else:x=Case(a[1],a[3],self.getpool(a[4]))
  self.p[k]=x;return x
 def match(self,p,x,out):
  if p[0]=='var':out[p[1]]=x;return True
  return isinstance(x,Case)and x.ch==p[1]and x.j==p[2]and (x.p==()if not p[3]else self.match(p[3][0],x.p,out))
 def call(self,n,args):
  while True:
   d=self.D[n]
   if 'root'in d:root=d['root'];env={n+'.'+p:x for p,x in zip(d['parameters'],args,strict=True)}
   else:
    for i,r in enumerate(d['rules']):
     b={}
     if len(args)==len(r['patterns'])and all(self.match(p,x,b)for p,x in zip(r['patterns'],args,strict=True)):
      root=r['body'];env={n+'.r'+str(i)+'.'+k:x for k,x in b.items()};break
    else:raise Fail('unmatched')
   a=self.eval(n,root,env,True)
   if isinstance(a,Tail):n,args=a.name,a.args
   else:return a
 def eval(self,n,s,env,tail=False):
  a=self.D[n]['sites'][s];op=a[0]
  def ev(k):return self.eval(n,k,env)
  if op=='local':return self.pay('local.read',1,0,env[a[1]])
  if op=='literal':return self.pay('literal.read',1,0,self.getpool(a[1]))
  if op=='call':
   xs=[ev(k)for k in a[2]];self.pay('call.ordinary',1,0,None)
   return Tail(a[1],xs)if tail else self.call(a[1],xs)
  if op=='let':return self.eval(n,a[2],env|{n+'.'+s:ev(a[1])},tail)
  if op=='case_of':
   x=ev(a[1]);tag=x.j if isinstance(x,Case)and x.ch==a[2]else None
   if self.m and self.m[:2]==(n,s):
    want=self.m[2];self.changed+=tag!=want;tag=want;x=Case(a[2],tag,())
   if tag is None:return NONE
   for i,(j,b)in enumerate(a[3]):
    if j==tag:return self.eval(n,b,env|{n+'.'+s+'.b'+str(i):x.p},tail)
   return NONE if a[4]is None else self.eval(n,a[4],env,tail)
  if op=='tuple':
   xs=tuple(ev(k)for k in a[1]);return self.pay('tuple.form',sum(map(h,xs))+len(xs)+1,len(xs)+1,xs)
  if op=='case':
   x=ev(a[3]);return self.pay('case.form',h(x)+2,2,Case(a[1],a[2],x))
  if op=='length':
   x=ev(a[1]);return self.pay('length.tuple',1+bits(len(x)),bits(len(x)),len(x))if type(x)==tuple else self.pay('length.wrong-kind',h(x)+1,0,NONE)
  if op=='get':
   x,y=ev(a[1]),ev(a[2])
   if type(x)==tuple and type(y)==int and y<len(x):return self.pay('get.inside',2+bits(y),0,x[y])
   return self.pay('get.outside'if type(x)==tuple and type(y)==int else 'get.wrong-kind',h(x)+h(y)+1,0,NONE)
  if op=='prim':
   k=a[1];x,y=map(ev,a[2])
   if type(x)!=int or type(y)!=int:return self.pay(k+'.wrong-kind',h(x)+h(y)+1,0,NONE)
   u,v=bits(x),bits(y);b=max(u,v);p=bits(2*(u+v+2))
   if k=='compare':return self.pay('compare.same-width'if u==v else 'compare.different-width',u+v+4+4*p+(2*b if u==v else 0),2,Case('order',0 if x<y else 1 if x==y else 2,()))
   z=x+y if k=='add'else max(0,x-y)
   return self.pay(k+'.natural',u+v+(b+1 if k=='add'else u)+4*p+2*(b+1),bits(z),z)
  raise ValueError(op)
 def run(self):return self.call(self.doc['program']['entry'],[self.pay('top.entry',1,0,self.getpool(self.doc['admissions'][self.doc['offered'][0]]))])
def modeled(doc,mut=None):
 m=Meter(doc,mut)
 try:r=show(m.run());return dict(status='RETURN',result=r,W=m.W,C=m.C,E=m.E,changed=m.changed,rows=dict(m.rows))
 except (Cap,RecursionError)as e:return dict(status='CAP',reason=type(e).__name__,W=m.W,C=m.C,E=m.E,changed=m.changed)
 except Fail as e:return dict(status='FAIL',reason=str(e),W=m.W,C=m.C,E=m.E,changed=m.changed)
def raw_archive337(name):
 a=next(x for x in json.load(open(D/'ARCHIVE.json'))['files']if x['path']==name)
 parts=[]
 for x in a['chunks']:
  b=(D/x['path']).read_bytes();assert sha(b)==x['sha256']and len(b)==x['bytes'];parts.append(base64.b64decode(b))
 z=b''.join(parts)
 if 'gzip_sha256'in a:assert sha(z)==a['gzip_sha256']
 b=gzip.decompress(z);assert sha(b)==a['sha256']and len(b)==a['bytes'];return b
def native(doc,raw,cap=128<<20,seconds=4.8,keep=None,observer='ordinary'):
 exe=R/'workshop-base356/build/evaluator';lock=R/'loom-workshop-r5/build.lock';budget=1<<30
 def limits():resource.setrlimit(resource.RLIMIT_AS,(budget,budget));resource.setrlimit(resource.RLIMIT_FSIZE,(cap,cap))
 rc=None;fault=None;t=time.monotonic()
 with lock.open('ab')as l,tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e:
  fcntl.flock(l,fcntl.LOCK_EX)
  try:rc=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],observer,'program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=seconds,preexec_fn=limits).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  finally:fcntl.flock(l,fcntl.LOCK_UN)
  size=o.tell();es=e.tell();o.seek(0);e.seek(0);err=e.read()
  if size>=cap or es>=cap:fault='stream-cap'
  elif fault is None and rc is not None and rc<0:fault='signal'
  elif rc==4:fault='storage'
  digest=hashlib.sha256();E=W=C=0;proj=None;bad=None;pre=0
  if fault:
   for chunk in iter(lambda:o.read(1<<20),b''):digest.update(chunk)
  else:
   for line in o:
    digest.update(line)
    try:x=json.loads(line)
    except ValueError:bad='parse';continue
    if x['kind']=='private-event':E=x.get('committed_prefix_after',E);W,C=x.get('committed_pair',[W,C])
    elif x['kind']=='public-projection':proj=x['projection']
    elif x['kind']=='pre-entry':pre+=1
  a=dict(status='CAP'if fault else 'EXIT',exit=rc,fault=fault,stdout_bytes=size,stdout_sha256=digest.hexdigest(),stderr_bytes=es,stderr_sha256=sha(err),stderr_head=err[:200].decode(errors='replace'),input_sha256=sha(raw),elapsed=round(time.monotonic()-t,6),parse_error=bad,pre=pre)
  if not fault:a.update(paid=[W,C],events=E,projection=proj,result=proj.get('result')if proj else None)
  # Original old archives and exact plan inputs are enough to regenerate large native captures;
  # preserve only explicitly requested small new captures, deterministic gzip chunks.
  if keep is not None and size<2<<20:
   o.seek(0);b=o.read()
   for kind,x in [('stdout',b),('stderr',err)]:
    z=gzip.compress(x,mtime=0);parts=[]
    for i in range(0,len(z),65000):
     p=f'R1-captures/{keep}-{kind}-{i//65000:03}.gz.b64';(D/p).parent.mkdir(exist_ok=True);(D/p).write_bytes(base64.b64encode(z[i:i+65000])+b'\n');parts.append(p)
    a[kind+'_parts']=parts;a[kind+'_gzip_sha256']=sha(z)
 return a
def bind_source():
 old='3208040f034c5e68302cc7f29de4a9c4fd25dd5a';new='dcb7e1195994d6e46c964d49a40f652890a6df68'
 p=next((D.parent.parent/'inputs/dot-deliveries').glob('*0302*/evaluator/DEPENDENCIES.json'));rows=[]
 for x in json.load(open(p))['files']:
  f=x['path']
  if not(f=='reference/ocaml/run.py'or f.startswith('reference/ocaml/src/')):continue
  def at(rev):
   b=subprocess.check_output(['git','--git-dir='+str(R/'public-queue-r4/repo.git'),'show',rev+':'+f]);return [sha(b),len(b)]
  a,b=at(old),at(new);rows.append(dict(path=f,old=a,new=b,match=a==[x['sha256'],x['bytes']],current_equal=a==b))
 assert len(rows)==19 and all(x['match']for x in rows)
 h=sha((R/'workshop-base356/build/evaluator').read_bytes());assert h=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 (D/'R1-BINARY-BINDINGS.json').write_bytes(enc(dict(old=old,current=new,rows=rows,binary=h,current_equal=sum(x['current_equal']for x in rows)))+b'\n')
if __name__=='__main__':bind_source()
