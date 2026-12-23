"""Independent exact E3 term-price interpreter and source graph builder for the 30 rule audit."""
import json,copy,collections
from pathlib import Path
P=Path(__file__).resolve().parent
r=(1,0);zero=(0,0)
def plus(*q):return tuple(sum(v[i]for v in q)for i in (0,1))
def times(k,q):return tuple(k*v for v in q)
def diff(a,b):return tuple(x-y for x,y in zip(a,b))
def bits(x):return max(1,x.bit_length())
def h(x):return bits(x)if type(x)is int else 1
def A(x,y):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2));return a+b+3*(m+1)+4*p,bits(x+y)
def S(x,y):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2));return 2*a+b+2*(m+1)+4*p,bits(max(x-y,0))
def K(x,y):
 if type(x)is not int or type(y)is not int:return h(x)+h(y)+1,0
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2));return a+b+4+4*p+(2*m if a==b else 0),2
def T(xs):return sum(map(h,xs))+len(xs)+1,len(xs)+1
def G(i):return 2+bits(i),0
def length(j):return 1+bits(j),bits(j)
def tv(*xs):return('T',tuple(xs))
def cv(c,j,v):return('C',c,j,v)
EMPTY=tv();NONE=cv('option',0,EMPTY);EQ=cv('order',1,EMPTY)
def lit(x):return ('lit',x)
def local(x):return('local',x)
def add(x,y):return('prim','add',x,y)
def sub(x,y):return('prim','sub',x,y)
def cmp(x,y):return('prim','compare',x,y)
def dup(op,x):return('dup',op,x)
def tup(*xs):return('tuple',xs)
def get(x,i):return('get',x,i)
def lng(x):return('length',x)
def let(x,a,b):return('let',x,a,b)
def call(f,*xs):return('call',f,xs)
def make(c,j,x):return('case',c,j,x)
def choose(x,c,arms,e=None):return('choose',x,c,tuple(arms),e)
def fn(params,x):return {'params':tuple(params),'body':x}
def nofit():return {'params':('p',),'rules':((('con','option',1,('var','x')),local('x')),)}
class Failure(Exception):pass
def render(x):
 if type(x)is int:return str(x)
 if x[0]=='T':return '⟨'+','.join(map(render,x[1]))+'⟩'
 return x[1]+'.'+str(x[2])+'('+render(x[3])+')'
def value(x):return x if type(x)is int else render(x)
def model(term,defs=None,arg=0,entry=True):
 defs=defs or{};cost=[0,0];events=collections.Counter();steps=0
 def pay(kind,q):
  nonlocal steps
  steps+=1
  if steps>10000:raise RuntimeError('model event cap')
  cost[0]+=q[0];cost[1]+=q[1];events[kind]+=1
 def match(p,x,env):
  if p[0]=='var':env[p[1]]=x;return True
  return type(x)is tuple and x[:3]==('C',p[1],p[2])and (x[3]==EMPTY if len(p)==3 else match(p[3],x[3],env))
 def ev(t,e):
  k=t[0]
  if k=='lit':pay(k,r);return t[1]
  if k=='local':pay(k,r);return e[t[1]]
  if k=='let':a=ev(t[2],e);return ev(t[3],{**e,t[1]:a})
  if k in ('prim','dup'):
   x=ev(t[2],e);y=ev(t[2]if k=='dup'else t[3],e);op=t[1]
   if type(x)is not int or type(y)is not int:pay(op,(h(x)+h(y)+1,0));return NONE
   if op=='add':pay(op,A(x,y));return x+y
   if op=='sub':pay(op,S(x,y));return max(0,x-y)
   pay(op,K(x,y));return cv('order',0 if x<y else 1 if x==y else 2,EMPTY)
  if k=='tuple':
   xs=tuple(ev(x,e)for x in t[1]);pay(k,T(xs));return tv(*xs)
  if k=='length':
   x=ev(t[1],e)
   if type(x)is tuple and x[0]=='T':pay(k,length(len(x[1])));return len(x[1])
   pay(k,(h(x)+1,0));return NONE
  if k=='get':
   x=ev(t[1],e);i=ev(t[2],e)
   if type(x)is tuple and x[0]=='T'and type(i)is int and i<len(x[1]):pay(k,G(i));return x[1][i]
   pay(k,(h(x)+h(i)+1,0));return NONE
  if k=='case':
   x=ev(t[3],e);pay(k,(h(x)+2,2));return cv(t[1],t[2],x)
  if k=='choose':
   x=ev(t[1],e)
   if type(x)is not tuple or x[0]!='C'or x[1]!=t[2]:return NONE
   for j,var,b in t[3]:
    if j==x[2]:return ev(b,{**e,var:x[3]})
   return ev(t[4],e)
  if k=='call':
   xs=[ev(x,e)for x in t[2]];f=defs[t[1]];pay(k,r)
   if 'body'in f:return ev(f['body'],dict(zip(f['params'],xs,strict=True)))
   for p,b in f['rules']:
    a={}
    if match(p,xs[0],a):return ev(b,a)
   raise Failure(t[1],xs)
  raise ValueError(t)
 try:
  if entry:pay('entry',r)
  x=ev(term,{'p':arg});v={'result':value(x)}
 except Failure as f:v={'failure':{'held':[],'payload':{'definition':f.args[0],'arguments':[value(x)for x in f.args[1]]}}}
 return {'terminal':v,'price':list(cost),'events':dict(events),'paid_events':steps}
def compile_doc(key,t,defs=None,arg=0):
 defs=defs or{};pool={};known={}
 def intern(v):
  if v in known:return known[v]
  if type(v)is int:w=v
  elif v[0]=='T':w=['tuple',[intern(x)for x in v[1]]]
  else:w=['case',v[1],{'option':2,'order':3,'truth':2,'c':2}[v[1]],v[2],intern(v[3])]
  label='v'+str(len(pool));pool[label]=w;known[v]=label;return label
 empty=intern(EMPTY);none=intern(NONE);off=intern(arg);out={}
 def df(d,desc):
  sites={};row={'parameters':list(desc['params']),'sites':sites}
  def go(x,env):
   s='s'+str(len(sites));sites[s]=None;k=x[0];E=lambda a:go(a,env)
   if k=='lit':n=['literal',intern(x[1])]
   elif k=='local':n=['local',env[x[1]]]
   elif k=='let':n=['let',E(x[2]),go(x[3],{**env,x[1]:d+'.'+s})]
   elif k=='prim':n=['prim',x[1],[E(x[2]),E(x[3])]]
   elif k=='dup':a=E(x[2]);n=['prim',x[1],[a,a]]
   elif k=='tuple':n=['tuple',[E(a)for a in x[1]]]
   elif k in ('get','length'):n=[k,*[E(a)for a in x[1:]]]
   elif k=='case':n=['case',x[1],x[2],E(x[3])]
   elif k=='choose':n=['case_of',E(x[1]),x[2],[[j,go(b,{**env,v:d+'.'+s+'.b'+str(i)})]for i,(j,v,b)in enumerate(x[3])],None if x[4] is None else E(x[4])]
   elif k=='call':n=['call',x[1],[E(a)for a in x[2]]]
   else:raise ValueError(x)
   sites[s]=n;return s
  if 'body'in desc:row['root']=go(desc['body'],{a:d+'.'+a for a in desc['params']})
  else:
   row['rules']=[]
   def pat(x,env,i):
    if x[0]=='var':env[x[1]]=d+'.r'+str(i)+'.'+x[1];return list(x)
    return ['con',x[1],x[2],[]if len(x)==3 else [pat(x[3],env,i)]]
   for i,(p,x)in enumerate(desc['rules']):
    en={};patx=pat(p,en,i);row['rules'].append({'patterns':[patx],'body':go(x,en)})
  return row
 out['main']=df('main',fn(('p',),t))
 out.update({d:df(d,f)for d,f in defs.items()})
 return {'batch':'dot0405-audit','start':key,'context':{'admission':'K0','admission_map':'M0','build':'H0','descriptors':{'canonical':'E3','hash':'e72c0d21614c333e4a4f9c92c7f45d6eea9b1cce69246ea524d5b57d4b45e72e','profile':'a3b-pair'},'export':'b','program':key,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':off},'offered':['h'],'grant':{'W':10000,'C':10000},'declarations':[['c',2]],'program':{'entry':'main','definitions':out},'selection':['main','entry',1],'builtin_pool':[empty,none]}
PANEL=[]
def test(n,kind,old,new,delta=None,*,fo=None,fn_=None,arg=0,explanation=''):
 key=f'{n:02}-{kind}';a=model(old,fo,arg);b=model(new,fn_,arg);d=diff(a['price'],b['price'])
 if delta is not None:assert d==tuple(delta),(key,a,b,delta,d)
 if kind.startswith('in'):assert a['terminal']==b['terminal'] and 'result'in a['terminal'],(key,a,b)
 PANEL.append({'row':n,'case':kind,'key':key,'explanation':explanation,'old_doc':compile_doc(key+'-old',old,fo,arg),'new_doc':compile_doc(key+'-new',new,fn_,arg),'old':a,'new':b,'delta_formula':delta,'delta_model':d})
l=lit;v=local
fail=call('bad',l(0));bad={'bad':nofit()}
two=add(l(0),l(0));q2=plus(r,r,A(0,0))
# Boundary witnesses: minimal local shapes in stated role, no global minimality claim.
test(1,'in',let('x',l(1),v('x')),l(1),r);test(1,'out',let('x',l(1),l(2)),l(1),explanation='body not fresh binder')
test(2,'in',let('x',two,l(1)),l(1),q2);test(2,'out',let('x',fail,l(1)),l(1),fo=bad,fn_=bad,explanation='terminating failure not total')
test(3,'in',let('x',l(1),tup(v('x'),v('x'))),tup(l(1),l(1)),r)
test(3,'out',let('x',two,tup(v('x'),v('x'))),tup(two,two),diff(times(2,r),q2),explanation='non-atomic y')
test(4,'in',call('f',l(1)),l(1),(2,0),fo={'f':fn(('p',),v('p'))})
test(4,'out',call('f',l(1)),l(1),fo={'f':fn(('p',),l(2))},explanation='not identity')
test(5,'in',call('f',two),l(1),plus(q2,r),fo={'f':fn(('p',),l(1))})
test(5,'out',call('f',fail),l(1),fo={**bad,'f':fn(('p',),l(1))},explanation='removed failure')
test(6,'in',call('f',l(1),l(2)),let('p',l(1),let('q',l(2),tup(v('p'),v('q')))),r,fo={'f':fn(('p','q'),tup(v('p'),v('q')))})
test(6,'out',call('f',l(1),l(2)),let('q',l(1),let('p',l(2),tup(v('p'),v('q')))),r,fo={'f':fn(('p','q'),tup(v('p'),v('q')))},explanation='wrong ordered binding')
test(7,'in',call('f',two),two,(2,0),fo={'f':fn(('p',),v('p'))})
test(7,'out-k2',call('f',two),add(two,two),diff((3,0),q2),fo={'f':fn(('p',),dup('add',v('p')))},explanation='one written read, two dynamic positions')
pbody=choose(l(NONE),'option',((1,'u',v('p')),),l(5))
test(7,'out-k0',call('f',cmp(l(0),l(0))),choose(l(NONE),'option',((1,'u',cmp(l(0),l(0))),),l(5)),plus(r,r,r,K(0,0)),fo={'f':fn(('p',),pbody)},explanation='one written read unreachable')
test(8,'in-k2',call('f',tup()),tup(tup(),tup()),diff((3,0),T(())),fo={'f':fn(('p',),tup(v('p'),v('p')))})
test(8,'out',call('f',fail),l(1),fo={**bad,'f':fn(('p',),l(1))},explanation='failure dropped at k=0')
test(9,'in',tup(two,two),let('x',two,tup(v('x'),v('x'))),diff(q2,(2,0)))
test(9,'out',tup(l(1),l(2)),let('x',l(1),tup(v('x'),v('x'))),explanation='unequal content')
test(10,'in',tup(two,l(1),two,two),let('x',two,tup(v('x'),l(1),v('x'),v('x'))),diff(times(2,q2),(3,0)))
test(10,'out',tup(two,l(1),l(2),two),let('x',two,tup(v('x'),l(1),v('x'),v('x'))),explanation='unequal repeated site')
for n,op,side in [(11,add,0),(12,add,1),(13,sub,0)]:
 term=lambda x:op(x,l(0))if side==0 else op(l(0),x)
 price=A(1,0)if n==11 else A(0,1)if n==12 else S(1,0)
 test(n,'in',term(l(1)),l(1),plus(r,price));test(n,'out',term(l(EMPTY)),l(EMPTY),explanation='wrong kind')
test(14,'in',dup('sub',l(1)),l(0),plus(r,S(1,1)));test(14,'out',dup('sub',l(EMPTY)),l(0),explanation='equal compound not natural')
test(15,'in',sub(l(0),l(1)),l(0),plus(r,S(0,1)));test(15,'out',sub(l(0),l(EMPTY)),l(0))
test(16,'in',sub(add(l(1),l(2)),l(2)),l(1),plus(times(2,r),A(1,2),S(3,2)));test(16,'out',sub(add(l(1),l(2)),l(1)),l(1),explanation='y occurrences unequal')
test(17,'in',add(sub(l(1),l(1)),l(1)),l(1),plus(times(2,r),S(1,1),A(0,1)));test(17,'out',add(sub(l(0),l(1)),l(1)),l(0),explanation='x<y')
def r18(x,y,z):return diff(plus(S(x,y),S(max(x-y,0),z)),plus(A(y,z),S(x,y+z)))
def r19(x,y,z):return diff(plus(A(x,y),A(x+y,z)),plus(A(y,z),A(x,y+z)))
for n,op,F in [(18,sub,r18),(19,add,r19)]:
 for label,x,y,z in [('in-zero',0,0,0),('in-width',1,1,0),('in-tradeoff',8,2,6)]:
  test(n,label,op(op(l(x),l(y)),l(z)),op(l(x),add(l(y),l(z))),F(x,y,z))
 test(n,'out',op(op(l(EMPTY),l(0)),l(0)),op(l(EMPTY),add(l(0),l(0))),explanation='natural-width formula inapplicable')
test(20,'in',sub(l(1),l(1)),l(0),plus(r,S(1,1)));test(20,'out',sub(l(1),l(0)),l(0))
test(21,'in',dup('compare',l(1)),l(EQ),plus(r,K(1,1)));test(21,'out',dup('compare',l(EMPTY)),l(EQ))
test(22,'in',cmp(l(0),l(1)),l(cv('order',0,EMPTY)),plus(r,K(0,1)));test(22,'out',cmp(l(1),l(1)),l(cv('order',0,EMPTY)))
for label,x,y in [('in',0,0),('out-wrong-kind',EMPTY,0)]:
 e=cmp(l(x),l(y));q=plus(r,r,K(x,y));test(23,label,tup(e,e,e),let('x',e,tup(v('x'),v('x'),v('x'))),diff(times(2,q),times(3,r)))
e=cmp(l(0),l(1));q=plus(r,r,K(0,1))
for label,x in [('in',NONE),('out-other-kind',0)]:
 old=choose(l(x),'option',((0,'u',e),(1,'v',e)),None);new=let('o',e,choose(l(x),'option',((0,'u',v('o')),(1,'v',v('o'))),None))
 test(24,label,old,new,(-1,0)if label=='in'else times(-1,q))
test(25,'in-empty',lng(tup()),l(0),diff(plus(T(()),length(0)),r));test(25,'out',lng(tup(fail)),l(1),fo=bad,fn_=bad)
test(26,'in',get(tup(l(1),l(2)),l(1)),l(2),plus(r,T((1,2)),r,G(1)))
test(26,'out-index',get(tup(l(1)),l(1)),l(1),explanation='index absent; hypothetical field rewrite invalid')
test(27,'in',get(tup(l(1)),l(1)),l(NONE),plus(r,T((1,)),G(1)))
test(27,'out',get(tup(l(1)),l(0)),l(NONE))
test(28,'in',choose(make('option',1,l(1)),'option',((1,'x',v('x')),),l(2)),let('x',l(1),v('x')),(3,2))
test(28,'out',choose(make('option',0,l(1)),'option',((1,'x',v('x')),),l(2)),let('x',l(1),v('x')))
for m in (0,1,2):
 oldbody=l(1)if m==0 else get(v('p'),l(0))if m==1 else dup('add',get(v('p'),l(0)))
 newbody=l(1)if m==0 else v('x')if m==1 else dup('add',v('x'))
 test(29,'in'if m==1 else 'out-m'+str(m),call('f',tup(l(1))),call('f2',l(1)),plus(T((1,)),times(m,plus(r,G(0)))),fo={'f':fn(('p',),oldbody)},fn_={'f':fn(('p',),oldbody),'f2':fn(('x',),newbody)})
# Loop family. n is initial countdown; n_e and J kept separate.
def loop_pair(n,mode='ordinary',nonatom=False):
 # e(a) calls alpha with one read and paid call and two body reads ⇒ 4/0.
 E=lambda x:call('alpha',x);alpha=fn(('p',),let('x',v('p'),v('x')))
 def body(new):
  Euse=v('e')if new else E(v('a'));args=(sub(v('n'),l(1)),v('a'),add(v('s'),Euse))+((v('e'),)if new else ())
  recurse=call('loop',*args)
  if mode=='some':
   skip=call('loop',sub(v('n'),l(1)),v('a'),v('s'),*((v('e'),)if new else()))
   recurse=choose(cmp(v('n'),l(1)),'order',((2,'u',recurse),),skip)
  base=add(v('s'),Euse)if mode=='last'else v('s')
  return choose(cmp(v('n'),l(0)),'order',((0,'z',v('s')),(1,'x',base),(2,'y',recurse)),None)
 a=add(v('p'),l(0))if nonatom else l(1)
 old=call('loop',l(n),a,l(0));new=call('loop',l(n),l(1),l(0),E(l(1)))
 if nonatom:new=let('x',a,call('loop',l(n),v('x'),l(0),E(v('x'))))
 return old,new,{'loop':fn(('n','a','s'),body(False)),'alpha':alpha},{'loop':fn(('n','a','s','e'),body(True)),'alpha':alpha}
for initial,mode,x in ((0,'ordinary',False),(1,'ordinary',False),(2,'ordinary',False),(3,'ordinary',False),(2,'ordinary',True),(1,'last',False),(3,'some',False)):
 a,b,fo,fn_=loop_pair(initial,mode,x);ne=initial+(mode=='last')-(1 if mode=='some'and initial>0 else 0);J=initial
 delta=diff(times(ne-1,(4,0)),times(ne+J+int(x),r))
 test(30,('in'if ne>=1 else 'out-zero')+f'-{initial}-{mode}'+('-bound'if x else ''),a,b,delta,fo=fo,fn_=fn_,arg=1,explanation=f'n_e={ne}, J={J}, extra reads x={int(x)}')
if __name__=='__main__':
 (P/'R1-FORMULA-PANEL.json').write_text(json.dumps(PANEL,ensure_ascii=False,separators=(',',':'))+'\n')
 print('rows',len(PANEL),'distinct',len({x['row']for x in PANEL}),'inside',sum(x['case'].startswith('in')for x in PANEL),'outside',sum(x['case'].startswith('out')for x in PANEL))
