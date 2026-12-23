"""Frozen fixed family generator; no repository code or evaluator imports."""
import json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
def local(x):return ('local',x)
def lit(x):return ('literal',x)
def call(d,*a):return ('call',d,a)
def let(n,i,b):return ('let',n,i,b)
def tup(*a):return ('tuple',a)
def form(j,x):return ('case','c',j,x)
def choose(x,arms,other):return ('case_of',x,'c',arms,other)
def v(x):return ['var',x]
def con(j,p=None):return ['con','c',j,[] if p is None else [p]]
def cv(j,p):return ('case','c',j,p)
E=('tuple',)
NONE=('case','option',0,E)
class Document:
 def __init__(self):
  self.pool={};self.known={};self.defs={}
  self.empty=self.intern(E);self.none=self.intern(NONE)
 def intern(self,x):
  if x in self.known:return self.known[x]
  if isinstance(x,int):node=x
  elif x[0]=='tuple':node=['tuple',[self.intern(z) for z in x[1:]]]
  else:
   _,c,j,p=x;node=['case',c,2 if c in ('c','option','truth') else 3,j,self.intern(p)]
  k='p'+str(len(self.pool));self.pool[k]=node;self.known[x]=k;return k
 def define(self,name,params,body=None,rules=None):
  sites={}
  def compile(t,env):
   i='s'+str(len(sites));sites[i]=None
   k=t[0]
   if k=='local':node=['local',env[t[1]]]
   elif k=='literal':node=['literal',self.intern(t[1])]
   elif k=='call':node=['call',t[1],[compile(a,env) for a in t[2]]]
   elif k=='tuple':node=['tuple',[compile(a,env) for a in t[1]]]
   elif k=='case':node=['case',t[1],t[2],compile(t[3],env)]
   elif k=='let':node=['let',compile(t[2],env),compile(t[3],dict(env,**{t[1]:name+'.'+i}))]
   elif k=='case_of':
    node=['case_of',compile(t[1],env),t[2],[[j,compile(b,dict(env,**{n:name+'.'+i+'.b'+str(k)}))] for k,(j,n,b) in enumerate(t[3])],None if t[4] is None else compile(t[4],env)]
   else:raise AssertionError(t)
   sites[i]=node
   return i
  definition={'parameters':list(params),'sites':sites}
  if rules is None:definition['root']=compile(body,{p:name+'.'+p for p in params})
  else:
   def names(p):return [p[1]] if p[0]=='var' else [x for z in p[3] for x in names(z)]
   definition['rules']=[{'patterns':p,'body':compile(b,{x:name+'.r'+str(i)+'.'+x for q in p for x in names(q)})} for i,(p,b) in enumerate(rules)]
  self.defs[name]=definition
 def doc(self,start,arg,grant):
  a=self.intern(arg)
  return {'batch':'DOT0282','start':start,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P'+start,'schedule':'no-external-interruption','scope':'serial-root'},'pool':self.pool,'admissions':{'h':a},'offered':['h'],'grant':{'W':grant[0],'C':grant[1]},'declarations':[['c',2]],'program':{'entry':'main','definitions':self.defs},'selection':['main','entry',1],'builtin_pool':[self.empty,self.none]}
def make(kind,fam,n,id):
 d=Document();r=lambda name,arity,rules:d.define(name,tuple('p'+str(i) for i in range(arity)),rules=rules)
 m=lambda x:d.define('main',('input',),body=x)
 x=local('x');y=local('y');inp=local('input')
 arg=n
 if kind=='S':
  if fam==1:
   arg=cv(0,n);r('f',1,[([v('x')],lit(30+n)),([con(0,v('y'))],y)]);m(call('f',inp))
  elif fam==2:
   arg=cv(0,cv(1,cv(1,n)));r('f',1,[([con(0,con(1,con(0,v('x'))))],lit(40+n)),([con(0,con(1,con(1,v('x'))))],x),([v('x')],lit(50+n))]);m(call('f',inp))
  elif fam==3:
   arg=cv(1,n+10);r('f',2,[([v('x'),con(0,v('y'))],x),([v('z'),con(1,v('x'))],x),([v('x'),v('y')],lit(80+n))]);m(call('f',lit(n),inp))
  elif fam==4:
   arg=cv(0,E);r('f',1,[([con(0)],lit(20+n)),([con(0,v('x'))],lit(40+n)),([v('x')],lit(60+n))]);m(call('f',inp))
  elif fam==5:
   arg=cv(0,n);r('f',1,[([con(0)],lit(20+n)),([con(0,v('x'))],x),([v('x')],lit(60+n))]);m(call('f',inp))
  elif fam==6:
   arg=n+20;r('f',2,[([con(0,v('x')),v('y')],x),([v('x'),v('y')],tup(x,y))]);m(call('f',lit(n),inp))
  elif fam==7:
   arg=cv(0,n);r('f',1,[([con(0,v('x'))],call('f',form(1,x))),([con(1,v('x'))],x)]);m(call('f',inp))
  elif fam==8:
   arg=cv(0,n);r('f',1,[([con(0,v('x'))],call('g',x))]);r('g',1,[([con(1,v('x'))],lit(70+n)),([v('x')],form(1,x))]);m(call('f',inp))
  elif fam==9:
   arg=cv(0,n);r('f',1,[([v('whole')],choose(local('whole'),[(1,'p',lit(n+30)),(0,'q',local('q'))],None))]);m(call('f',inp))
  elif fam==10:
   arg=cv(0,n);r('f',1,[([con(0,v('x'))],x),([con(1,v('x'))],form(1,x))]);m(let('a',call('f',inp),tup(local('a'),call('f',lit(cv(1,n+20))))))
  else:raise AssertionError(fam)
  g=(128,32)
 else:
  g=(128,32)
  def bad(arity=1):
   pats=[con(0,v('z'))] if arity==1 else [v('x'),con(0,v('z'))]
   r('f',arity,[(pats,lit(100+n))])
  if fam==1:bad();m(call('f',inp))
  elif fam==2:
   bad();r('g',3,[([v('x'),v('y'),v('z')],x)]);m(call('g',lit(n+20),call('f',inp),lit(n+40)))
  elif fam==3:
   arg=cv(1,n);bad();m(choose(call('f',inp),[(0,'x',x),(1,'y',y)],None))
  elif fam==4:bad();m(let('t',call('f',inp),local('t')))
  elif fam==5:bad();m(let('t',form(1,inp),call('f',local('t'))))
  elif fam==6:
   arg=cv(0,n);r('f',1,[([con(0,v('x'))],call('f',form(1,x)))]);m(call('f',inp))
  elif fam==7:
   r('g',2,[([v('x'),con(1,v('y'))],y)]);r('f',1,[([v('x')],call('g',x,x))]);m(let('t',call('f',inp),local('t')))
  elif fam==8:
   if n%2:bad();m(call('f',inp));g=(2,32)
   else:bad(2);m(call('f',lit(n+10),inp));g=(3,32)
  else:raise AssertionError(fam)
 return d.doc(id,arg,g)
def main():
 docs=[];index=[];s=1;f=1
 for kind,N,K in [('S',10,6),('F',8,5)]:
  for fam in range(1,N+1):
   for n in range(1,K+1):
    i=f'{kind}{s:03d}' if kind=='S' else f'{kind}{f:03d}'
    if kind=='S':s+=1
    else:f+=1
    doc=make(kind,fam,n,i)
    b=json.dumps(doc,ensure_ascii=True,separators=(',',':')).encode()+b'\n'
    docs.append(b);index.append(dict(id=i,family=f'{kind}{fam}',input_variant=n,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
 assert len(docs)==100
 (D/'STARTS.jsonl').write_bytes(b''.join(docs))
 (D/'START-INDEX.json').write_text(json.dumps(index,indent=2)+'\n')
if __name__=='__main__':main()
