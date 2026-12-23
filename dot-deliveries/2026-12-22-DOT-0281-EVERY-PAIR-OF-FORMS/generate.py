"""Finite role-class candidate generation. All starts are fresh one-document offers."""
import json,hashlib
from pathlib import Path
P=Path(__file__).resolve().parent
FORMS=['local','literal','let','call-plain','call-ruled','tuple','case','analysis','add','sub','compare','length','get','entry']
ARITY=[('single',1,0),('first',2,0),('interior',3,1),('last',2,1)]
PLACES=[('entry','root')]
PLACES += [('let','initializer'),('let','body')]
for f in ['call-plain','call-ruled','tuple']:
 PLACES += [(f,x[0]) for x in ARITY]
PLACES += [('call-plain','callee-root'),('call-ruled','selected-rule-body'),('case','payload'),('analysis','subject')]
PLACES += [('analysis','arm-'+x[0]) for x in ARITY]
PLACES += [('analysis','else')]
PLACES += [(f,k) for f in ['add','sub','compare'] for k in ['left','right']]
PLACES += [('length','operand'),('get','tuple'),('get','index')]
PRIM={'add','sub','compare','length','get'}
# Canonical immutable values: naturals, ('t', fields...), ('c',choice,ordinal,payload)
E=('t',); NONE=('c','option',0,E)
def lit(v=0): return ('literal',v)
def loc(b='arg'):return ('local',b)
def cp(f,*args):return ('call',f,args)
def tup(*args):return ('tuple',args)
def con(c,j,x):return ('case',c,j,x)
def ana(x,c,arms,els=None):return ('analysis',x,c,arms,els)
def let(x,y):return ('let',x,y)
def op(f,a,b):return ('prim',f,a,b)
def length(a):return ('length',a)
def get(a,b):return ('get',a,b)
def mark(n,e):return ('mark',n,e)
class B:
 def __init__(self,name):
  self.name=name;self.defs={};self.pool={};self.values={};self.marks={};self.decl={'A1':1,'A2':2,'A3':3,'AZ':0}
  self.put(E);self.put(NONE); self.put(2)
 def put(self,v):
  if v in self.values:return self.values[v]
  if type(v)==int:node=v
  elif v[0]=='t':node=['tuple',[self.put(x) for x in v[1:]]]
  else:
   _,c,j,vv=v;node=['case',c,{'option':2,'order':3,'truth':2,**self.decl}[c],j,self.put(vv)]
  k='v'+str(len(self.pool));self.pool[k]=node;self.values[v]=k;return k
 def new(self):return 'f'+str(len(self.defs)+1)
 def helper(self,e=None,n=1,ruled=False,name=None):
  name=name or self.new()
  assert name not in self.defs
  self.defs[name]=None
  if callable(e):e=e(name)
  if e is None:e=loc()
  self.define(name,e,n,ruled);return name
 def define(self,d,e,n=1,ruled=False):
  sites={}
  params=['p'+str(i) for i in range(n)]
  def emit(e,env):
   if e[0]=='mark':
    s=emit(e[2],env);self.marks[e[1]]=[d,s];return s
   s='s'+str(len(sites));sites[s]=None
   f=e[0];a=e[1:]
   if f=='literal':node=[f,self.put(a[0])]
   elif f=='local':node=[f,env[a[0]]]
   elif f=='let':node=[f,emit(a[0],env),emit(a[1],dict(env,tmp=d+'.'+s))]
   elif f=='call':node=[f,a[0],[emit(x,env) for x in a[1]]]
   elif f=='tuple':node=[f,[emit(x,env) for x in a[0]]]
   elif f=='case':node=[f,a[0],a[1],emit(a[2],env)]
   elif f=='analysis':node=['case_of',emit(a[0],env),a[1],[[j,emit(body,dict(env,arm=d+'.'+s+'.b'+str(i)))] for i,(j,body) in enumerate(a[2])],None if a[3] is None else emit(a[3],env)]
   elif f=='prim':node=[f,a[0],[emit(a[1],env),emit(a[2],env)]]
   elif f=='length':node=[f,emit(a[0],env)]
   elif f=='get':node=[f,emit(a[0],env),emit(a[1],env)]
   else:raise ValueError(e)
   sites[s]=node;return s
  env={'arg':d+'.p0'} if not ruled else {'arg':d+'.r0.x0'}
  root=emit(e,env)
  item={'parameters':params,'sites':sites}
  if ruled:item['rules']=[{'patterns':[['var','x'+str(i)] for i in range(n)],'body':root}]
  else:item['root']=root
  self.defs[d]=item
 def finish(self,e):
  self.define('main',e)
  return {'batch':'dot0281','start':self.name,'context':{'admission':'K0','admission_map':'M0','build':'H0','descriptors':{'canonical':'E3','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':'a3b-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':self.pool,'admissions':{'h':self.put(2)},'offered':['h'],'grant':{'W':10000,'C':10000},'declarations':[[k,v] for k,v in self.decl.items()],'program':{'entry':'main','definitions':self.defs},'selection':['main','entry',1],'builtin_pool':list(self.pool)}
def inner(b,f):
 if f=='local':return loc()
 if f=='literal':return lit()
 if f=='let':return let(lit(),loc('tmp'))
 if f.startswith('call-'):return cp(b.helper(ruled=f=='call-ruled'),lit())
 if f=='tuple':return tup()
 if f=='case':return con('A1',0,lit())
 if f=='analysis':return ana(lit(),'AZ',[])
 if f in ('add','sub','compare'):return op(f,lit(),lit())
 if f=='length':return length(lit(E))
 if f=='get':return get(lit(('t',0)),lit(0))
 raise ValueError(f)
def outer(b,f,k,e):
 if f=='entry':return e
 if f=='let':return let(e,loc('tmp')) if k=='initializer' else let(lit(),e)
 if f in ['call-plain','call-ruled','tuple'] and k in [x[0] for x in ARITY]:
  _,n,i=next(x for x in ARITY if x[0]==k)
  xs=[lit(0) for _ in range(n)];xs[i]=e
  if f=='tuple':return tup(*xs)
  return cp(b.helper(n=n,ruled=f=='call-ruled'),*xs)
 if f.startswith('call-'):return cp(b.helper(e,ruled=f=='call-ruled'),lit())
 if f=='case':return con('A1',0,e)
 if f=='analysis':
  if k=='subject':return ana(e,'A1',[(0,loc('arm'))])
  if k=='else':return ana(lit(('c','A1',0,0)),'A1',[],e)
  _,n,i=next(x for x in ARITY if 'arm-'+x[0]==k);ch='A'+str(n)
  arms=[(j,e if j==i else lit()) for j in range(n)]
  return ana(lit(('c',ch,i,0)),ch,arms)
 if f in ['add','sub','compare']:return op(f,e,lit()) if k=='left' else op(f,lit(),e)
 if f=='length':return length(e)
 if f=='get':return get(e,lit()) if k=='tuple' else get(lit(('t',0)),e)
 raise ValueError((f,k))
def recform(b,f,rec):
 if f=='let':return let(rec,loc('tmp'))
 if f=='call-plain':return rec
 if f=='call-ruled':
  # ruled body calls the helper, generating the open outer call-site.
  g=b.helper(lambda n:cp('recur',loc()),ruled=True)
  return cp(g,op('sub',loc(),lit(1)))
 if f=='tuple':return tup(rec)
 if f=='case':return con('A1',0,rec)
 if f=='analysis':return ana(rec,'A1',[(0,loc('arm'))])
 if f in ('add','sub','compare'):return op(f,rec,lit())
 if f=='length':return length(rec)
 if f=='get':return get(rec,lit())
 raise ValueError(f)
def generate():
 docs=[];table=[];idx=0
 for f,k in PLACES:
  for g in FORMS:
   idx+=1;name='P%03d'%idx
   forbidden=g=='entry' or (f in PRIM and g=='analysis')
   # Generate B14 controls as candidate refused docs; no expression entry.
   if g=='entry':table.append(dict(outer=f,place=k,inner=g,status='IMPOSSIBLE',why='A',name=None));continue
   b=B(name);e=outer(b,f,k,mark('inner',inner(b,g)))
   d=b.finish(e)
   status='B14' if forbidden else 'ALLOWED'
   table.append(dict(outer=f,place=k,inner=g,status=status,why='B' if forbidden else 'E',name=name,target=b.marks['inner'],sites=sum(len(x['sites']) for x in b.defs.values())))
   docs.append((d,status,b.marks))
 # Explicit meaningful triples, including scope and permitted structural none.
 triples=[
 ('case-as-analysis-subject-as-analysis-subject',lambda b:ana(ana(con('A1',0,lit(1)),'A1',[(0,con('A1',0,loc('arm')))]),'A1',[(0,loc('arm'))])),
 ('literal-let-call-argument',lambda b:cp(b.helper(),let(lit(2),loc('tmp')))),
 ('call-arm-let-body',lambda b:let(lit(),ana(con('A1',0,loc('tmp')),'A1',[(0,cp(b.helper(),loc('arm')))]))),
 ('analysis-let-primitive-forbidden',lambda b:op('add',let(lit(),ana(lit(),'AZ',[])),lit())),
 ('analysis-callee-return-primitive-allowed',lambda b:op('add',cp(b.helper(ana(lit(),'AZ',[])),lit()),lit())),
 ('analysis-none-field',lambda b:tup(let(lit(),ana(lit(),'AZ',[])))),
 ('analysis-none-call',lambda b:cp(b.helper(),let(lit(),ana(lit(),'AZ',[])))),
 ('get-let-case-payload',lambda b:con('A1',0,let(get(lit(('t',2)),lit()),loc('tmp')))),
 ('rule-body-get-tuple',lambda b:tup(cp(b.helper(get(lit(('t',2)),lit()),ruled=True),lit()))),
 ('compare-analysis-arm-let',lambda b:let(lit(),ana(op('compare',lit(1),lit(2)),'order',[(0,loc('tmp')),(1,lit()),(2,lit())]))),
 ]
 for i,(label,make) in enumerate(triples,1):
  b=B('T%02d'%i);d=b.finish(make(b));st='B14' if 'forbidden' in label else 'ALLOWED'
  docs.append((d,st,{}));table.append(dict(outer='TRIPLE',place=label,inner='',status=st,why='B' if st=='B14' else 'T',name=d['start'],sites=sum(len(x['sites']) for x in b.defs.values())))
 for i,f in enumerate(FORMS[:-1],1):
  b=B('S%02d'%i);h=b.helper(mark('target',inner(b,f)));d=b.finish(tup(cp(h,lit(1)),cp(h,lit(1))))
  docs.append((d,'ALLOWED',b.marks));table.append(dict(outer='REPEAT',place='after',inner=f,status='ALLOWED',why='R',name=d['start'],target=b.marks['target']))
  if f in ('local','literal'):table.append(dict(outer='REPEAT',place='open',inner=f,status='IMPOSSIBLE',why='L',name=None));continue
  b=B('O%02d'%i);b.defs['recur']=None
  rec=cp('recur',op('sub',loc(),lit(1)))
  active=mark('target',recform(b,f,rec))
  if f.startswith('call-'):active=let(active,loc('tmp'))
  e=ana(op('compare',loc(),lit(0)),'order',[(0,lit()),(1,lit()),(2,active)])
  b.define('recur',e);d=b.finish(cp('recur',lit(2)));docs.append((d,'ALLOWED',b.marks));table.append(dict(outer='REPEAT',place='open',inner=f,status='ALLOWED',why='R',name=d['start'],target=b.marks['target']))
 table.extend([dict(outer='REPEAT',place=x,inner='entry',status='IMPOSSIBLE',why='A',name=None) for x in ('open','after')])
 return docs,table
if __name__=='__main__':
 ds,tab=generate();print(len(ds),len(tab),len(PLACES));(P/'TABLE.json').write_text(json.dumps(tab,indent=2)+'\n')
