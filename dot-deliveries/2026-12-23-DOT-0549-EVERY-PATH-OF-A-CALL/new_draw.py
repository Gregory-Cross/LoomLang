'''New independent panel (NOT 0545's 300 programs). Structurally varied tail/normal calls and E4 forms.''' 
import random

def make(seed):
 rng=random.Random(seed);arity={'d':1,'f':rng.randrange(1,6),'g':rng.randrange(1,7),'h':1};defs={}
 for f in arity:
  sites={};ps=[f'p{i}' for i in range(arity[f])]
  rules= f!='d' and rng.randrange(4)==0
  scope=[f'{f}.r0.{x}' if rules else f'{f}.{x}' for x in ps]
  def add(*x):n='s'+str(len(sites));sites[n]=list(x);return n
  def local(k=0):return add('local',scope[k%len(scope)])
  def lit(k):return add('literal',k)
  def call(g):return add('call',g,[local(rng.randrange(len(scope))) if rng.randrange(3) else lit('one') for _ in range(arity[g])])
  target=rng.choice([g for g in arity if g!=f]);pattern=rng.randrange(6)
  if f=='d':target=rng.choice(['f','g','h'])
  if pattern==0:root=call(target)
  elif pattern==1:root=add('let',call(rng.choice(list(arity))),call(target))
  elif pattern==2:root=add('case_of',add('prim','compare',[local(),lit('zero')]),'order',[[2,call(target)]],local())
  elif pattern==3:root=add('case_of',lit('none'),'option',[[0,call(target)],[1,call(rng.choice(list(arity)))]],None)
  elif pattern==4:root=add('tuple',[call(target),local()])
  else:root=add('let',add('prim',rng.choice(['mul','and','xor','shr']),[local(),lit('one')]),add('case_of',lit('none'),'option',[[0,call(target)]],call(rng.choice(list(arity)))))
  defs[f]=dict(parameters=ps,sites=sites,**({'rules':[dict(patterns=[['var',x] for x in ps],body=root)]} if rules else {'root':root}))
 return dict(admissions={'h':'two'},batch='D0549',builtin_pool=['e','none'],context=dict(admission='A0',admission_map='M0',build='B0',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P'+str(seed),schedule='no-external-interruption',scope='serial-root'),declarations=[],grant=dict(W=30000,C=30000),offered=['h'],pool=dict(e=['tuple',[]],none=['case','option',2,0,'e'],zero=0,one=1,two=2),program=dict(entry='d',definitions=defs),selection=['d','entry',1],start='new'+str(seed))
