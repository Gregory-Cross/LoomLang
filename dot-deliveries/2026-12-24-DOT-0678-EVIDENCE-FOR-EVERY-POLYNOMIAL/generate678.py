"""Ordinary mathematical polynomial certificate, direct JSON and corresponding resolved AST."""
from pathlib import Path
import json,sys,math,hashlib
W=Path(sys.argv[1]); W.mkdir(parents=True,exist_ok=True)
def v(x):return ('local',x)
def n(x):return ('literal',x)
def prim(op,a,b):return ('prim',op,a,b)
def add(a,b):return prim('add',a,b)
def mul(a,b):return prim('mul',a,b)
def comp(a,b,j,y,z=n(0)):return ('case_of',prim('compare',a,b),j,y,z)
def get(a,i):return ('get',a,n(i))
def let(x,a,b):return ('let',x,a,b)
def call(f,*args):return ('call',f,args)
a,b,c,d,r=map(v,['a','b','c','d','r'])
s=lambda z:mul(z,z)
A=add(add(s(a),s(b)),mul(n(4),d))
B=add(mul(n(2),mul(a,b)),mul(n(4),c))
# negative discriminant or strict adjacent-square bracket
X,Y=v('X'),v('Y')
calc=let('X',A,let('Y',B,comp(X,Y,0,n(1),comp(add(Y,s(r)),X,0,comp(X,add(Y,s(add(r,n(1)))),0,n(1))))))
check=call('calc',a,b,c,d,r)
for x in reversed([a,b,c,d,r]):check=comp(x,x,1,check)
main=comp(('length',v('x')),n(5),1,call('check',*(get(v('x'),i) for i in range(5))))
defs=[('calc',['a','b','c','d','r'],calc),('check',['a','b','c','d','r'],check),('main',['x'],main)]
ids={f:i for i,(f,_,_) in enumerate(defs)}
L=[];J={}
for f,pars,e in defs:
 sites={}
 def go(e,env,local):
  k=f's{len(sites)}';sites[k]=None
  site=f'⟨"{f}","{k}"⟩';op,*z=e
  def go1(x,ev=env,lo=local):return go(x,ev,lo)
  if op=='local':out=[op,local[z[0]]]; le=f'.loc {site} {env.index(z[0])}'
  elif op=='literal':out=[op,f'n{z[0]}']; le=f'.lit {site} (.nat {z[0]})'
  elif op=='prim':
   a,b=map(go1,z[1:]);out=[op,z[0],[a[0],b[0]]];le=f'.prim {site} .{z[0]} ({a[1]}) ({b[1]})'
  elif op=='get':
   a,b=map(go1,z);out=[op,a[0],b[0]];le=f'.get {site} ({a[1]}) ({b[1]})'
  elif op=='length':
   a=go1(z[0]);out=[op,a[0]];le=f'.len {site} ({a[1]})'
  elif op=='let':
   a=go1(z[1]);b=go(z[2],[z[0]]+env,{**local,z[0]:f'{f}.{k}'});out=[op,a[0],b[0]];le=f'.letIn {site} ({a[1]}) ({b[1]})'
  elif op=='case_of':
   a=go1(z[0]);b=go(z[2],['_payload']+env,local);c=go1(z[3]);out=[op,a[0],'order',[[z[1],b[0]]],c[0]]
   le=f'.caseOf {site} ({a[1]}) ⟨"order",3⟩ [({z[1]},({b[1]}))] (some ({c[1]}))'
  elif op=='call':
   a=[go1(x)for x in z[1]];out=[op,z[0],[x[0]for x in a]];le=f'.call {site} {ids[z[0]]} [ '+','.join('('+x[1]+')'for x in a)+']'
  else:raise ValueError(op)
  sites[k]=out;return k,le
 root,le=go(e,pars,{p:f'{f}.{p}'for p in pars})
 J[f]={'parameters':pars,'root':root,'sites':sites}
 L+=[f'def {f}Body : Expr := {le}',f'def {f}Def : Def := ⟨"{f}",{len(pars)},.plain {f}Body⟩']
graph='import Shelf4.Meaning\nnamespace LoomE4.Poly678\n'+'\n'.join(L)+'\ndef program : Program := ⟨[], [calcDef, checkDef, mainDef], 2⟩\nend LoomE4.Poly678\n'
(W/'QuadGraph678.lean').write_text(graph)
pg={'entry':'main','definitions':J}
pool={f'n{i}':i for i in range(6)}
doc={'program':pg,'declarations':[],'builtin_pool':[],'pool':pool}
(W/'program.json').write_text(json.dumps(doc,separators=(',',':'))+'\n')
cases=[(0,44100),(0,1),(0,2),(1,1),(1,-1),(0,-2),(0,-3),(5,5),(1,-2),(0,0)]
plans=[];(W/'starts').mkdir(exist_ok=True)
for i,(b,c) in enumerate(cases):
 delta=b*b-4*c; r=math.isqrt(max(0,delta));expect=1 if delta<0 or r*r!=delta else 0
 assert expect == int(i<8)
 vals=[max(b,0),max(-b,0),max(c,0),max(-c,0),r]; pp=dict(pool)
 for j,x in enumerate(vals):pp[f'q{j}']=x
 pp['input']=['tuple',[f'q{j}'for j in range(5)]]
 name=f'poly{i+1:02}'
 start={'batch':'poly678','start':name,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':pp,'admissions':{'h':'input'},'offered':['h'],'builtin_pool':[],'grant':{'W':10000000,'C':1000000},'declarations':[],'program':pg,'selection':['main','entry',1]}
 raw=(json.dumps(start,separators=(',',':'))+'\n').encode(); (W/'starts'/f'{name}.json').write_bytes(raw)
 plans.append(dict(name=name,group='quadratic',b=b,c=c,delta=delta,r=r,expected=str(expect),evidence_digits=max(1,r.bit_length()),start_sha=hashlib.sha256(raw).hexdigest()))
(W/'PLAN.json').write_text(json.dumps(plans,indent=2)+'\n')
