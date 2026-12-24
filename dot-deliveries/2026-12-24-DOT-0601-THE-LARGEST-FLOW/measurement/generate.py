"""Generate exact finite source graph and Lean constructor graph from one tiny DSL."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def prim(op,a,b):return ('prim',op,a,b)
def call(f,*a):return ('call',f,*a)
def get(x,n):return ('get',x,n)
def length(x):return ('length',x)
def let(v,x,b):return ('let',v,x,b)
def tup(*x):return ('tuple',*x)
def cond(x,y,z):return ('if',x,y,z)
def cmp(a,b,yes):return ('cmp',a,b,tuple(yes))
def eq(a,b):return call('eq',a,b)
def lt(a,b):return call('lt',a,b)
def le(a,b):return call('le',a,b)
def plus(a,b):return prim('add',a,b)
def sub(a,b):return prim('sub',a,b)
def shl(a,b):return prim('shl',a,b)
def shr(a,b):return prim('shr',a,b)
def band(a,b):return prim('and',a,b)
def bit(c,i):return call('bit',c,i)
def all_(xs,yes=1):
 for x in reversed(xs):yes=cond(x,yes,0)
 return yes
def common():
 return [
 ('eq',['a','b'],cmp('a','b',[1])),
 ('lt',['a','b'],cmp('a','b',[0])),
 ('le',['a','b'],cmp('a','b',[0,1])),
 ('bit',['c','i'],band(shr('c','i'),1)),
 ('edgeOK',['e','n'],all_([eq(length('e'),4),lt(get('e',0),'n'),lt(get('e',1),'n'),le(get('e',3),get('e',2))])),
 ('allEdges',['E','k','n'],cond(eq('k',0),1,let('j',sub('k',1),cond(call('edgeOK',get('E','j'),'n'),call('allEdges','E','j','n'),0)))),
 ('cutSum',['E','k','cut','a'],cond(eq('k',0),'a',let('j',sub('k',1),let('e',get('E','j'),let('d',cond(eq(bit('cut',get('e',0)),1),cond(eq(bit('cut',get('e',1)),0),get('e',2),0),0),call('cutSum','E','j','cut',plus('a','d'))))))),
 ('checkOne',['out','in','i','s','t','v'],cond(eq('i','s'),eq('out',plus('in','v')),cond(eq('i','t'),eq('in',plus('out','v')),eq('out','in'))))]
def direct():
 return common()+[
 ('sum',['E','k','i','p','a'],cond(eq('k',0),'a',let('j',sub('k',1),let('e',get('E','j'),let('d',cond(eq(get('e','p'),'i'),get('e',3),0),call('sum','E','j','i','p',plus('a','d'))))))),
 ('allBalance',['E','m','k','s','t','v'],cond(eq('k',0),1,let('i',sub('k',1),cond(call('checkOne',call('sum','E','m','i',0,0),call('sum','E','m','i',1,0),'i','s','t','v'),call('allBalance','E','m','i','s','t','v'),0)))),
 ('verify',['n','s','t','E','m','cut','v'],all_([call('allEdges','E','m','n'),call('allBalance','E','m','n','s','t','v'),eq(call('cutSum','E','m','cut',0),'v')])),
 main()]
def main():
 b=all_([lt('s','n'),lt('t','n'),prim('xor',eq('s','t'),1),eq('v','v'),eq('m','m'),lt('cut',shl(1,'n')),eq(bit('cut','s'),1),eq(bit('cut','t'),0)],call('verify','n','s','t','E','m','cut','v'))
 b=let('m',length('E'),b)
 for j,x in reversed(list(enumerate(['n','s','t','E','cut','v']))):b=let(x,get('x',j),b)
 return ('main',['x'],cond(eq(length('x'),6),b,0))
def update():
 # Immutable nested tuple list: each node [out,in,tail]. One edge walk,
 # update each endpoint (including self loop twice), copy visited prefixes.
 return common()+[
 ('zeros',['n'],cond(eq('n',0),tup(),tup(0,0,call('zeros',sub('n',1))))),
 ('inc',['a','i','p','f'],cond(eq('i',0),
    cond(eq('p',0),tup(plus(get('a',0),'f'),get('a',1),get('a',2)),tup(get('a',0),plus(get('a',1),'f'),get('a',2))),
    tup(get('a',0),get('a',1),call('inc',get('a',2),sub('i',1),'p','f')))),
 ('walk',['E','k','a'],cond(eq('k',0),'a',let('j',sub('k',1),let('e',get('E','j'),call('walk','E','j',call('inc',call('inc','a',get('e',0),0,get('e',3)),get('e',1),1,get('e',3))))))),
 ('checkAll',['a','i','n','s','t','v'],cond(eq('i','n'),1,cond(call('checkOne',get('a',0),get('a',1),'i','s','t','v'),call('checkAll',get('a',2),plus('i',1),'n','s','t','v'),0))),
 ('verify',['n','s','t','E','m','cut','v'],all_([call('allEdges','E','m','n'),call('checkAll',call('walk','E','m',call('zeros','n')),0,'n','s','t','v'),eq(call('cutSum','E','m','cut',0),'v')])),
 main()]
def graph(ds):
 pool={f'n{i}':i for i in range(7)};defs={}
 for name,args,body in ds:
  sites={}
  def go(x,env):
   s='s'+str(len(sites));sites[s]=None
   child=lambda y:go(y,env)
   if type(x)==int:r=['literal',f'n{x}']
   elif isinstance(x,str):r=['local',env[x]]
   elif x[0]=='prim':r=['prim',x[1],[child(x[2]),child(x[3])]]
   elif x[0]=='call':r=['call',x[1],[child(y) for y in x[2:]]]
   elif x[0]=='tuple':r=['tuple',[child(y) for y in x[1:]]]
   elif x[0]=='get':r=['get',child(x[1]),child(x[2])]
   elif x[0]=='length':r=['length',child(x[1])]
   elif x[0]=='let':r=['let',child(x[2]),go(x[3],{**env,x[1]:name+'.'+s})]
   elif x[0]=='cmp':
    a=child(prim('compare',x[1],x[2]));r=['case_of',a,'order',[[i,child(1)] for i in x[3]],child(0)]
   elif x[0]=='if':
    a=child(prim('compare',x[1],1));r=['case_of',a,'order',[[1,child(x[2])]],child(x[3])]
   else:raise ValueError(x)
   sites[s]=r;return s
  root=go(body,{a:name+'.'+a for a in args});defs[name]={'parameters':args,'root':root,'sites':sites}
 return {'declarations':[],'builtin_pool':[],'pool':pool,'program':{'entry':'main','definitions':defs}}
def lean(p):
 ds=p['program']['definitions'];names=list(ds);pool=p['pool'];ops={'and':'band','or':'bor','xor':'bxor'};out=['import Shelf4.Prim','namespace LoomE4.FlowGenerated','set_option maxRecDepth 100000','set_option maxHeartbeats 10000000']
 q=json.dumps
 def tr(name,s,env,seen):
  assert s not in seen;seen.add(s);x=ds[name]['sites'][s];a='⟨'+q(name)+','+q(s)+'⟩'
  def e(t,ee=env):return tr(name,t,ee,seen)
  if x[0]=='literal':v=f'lit {a} (.nat {pool[x[1]]})'
  elif x[0]=='local':v=f'loc {a} {env.index(x[1])}'
  elif x[0]=='prim':v=f'prim {a} .{ops.get(x[1],x[1])} {e(x[2][0])} {e(x[2][1])}'
  elif x[0]=='call':v=f'call {a} {names.index(x[1])} ['+', '.join(e(y) for y in x[2])+']'
  elif x[0]=='get':v=f'get {a} {e(x[1])} {e(x[2])}'
  elif x[0]=='length':v=f'len {a} {e(x[1])}'
  elif x[0]=='let':v=f'letIn {a} {e(x[1])} {e(x[2],[name+"."+s]+env)}'
  elif x[0]=='tuple':v=f'tup {a} ['+', '.join(e(y) for y in x[1])+']'
  elif x[0]=='case_of':
   ar='['+', '.join(f'({j},{e(t,[name+"."+s+".b"+str(i)]+env)})' for i,(j,t) in enumerate(x[3]))+']'
   v=f'caseOf {a} {e(x[1])} order {ar} (some {e(x[4])})'
  else:raise ValueError(x)
  return '(.'+v+')'
 for name,d in ds.items():
  seen=set();body=tr(name,d['root'],[name+'.'+a for a in d['parameters']],seen);assert seen==set(d['sites'])
  out.append(f'def body_{name} : Expr := {body}');out.append(f'def def_{name}: Def := ⟨{q(name)},{len(d["parameters"])},.plain body_{name}⟩')
 out.append('def program : Program := ⟨[],['+','.join('def_'+x for x in names)+'],'+str(names.index('main'))+'⟩')
 for i,name in enumerate(names):out.append(f'theorem {name}_value (vs:List Value) : program.value {i} vs=ev program.value vs body_{name} := value_plain (d:=def_{name}) rfl rfl')
 out.append('end LoomE4.FlowGenerated')
 return '\n'.join(out)+'\n'
if __name__=='__main__':
 for name,ds in [('program',direct()),('update',update())]:
  p=graph(ds);(ROOT/(name+'.json')).write_text(json.dumps(p,indent=2)+'\n')
  print(name,len(ds),sum(len(x['sites']) for x in p['program']['definitions'].values()))
  if name=='program':(ROOT/'Program.lean').write_text(lean(p))
