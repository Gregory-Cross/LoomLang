"""Exact E4 Ramsey graph and Lean constructor graph, no evaluator dependency."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def P(op,a,b):return ('prim',op,a,b)
def C(f,*a):return ('call',f,*a)
def G(x,i):return ('get',x,i)
def L(x):return ('len',x)
def T(v,a,b):return ('let',v,a,b)
def B(x,a,b):return ('if',x,a,b)
def cmp(a,b,yes):return ('compareCase',a,b,tuple(yes))
def eq(a,b):return C('eq',a,b)
def lt(a,b):return C('lt',a,b)
def add(a,b):return P('add',a,b)
def sub(a,b):return P('sub',a,b)
def band(a,b):return P('and',a,b)
def bor(a,b):return P('or',a,b)
def bxor(a,b):return P('xor',a,b)
def shr(a,b):return P('shr',a,b)
def shl(a,b):return P('shl',a,b)
def bit(a,b):return C('bit',a,b)
def guard(x,b):return B(x,b,0)
def guards(xs,b,fail=0):
 for x in reversed(xs):b=B(x,b,fail)
 return b
def bind(xs,b):
 for v,a in reversed(xs):b=T(v,a,b)
 return b
NO=('lit','bad');YES=('lit','yes')
def defs():
 d=[('eq',['a','b'],cmp('a','b',[1])),('lt',['a','b'],cmp('a','b',[0])),
    ('bit',['a','i'],band(shr('a','i'),1)),
    ('neighbors',['n','row','mode'],B(eq('mode',0),'row',bxor(sub(shl(1,'n'),1),'row')))]
 d += [('sym',['rows','n','i','j'],B(lt('j','n'),guard(eq(bit(G('rows','i'),'j'),bit(G('rows','j'),'i')),C('sym','rows','n','i',add('j',1))),1)),
       ('validRows',['rows','n','i'],B(lt('i','n'),guards([lt(G('rows','i'),shl(1,'n')),eq(bit(G('rows','i'),'i'),0),C('sym','rows','n','i',0)],C('validRows','rows','n',add('i',1))),1))]
 skip=C('search','rows','n','k',add('i',1),'mask','w','mode')
 incl=C('search','rows','n',sub('k',1),add('i',1),band('mask',C('neighbors','n',G('rows','i'),'mode')),bor('w',shl(1,'i')),'mode')
 body=B(eq('k',0),add('w',1),B(lt('i','n'),B(lt(sub('n','i'),'k'),0,B(eq(shr('mask','i'),0),0,B(eq(bit('mask','i'),1),T('found',incl,B(eq('found',0),skip,'found')),skip))),0))
 d.append(('search',['rows','n','k','i','mask','w','mode'],body))
 found=T('all',sub(shl(1,'n'),1),T('cl',C('search','rows','n','s',0,'all',0,0),B(eq('cl',0),T('ind',C('search','rows','n','t',0,'all',0,1),B(eq('ind',0),YES,('cas','ramsey',2,sub('ind',1)))),('cas','ramsey',1,sub('cl',1)))))
 main=B(eq(L('x'),4),bind([(a,G('x',i)) for i,a in enumerate(('n','s','t','rows'))],guards([eq(L('rows'),'n'),lt(0,'s'),lt(0,'t'),C('validRows','rows','n',0)],found,NO)),NO)
 d.append(('main',['x'],main));return d
def graph():
 pool={f'n{i}':i for i in range(5)};pool.update(empty=['tuple',[]],bad=['case','truth',2,0,'empty'],yes=['case','ramsey',3,0,'empty'])
 result={}
 for name,args,body in defs():
  sites={}
  def go(x,env):
   s='s'+str(len(sites));sites[s]=None
   q=lambda y:go(y,env)
   if isinstance(x,int):a=['literal',f'n{x}']
   elif isinstance(x,str):a=['local',env[x]]
   elif x[0]=='lit':a=['literal',x[1]]
   elif x[0]=='prim':a=['prim',x[1],[q(x[2]),q(x[3])]]
   elif x[0]=='call':a=['call',x[1],[q(y) for y in x[2:]]]
   elif x[0]=='get':a=['get',q(x[1]),q(x[2])]
   elif x[0]=='len':a=['length',q(x[1])]
   elif x[0]=='let':a=['let',q(x[2]),go(x[3],{**env,x[1]:name+'.'+s})]
   elif x[0]=='compareCase':a=['case_of',q(P('compare',x[1],x[2])),'order',[[i,q(1)] for i in x[3]],q(0)]
   elif x[0]=='if':a=['case_of',q(P('compare',x[1],1)),'order',[[1,q(x[2])]],q(x[3])]
   elif x[0]=='cas':a=['case',x[1],x[2],q(x[3])]
   else:raise ValueError(x)
   sites[s]=a;return s
  root=go(body,{a:name+'.'+a for a in args})
  result[name]={'parameters':args,'root':root,'sites':sites}
 return {'declarations':[['ramsey',3]],'builtin_pool':[],'pool':pool,'program':{'entry':'main','definitions':result}}
def lean(p):
 ds=p['program']['definitions'];names=list(ds);pool=p['pool'];q=json.dumps;ops={'and':'band','or':'bor','xor':'bxor'};out=['import Shelf4.Prim','namespace LoomE4.RamseyGenerated','set_option maxRecDepth 100000','set_option maxHeartbeats 20000000']
 def value(l):
  v=pool[l]
  if isinstance(v,int):return f'(.nat {v})'
  if v[0]=='tuple':return '(.tuple ['+', '.join(value(x) for x in v[1])+'])'
  return f'(.case ⟨{q(v[1])},{v[2]}⟩ {v[3]} {value(v[4])})'
 def tr(name,s,env,seen):
  assert s not in seen;seen.add(s);x=ds[name]['sites'][s];at='⟨'+q(name)+','+q(s)+'⟩'
  def e(t,ee=env):return tr(name,t,ee,seen)
  if x[0]=='literal':v=f'lit {at} {value(x[1])}'
  elif x[0]=='local':v=f'loc {at} {env.index(x[1])}'
  elif x[0]=='prim':v=f'prim {at} .{ops.get(x[1],x[1])} {e(x[2][0])} {e(x[2][1])}'
  elif x[0]=='call':v=f'call {at} {names.index(x[1])} ['+', '.join(e(y) for y in x[2])+']'
  elif x[0]=='get':v=f'get {at} {e(x[1])} {e(x[2])}'
  elif x[0]=='length':v=f'len {at} {e(x[1])}'
  elif x[0]=='let':v=f'letIn {at} {e(x[1])} {e(x[2],[name+"."+s]+env)}'
  elif x[0]=='case_of':
   ar='['+', '.join(f'({j},{e(t,[name+"."+s+".b"+str(i)]+env)})' for i,(j,t) in enumerate(x[3]))+']'
   v=f'caseOf {at} {e(x[1])} order {ar} (some {e(x[4])})'
  elif x[0]=='case':v=f'cas {at} ⟨{q(x[1])},3⟩ {x[2]} {e(x[3])}'
  else:raise ValueError(x)
  return '(.'+v+')'
 for name,d in ds.items():
  seen=set();body=tr(name,d['root'],[name+'.'+x for x in d['parameters']],seen);assert seen==set(d['sites'])
  out.append(f'def body_{name} : Expr := {body}');out.append(f'def def_{name}: Def := ⟨{q(name)},{len(d["parameters"])},.plain body_{name}⟩')
 out.append('def program : Program := ⟨[⟨"ramsey",3⟩],['+','.join('def_'+x for x in names)+'],'+str(names.index('main'))+'⟩')
 for i,name in enumerate(names):out.append(f'theorem {name}_value (vs:List Value) : program.value {i} vs=ev program.value vs body_{name} := value_plain (d:=def_{name}) rfl rfl')
 out.append('end LoomE4.RamseyGenerated');return '\n'.join(out)+'\n'
if __name__=='__main__':
 p=graph();(ROOT/'program.json').write_text(json.dumps(p,indent=2)+'\n');(ROOT/'Program.lean').write_text(lean(p));print(len(defs()),sum(len(x['sites']) for x in p['program']['definitions'].values()))
