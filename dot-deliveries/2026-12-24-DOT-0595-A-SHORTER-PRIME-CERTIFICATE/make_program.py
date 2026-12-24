"""Proth checker, one modular power, existing binary power helpers retained."""
import json,sys
from pathlib import Path
old=json.loads(Path(sys.argv[1]).read_text())
defs={n:old['program']['definitions'][n] for n in ('mul','mmul','pow','powbin')}
def L(x):return ('local',x)
def N(x):return ('literal',('zero','one','two','three','four')[x])
def P(op,a,b):return ('prim',op,a,b)
def C(f,*args):return ('call',f,*args)
def G(x,i):return ('get',x,N(i))
def Len(x):return ('length',x)
def And(*xs):return xs[0] if len(xs)==1 else P('and',xs[0],And(*xs[1:]))
def If(c,yes,no):return ('if',c,yes,no)
def eq(a,b):return C('eq',a,b)
def lt(a,b):return C('lt',a,b)
def sub(a,b):return P('sub',a,b)
def make(name,params,tree):
 sites={}
 def add(x):
  t='s'+str(len(sites));sites[t]=None;op=x[0]
  if op=='local':row=['local',name+'.'+x[1]]
  elif op=='literal':row=['literal',x[1]]
  elif op=='prim':row=['prim',x[1],[add(x[2]),add(x[3])]]
  elif op=='call':row=['call',x[1],[add(a) for a in x[2:]]]
  elif op=='get':row=['get',add(x[1]),add(x[2])]
  elif op=='length':row=['length',add(x[1])]
  elif op=='if':row=['case_of',add(P('compare',x[1],N(1))),'order',[[1,add(x[2])]],add(x[3])]
  else:raise ValueError(op)
  sites[t]=row;return t
 root=add(tree);defs[name]={'parameters':params,'root':root,'sites':sites}
for name,j in [('eqResult',1),('ltResult',0)]:
 defs[name]={'parameters':['x'],'rules':[{'patterns':[['con','order',j,[]]],'body':'yes'},{'patterns':[['var','v']],'body':'no'}],'sites':{'yes':['literal','one'],'no':['literal','zero']}}
make('eq',['a','b'],C('eqResult',P('compare',L('a'),L('b'))))
make('lt',['a','b'],C('ltResult',P('compare',L('a'),L('b'))))
n,k,e,a,F=map(L,['n','k','e','a','F'])
make('strong',['n','a'],eq(C('pow',a,P('shr',sub(n,N(1)),N(1)),n),sub(n,N(1))))
make('gate',['n','k','e','a','F'],If(And(lt(N(0),e),lt(N(0),k),eq(P('and',k,N(1)),N(1)),lt(k,F),
 eq(n,P('add',P('mul',k,F),N(1))),lt(N(0),a),lt(a,n)),C('strong',n,a),N(0)))
make('verify',['n','k','e','a'],C('gate',n,k,e,a,P('shl',N(1),e)))
x=L('x');vals=[G(x,i) for i in range(4)]
make('check',['x'],If(And(eq(Len(x),N(4)),*(eq(v,v) for v in vals)),C('verify',*vals),N(0)))
doc={'program':{'entry':'check','definitions':defs},'declarations':[],'builtin_pool':[],'pool':{n:i for i,n in enumerate(('zero','one','two','three','four'))}}
Path(sys.argv[2]).write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n')
print(len(defs),'definitions',sum(len(d['sites']) for d in defs.values()),'sites')
