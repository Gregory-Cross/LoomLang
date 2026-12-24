import json, pathlib, hashlib
from copy import deepcopy
R=pathlib.Path('.')
def l(x):return ('local',x)
def v(n):return ('literal','empty' if n==[] else 'n'+str(n))
def p(op,a,b):return ('prim',op,a,b)
def g(t,i):return ('get',t,i)
def f(i):return g(l('x'),v(i))
def c(d,*a):return ('call',d,*a)
def cmp(a,b,k,yes,no):return ('case_of',p('compare',a,b),k,yes,no)
def bind(name,a,b):return ('let',name,a,b)
def length(a):return ('length',a)
def case(k,a):return ('case',k,a)
def make(d,params,e):
 s={}
 def emit(expr):
  typ,*a=expr
  name='s'+str(len(s)+1)
  if typ=='let':name=a[0]
  s[name]=None
  def E(i):return emit(a[i])
  if typ=='local': row=[typ,d+'.'+a[0]]
  elif typ=='literal':row=[typ,a[0]]
  elif typ=='prim':row=[typ,a[0],[E(1),E(2)]]
  elif typ=='get':row=[typ,E(0),E(1)]
  elif typ=='call':row=[typ,a[0],[emit(z) for z in a[1:]]]
  elif typ=='case_of':row=[typ,E(0),'order',[[a[1],E(2)]],E(3)]
  elif typ=='let':row=[typ,E(1),E(2)]
  elif typ=='length':row=[typ,E(0)]
  elif typ=='case':row=[typ,'option',a[0],E(1)]
  else:raise ValueError(typ)
  s[name]=row
  return name
 root=emit(e)
 assert all(x is not None for x in s.values())
 return dict(parameters=params,root=root,sites=s)
def main(e):return ('main',['x'],e)
def write(num, defs, inputs, expected):
 d={k:make(k,ps,e) for k,ps,e in defs}
 pool={'n'+str(n):n for n in [0,1,2,3,7]}
 pool['empty']=['tuple',[]]
 def ref(x):
  if type(x)==int:
   key='n'+str(x);pool[key]=x;return key
  if not x:return 'empty'
  vals=[ref(i) for i in x]
  key='input_'+ '_'.join(vals);pool[key]=['tuple',vals];return key
 refs=[ref(x) for x in inputs]
 s=dict(batch='visitor-e',start=f'T{num:02}',context={'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},pool=pool,admissions={'input':refs[0]},offered=['input'],grant={'W':100000,'C':10000},declarations=[],program={'entry':'main','definitions':d},selection=['main',d['main']['root'],1],builtin_pool=[])
 for j,r in enumerate(refs,1):
  z=deepcopy(s);z['admissions']['input']=r
  (R/f'T{num:02}-first-input{j}.json').write_text(json.dumps(z,indent=2)+'\n')
 return expected
pred={}
pred[1]=write(1,[main(cmp(f(0),f(1),0,f(1),f(0)))],[[7,11],[13,4]],[11,13])
pred[2]=write(2,[main(p('add',p('mul',f(0),v(3)),p('mul',f(1),v(2))))],[[4,7],[0,9]],[26,18])
pred[3]=write(3,[main(cmp(f(1),v(0),1,v(0),bind('qr',p('divmod',f(0),f(1)),cmp(g(l('qr'),v(1)),v(0),1,g(l('qr'),v(0)),p('add',g(l('qr'),v(0)),v(1))))))],[[17,5],[7,0]],[4,0])
pred[4]=write(4,[main(p('and',p('shr',f(0),f(1)),v(7)))],[[90,2],[1,5]],[6,0])
pred[5]=write(5,[main(cmp(l('x'),v(0),1,case(0,v([])),case(1,p('sub',l('x'),v(1)))))],[0,9],['option.0(empty)','option.1(8)'])
pred[6]=write(6,[main(c('walk',v(0),v(0),l('x'),length(l('x')))),('walk',['i','s','xs','n'],cmp(l('i'),l('n'),0,c('walk',p('add',l('i'),v(1)),p('add',l('s'),p('and',g(l('xs'),l('i')),v(1))),l('xs'),l('n')),l('s')))],[[0,1,2,3,8,9],[]],[3,0])
pred[7]=write(7,[main(c('walk',l('x'),v(0))),('walk',['n','s'],cmp(l('n'),v(0),1,l('s'),c('walk',p('shr',l('n'),v(1)),p('add',l('s'),p('and',l('n'),v(1))))))],[45,0],[4,0])
pred[8]=write(8,[main(c('walk',f(0),f(1))),('walk',['a','b'],cmp(l('b'),v(0),1,l('a'),c('walk',l('b'),g(p('divmod',l('a'),l('b')),v(1)))))],[[48,18],[0,0]],[6,0])
pred[9]=write(9,[main(c('walk',v(0),p('sub',length(l('x')),v(1)),l('x'))),('walk',['i','j','xs'],cmp(l('i'),l('j'),0,cmp(g(l('xs'),l('i')),g(l('xs'),l('j')),1,c('walk',p('add',l('i'),v(1)),p('sub',l('j'),v(1)),l('xs')),v(0)),v(1)))],[[1,2,3,2,1],[1,2]],[1,0])
pred[10]=write(10,[main(cmp(f(1),v(0),1,v(0),cmp(p('add',p('mul',f(1),f(2)),f(3)),f(0),1,cmp(f(3),f(1),0,v(1),v(0)),v(0))))],[[17,5,3,2],[17,5,2,7]],[1,0])
(R/'predictions.json').write_text(json.dumps(pred,indent=2)+'\n')
