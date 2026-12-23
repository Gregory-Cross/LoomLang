"""Frozen 3000 drawn E3-compatible live drafts, distinct natural countdown cycles."""
import random,json,hashlib,sys
from pathlib import Path
P=Path(__file__).resolve().parent;SEED=380702
V=lambda n:('var',n);N=lambda n:('nat',n);Call=lambda d,*args:('call',d,args);Let=lambda n,x,b:('let',n,x,b);Prim=lambda op,a,b:('prim',op,a,b);Tuple=lambda *a:('tuple',a);Case=lambda name,j,p:('case',name,j,p);Get=lambda a,i:('get',a,i);Len=lambda a:('length',a);Ana=lambda x,name,arms,els=None:('analysis',x,name,arms,els)
def enc(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)+'\n').encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def make(i):
 s=2+i%3;r=random.Random(SEED+i);turns=s+(i//3)%3;ar=[1+r.randrange(4) for j in range(s)];flags=set();defs={};pool={'empty':['tuple',[]],'none':['case','option',2,0,'empty']}
 def lab(n):q='n'+str(n);pool[q]=n;return q
 def mkdef(name,ps,body,rules=None):
  sites={}
  def emit(x,env):
   op=x[0];sid='s'+str(len(sites));sites[sid]=None
   if op=='var':out=['local',env[x[1]]]
   elif op=='nat':out=['literal',lab(x[1])]
   elif op=='literal':out=['literal',x[1]]
   elif op=='call':out=['call',x[1],[emit(a,env) for a in x[2]]]
   elif op=='let':out=['let',emit(x[2],env),emit(x[3],dict(env,**{x[1]:name+'.'+sid}))]
   elif op=='prim':out=['prim',x[1],[emit(x[2],env),emit(x[3],env)]]
   elif op=='shared':q=emit(x[2],env);out=['prim',x[1],[q,q]]
   elif op=='tuple':out=['tuple',[emit(a,env) for a in x[1]]]
   elif op=='case':out=['case',x[1],x[2],emit(x[3],env)]
   elif op=='get':out=['get',emit(x[1],env),emit(x[2],env)]
   elif op=='length':out=['length',emit(x[1],env)]
   elif op=='analysis':
    subj=emit(x[1],env);out=['case_of',subj,x[2],[[j,emit(a,dict(env,**{b:name+'.'+sid+'.b'+str(k)}) if b else env)] for k,(j,b,a) in enumerate(x[3])],None if x[4] is None else emit(x[4],env)]
   else:raise ValueError(x)
   sites[sid]=out;return sid
  if rules is None:root=emit(body,{p:name+'.'+p for p in ps});defs[name]=dict(parameters=ps,root=root,sites=sites)
  else:
   out=[]
   for j,(pat,b,vs) in enumerate(rules):out.append(dict(patterns=pat,body=emit(b,{p:name+'.r'+str(j)+'.'+p for p in vs})))
   defs[name]=dict(parameters=ps,rules=out,sites=sites)
 def exp(k,kind=None):
  j=r.randrange(k);v=V('p'+str(j));t=r.randrange(12) if kind is None else kind
  if t==0:return v
  if t==1:return N(r.randrange(10))
  if t==2:flags.add('add');return Prim('add',V('p0'),N(r.randrange(5)))
  if t==3:flags.add('sub');return Prim('sub',v,N(r.randrange(5)))
  if t==4:flags.add('tuple');return Tuple(v,V('p0'))
  if t==5:flags.add('case');return Case('truth',1,v)
  if t==6:flags.add('length');return Len(Tuple(v,N(0),V('p0')))
  if t==7:flags.add('get-inside');return Get(Tuple(v,V('p0')),N(1))
  if t==8:flags.add('get-outside');return Get(Tuple(v),N(2))
  if t==9:flags.add('let-init');return Let('x',Tuple(v,N(1)),Len(V('x')))
  if t==10:flags.add('non-tail-call');return Call('h',v)
  flags.add('shared-child');return ('shared','add',V('p0'))
 for j,k in enumerate(ar):
  target=(j+1)%s;args=[Prim('sub',V('p0'),N(1))]+[exp(k) for _ in range(ar[target]-1)]
  # Some unequal arity and genuine argument swap/permutation; keep p0 countdown first.
  if k>=3 and ar[target]>=3 and (i+j)%7==0:args[1:3]=[V('p2'),V('p1')];flags.add('swap')
  tail=Call('f'+str(target),*args);base=exp(k)
  if (i+j)%5==0:
   tail=Let('saved',Tuple(V('p0'),N(j)),tail);flags.add('tail-let-unread')
  if (i+j)%5==1:
   # New binding is actually an argument; requires staging before freeing.
   if ar[target]>1:args[-1]=V('saved');tail=Let('saved',exp(k),Call('f'+str(target),*args));flags.add('tail-let-read')
  if (i+j)%7==2:
   tail=Ana(Case('truth',1,V('p0')),'truth',((0,None,N(0)),(1,'payload',tail)),None);flags.add('tail-branch')
  if (i+j)%7==3:
   tail=Ana(Case('truth',1,N(0)),'truth',((0,None,N(0)),),tail);flags.add('tail-else')
  # Base outside-subject analysis only in whole result, not a primitive operand.
  if (i+j)%9==0:base=Ana(N(1),'truth',((0,None,N(2)),(1,None,N(3))),None);flags.add('outside-analysis')
  expr=Ana(Prim('compare',V('p0'),N(0)),'order',((0,None,N(0)),(1,None,base),(2,None,tail)))
  ps=['p'+str(a) for a in range(k)];name='f'+str(j)
  if (i+j)%4==0:
   # First head cannot match natural countdown; second all-variable head, complete admission.
   bad=[['con','truth',1,[]]]+[['var','unused'+str(a)]for a in range(1,k)];ok=[['var',a]for a in ps]
   mkdef(name,ps,None,[(bad,N(99),['unused'+str(a) for a in range(1,k)]),(ok,expr,ps)]);flags.add('ruled')
  else:mkdef(name,ps,expr)
 if 'non-tail-call' in flags:mkdef('h',['q'],V('q'))
 mkdef('main',['n'],Call('f0',V('n'),*[N(r.randrange(10)) for _ in range(ar[0]-1)]))
 doc=dict(batch='DOT0380',start=f'g{i:04}',context=dict(admission='demo',admission_map='map',build='dot-linux-reference',descriptors=dict(canonical='K0',hash='H0',profile='a4-live'),export='b',program='mutual-tail-cycles',scope='serial-root',schedule='no-external-interruption'),pool=pool,admissions={'input':lab(turns)},offered=['input'],grant={'W':10000000,'C':10000000,'L':10000000},declarations=[],program=dict(entry='main',definitions=defs),selection=['main','entry',1],builtin_pool=['empty','none'])
 return dict(key=doc['start'],index=i,cycle=s,turns=turns,arity=ar,features=sorted(flags),doc=doc)
if __name__=='__main__':
 with (P/'DRAW.jsonl').open('x') as f:
  for i in range(3000):f.write(enc(make(i)).decode())
 print('3000 drawn',sha((P/'DRAW.jsonl').read_bytes()),flush=True)
