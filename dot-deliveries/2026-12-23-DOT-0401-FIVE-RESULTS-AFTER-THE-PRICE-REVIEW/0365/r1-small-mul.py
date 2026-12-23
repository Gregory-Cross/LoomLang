"""Independent small-factor E3 multiplication, not the unavailable peer D."""
from pathlib import Path
import json,hashlib,copy,base64,resource,fcntl,tempfile,subprocess,gzip,time,sys,collections
D=Path(__file__).resolve().parent;R=D.parents[2]
sha=lambda b:hashlib.sha256(b).hexdigest()
enc=lambda x:(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
N=lambda n:('literal',str(n))
v=lambda x:('local',x)
call=lambda f,*a:('call',f,a)
prim=lambda op,a,b:('prim',op,(a,b))
cmp=lambda a,b:prim('compare',a,b)
add=lambda a,b:prim('add',a,b)
sub=lambda a,b:prim('sub',a,b)
choose=lambda s,arms,other=None:('case_of',s,arms,other)
get=lambda t,i:('get',t,i)
# Test both kinds without forming a pair. compare returns none on wrong kind;
# analysing order on none returns structural none before branch/else.
fast=choose(cmp(v('x'),N(1)),[(0,choose(cmp(v('y'),N(0)),[],N(0))),(1,choose(cmp(v('y'),N(0)),[],v('y')))],choose(cmp(v('y'),N(1)),[(0,N(0)),(1,v('x'))],call('positive',v('x'),v('y'))))
positive=choose(cmp(v('x'),v('y')),[(0,call('rep',v('y'),v('x')))],call('rep',v('x'),v('y')))
rep=choose(cmp(v('n'),N(2)),[(0,v('a')),(1,add(v('a'),v('a')))],add(v('a'),call('rep',v('a'),sub(v('n'),N(1)))))
defs={}
for name,params,expr in [('main',['p'], call('mul',get(v('p'),N(0)),get(v('p'),N(1)))),('mul',['x','y'],fast),('positive',['x','y'],positive),('rep',['a','n'],rep)]:
 sites={}
 def emit(a):
  k='s'+str(len(sites));sites[k]=None;op=a[0]
  if op=='literal':row=['literal',a[1]]
  elif op=='local':row=['local',name+'.'+a[1]]
  elif op in ('call','prim'):row=[op,a[1],[emit(x)for x in a[2]]]
  elif op=='get':row=['get',emit(a[1]),emit(a[2])]
  elif op=='case_of':row=['case_of',emit(a[1]),'order',[[i,emit(b)]for i,b in a[2]],None if a[3]is None else emit(a[3])]
  else:raise ValueError(a)
  sites[k]=row;return k
 root=emit(expr);defs[name]=dict(parameters=params,root=root,sites=sites)
program=dict(entry='main',definitions=defs)
NONE=('case','option',0,())
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x)if type(x)==int else 1
def rendered(x):
 if type(x)==int:return x
 if isinstance(x,tuple)and len(x)==4 and x[0]=='case':return f'{x[1]}.{x[2]}('+('⟨⟩'if x[3]==()else str(rendered(x[3])))+')'
 if isinstance(x,tuple):return '⟨'+','.join(str(rendered(y))for y in x)+'⟩'
 raise ValueError(x)
def doc(a,b,key):
 pool={'0':0,'1':1,'2':2,'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
 vals={0:'0',1:'1',2:'2',():'empty',NONE:'none'}
 def put(x):
  if x in vals:return vals[x]
  if type(x)==int:row=x
  elif len(x)==4 and x[0]=='case':row=['case',x[1],2,x[2],put(x[3])]
  else:row=['tuple',[put(i)for i in x]]
  k='p'+str(len(pool));pool[k]=row;vals[x]=k;return k
 pair=put((a,b))
 return dict(batch='D0401',start=key,context=dict(admission='demo',admission_map='map',build='dot-linux-reference',descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='small-mul-study',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':pair},offered=['input'],grant=dict(W=10**6,C=10**6),declarations=[],program=program,builtin_pool=[],selection=['main','entry',1])
class Meter:
 def __init__(self,d):self.d=d;self.W=self.C=self.E=0;self.rows=collections.Counter()
 def pay(self,k,w,c,r):
  self.W+=w;self.C+=c;self.E+=1;self.rows[k]+=1
  if self.W>1000000 or self.E>100000:raise RuntimeError('meter cap')
  return r
 def value(self,k):
  q=self.d['pool'][k]
  if type(q)==int:return q
  if q[0]=='case':return ('case',q[1],q[3],self.value(q[4]))
  return tuple(self.value(x)for x in q[1])
 def call(self,n,a):
  d=defs[n];env={n+'.'+k:x for k,x in zip(d['parameters'],a,strict=True)}
  return self.eval(n,d['root'],env)
 def eval(self,n,k,env):
  op,*a=defs[n]['sites'][k]
  def ev(x):return self.eval(n,x,env)
  if op=='local':return self.pay('local',1,0,env[a[0]])
  if op=='literal':return self.pay('literal',1,0,self.value(a[0]))
  if op=='call':
   xs=[ev(x)for x in a[1]];self.pay('call',1,0,None);return self.call(a[0],xs)
  if op=='get':
   x,y=map(ev,a);assert type(x)==tuple and type(y)==int and y<len(x);return self.pay('get',2+bits(y),0,x[y])
  if op=='case_of':
   x=ev(a[0])
   if not(type(x)==tuple and len(x)==4 and x[:2]==('case','order')):return NONE
   for i,t in a[2]:
    if i==x[2]:return ev(t)
   assert a[3]is not None;return ev(a[3])
  if op=='prim':
   x,y=map(ev,a[1]);k=a[0]
   if type(x)!=int or type(y)!=int:return self.pay(k+'.wrong',h(x)+h(y)+1,0,NONE)
   u,v=bits(x),bits(y);b=max(u,v);p=bits(2*(u+v+2))
   if k=='compare':return self.pay(k,u+v+4+4*p+(2*b if u==v else 0),2,('case','order',0 if x<y else 1 if x==y else 2,()))
   z=x+y if k=='add'else max(0,x-y)
   return self.pay(k,u+v+(b+1 if k=='add'else u)+4*p+2*(b+1),bits(z),z)
  raise ValueError(op)
 def run(self):self.pay('entry',1,0,None);return self.call('main',[self.value(self.d['admissions']['input'])])
def model():
 starts=list(map(json.loads,(D/'REWRITE-CASES.jsonl').open()));plan=[];out=[];by={}
 for row in starts:
  if not row['multiply']:continue
  key=row['card']+'/'+row['key']
  sums=[0,0,0]
  for i,q in enumerate(row['multiply']):
   k='m-'+row['card']+'-'+str(len(out));x,y=q['x'],q['y'];d=doc(x,y,k);m=Meter(d);got=m.run()
   assert got==x*y
   # Entry and two get expressions comprise 11 work, 7 events, zero C.
   body=[m.W-11,m.C,m.E-7]
   for j,p in enumerate(body):sums[j]+=p
   d['grant']={'W':m.W,'C':m.C}
   plan.append(dict(key=k,doc=d,expected=got,paid=[m.W,m.C],events=m.E))
   out.append(dict(card=row['card'],source=row['key'],key=k,x=x,y=y,old=q['old'],proposed=q['new'],new_E3=body))
  totals=[a-b+c for a,b,c in zip(row['price'],row['removed'],sums)]
  by[key]=dict(old=row['price'],new_E3=totals,proposed=row['hypothetical'],products=len(row['multiply']))
 for i,(x,y)in enumerate((((),0),(0,()),(1,()),((),1),(('case','truth',1,()),2),(2,('case','truth',1,())),((),()),(0,1))):
  k='wrong-'+str(i);d=doc(x,y,k);m=Meter(d);res=rendered(m.run());assert res==('option.0(⟨⟩)'if i<7 else 0)
  d['grant']={'W':m.W,'C':m.C};plan.append(dict(key=k,doc=d,expected=res,paid=[m.W,m.C],events=m.E))
 (D/'R1-SMALL-MUL-PROGRAM.json').write_bytes(enc(program))
 (D/'R1-SMALL-MUL-COMPARISON.jsonl').write_bytes(b''.join(enc(r)for r in out))
 (D/'R1-SMALL-MUL-STARTS.json').write_bytes(enc(by))
 (D/'R1-SMALL-MUL-PLAN.jsonl').write_bytes(b''.join(enc(r)for r in plan))
 print(len(out),'retained products',len(plan),'reference plans',by)
def limits():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(8000000,8000000))
def native():
 b=json.load(open(D/'R1-BINARY-BINDINGS.json'));assert b['native_permitted']
 exe=R/'workshop-base356/build/evaluator';assert sha(exe.read_bytes())==b['binary_sha256']
 lock=R/'loom-workshop-r5/build.lock'
 with (D/'R1-SMALL-MUL-NATIVE.jsonl').open('x',buffering=1)as f:
  for r in map(json.loads,(D/'R1-SMALL-MUL-PLAN.jsonl').open()):
   inp=enc(r['doc']);fault=None;rc=None
   with lock.open('ab')as l,tempfile.TemporaryFile()as o,tempfile.TemporaryFile()as e:
    fcntl.flock(l,fcntl.LOCK_EX)
    try:rc=subprocess.run([str(exe),r['doc']['batch']+'/'+r['key'],'ordinary','program-stdin',str(len(inp))],input=inp,stdout=o,stderr=e,preexec_fn=limits,timeout=12).returncode
    except subprocess.TimeoutExpired:fault='timeout'
    finally:fcntl.flock(l,fcntl.LOCK_UN)
    o.seek(0);e.seek(0);raw=o.read();err=e.read()
   if max(len(raw),len(err))>=8000000:fault='stream-cap'
   rr=[] if fault else list(map(json.loads,raw.splitlines()))
   ev=[z for z in rr if z.get('kind')=='private-event'];last=ev[-1]if ev else {}
   proj=rr[-1].get('projection')if rr else None
   got=proj.get('result')if proj else None
   match=not fault and rc==0 and not err and got==r['expected'] and last.get('committed_pair')==r['paid'] and last.get('committed_prefix_after')==r['events']
   a=dict(key=r['key'],match=bool(match),status=rc,fault=fault,result=got,paid=last.get('committed_pair'),events=last.get('committed_prefix_after'),input_sha256=sha(inp),stdout_sha256=sha(raw),stderr_sha256=sha(err),stdout_bytes=len(raw),stderr_bytes=len(err))
   # preserve actual raw compressed member bytes for each new small capture.
   for kind,z in [('stdout',raw),('stderr',err)]:
    g=gzip.compress(z,mtime=0);parts=[]
    for i in range(0,len(g),65000):
     name=f'r1-mul-captures/{r["key"]}-{kind}-{i//65000:03}.gz.b64';p=D/name;p.parent.mkdir(exist_ok=True);p.write_bytes(base64.b64encode(g[i:i+65000])+b'\n');parts.append(name)
    a[kind+'_parts']=parts;a[kind+'_gzip_sha256']=sha(g)
   f.write(enc(a).decode());print(r['key'],match,fault,flush=True)
if __name__=='__main__':model()if sys.argv[1]=='model'else native()
