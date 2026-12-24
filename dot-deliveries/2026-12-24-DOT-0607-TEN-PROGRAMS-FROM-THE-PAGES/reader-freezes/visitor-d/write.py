import json,pathlib,hashlib
from copy import deepcopy
p=pathlib.Path(__file__).parent
base=json.loads((p.parent/'readers-revised/docs/start/first.json').read_text())
# Each AST node is expanded to a distinct site. No syntax beyond visitor sheet.
def v(x): return ('local',x)
def n(x): return ('literal',x)
def prim(op,a,b): return ('prim',op,a,b)
def get(a,b): return ('get',a,b)
def length(a):return ('length',a)
def call(d,*args): return ('call',d,*args)
def choice(s,tag,k,a,b):return ('case_of',s,tag,k,a,b)
def cmp(a,b):return prim('compare',a,b)
def eq(a,b,t,f):return choice(cmp(a,b),'order',1,t,f)
def lt(a,b,t,f):return choice(cmp(a,b),'order',0,t,f)
def case(k,a):return ('case','option',k,a)
def add(a,b):return prim('add',a,b)
def sub(a,b):return prim('sub',a,b)
def mul(a,b):return prim('mul',a,b)
def arg(i):return get(v('x'),n(i))
def define(name,params,expr):
 sites={}
 def walk(e):
  s='s'+str(len(sites)); sites[s]=None
  op,*a=e
  if op=='local': data=[op,name+'.'+a[0]]
  elif op=='literal': data=[op, 'empty' if a[0]=='empty' else 'n'+str(a[0])]
  elif op=='prim': data=[op,a[0],[walk(a[1]),walk(a[2])]]
  elif op=='get': data=[op,walk(a[0]),walk(a[1])]
  elif op=='length':data=[op,walk(a[0])]
  elif op=='call':data=[op,a[0],[walk(r) for r in a[1:]]]
  elif op=='case_of':data=[op,walk(a[0]),a[1],[[a[2],walk(a[3])]],walk(a[4])]
  elif op=='case':data=[op,a[0],a[1],walk(a[2])]
  sites[s]=data
  return s
 return dict(parameters=params,root=walk(expr),sites=sites)
def program(expr,*other):return {'main':define('main',['x'],expr),**{name:define(name,params,e) for name,params,e in other}}
D=lambda a,b:prim('divmod',a,b)
A=lambda a,b:prim('and',a,b)
R=lambda a,b:prim('shr',a,b)
tasks = [
(program(add(arg(0),sub(arg(1),arg(0)))),[[7,11],[13,4]],[11,13]),
(program(add(mul(n(3),arg(0)),mul(n(2),arg(1)))),[[4,7],[0,9]],[26,18]),
(program(eq(arg(1),n(0),n(0),call('roundup',D(arg(0),arg(1)))),('roundup',['qr'],eq(get(v('qr'),n(1)),n(0),get(v('qr'),n(0)),add(get(v('qr'),n(0)),n(1))))),[[17,5],[7,0]],[4,0]),
(program(A(R(arg(0),arg(1)),n(7))),[[90,2],[1,5]],[6,0]),
(program(eq(v('x'),n(0),case(0,n('empty')),case(1,sub(v('x'),n(1))))),[0,9],['option.0(⟨⟩)','option.1(8)']),
(program(call('walk',n(0),n(0),v('x'),length(v('x'))),('walk',['i','count','xs','lim'],lt(v('i'),v('lim'),call('walk',add(v('i'),n(1)),add(v('count'),A(get(v('xs'),v('i')),n(1))),v('xs'),v('lim')),v('count')))),[[0,1,2,3,8,9],[]],[3,0]),
(program(call('countbits',v('x'),n(0)),('countbits',['x','acc'],eq(v('x'),n(0),v('acc'),call('countbits',R(v('x'),n(1)),add(v('acc'),A(v('x'),n(1))))))),[45,0],[4,0]),
(program(call('euclid',arg(0),arg(1)),('euclid',['a','b'],eq(v('b'),n(0),v('a'),call('euclid',v('b'),get(D(v('a'),v('b')),n(1)))))),[[48,18],[0,0]],[6,0]),
(program(call('mirror',v('x'),n(0),length(v('x'))),('mirror',['xs','i','lim'],lt(v('i'),v('lim'),eq(get(v('xs'),v('i')),get(v('xs'),sub(sub(v('lim'),n(1)),v('i'))),call('mirror',v('xs'),add(v('i'),n(1)),v('lim')),n(0)),n(1)))),[[1,2,3,2,1],[1,2]],[1,0]),
(program(eq(arg(1),n(0),n(0),lt(arg(3),arg(1),eq(arg(0),add(mul(arg(1),arg(2)),arg(3)),n(1),n(0)),n(0)))),[[17,5,3,2],[17,5,2,7]],[1,0])
]
pred={}
for i,(defs,inputs,wants) in enumerate(tasks,1):
 label=f'T{i:02}'
 pred[label]=wants
 for j,x in enumerate(inputs,1):
  doc=deepcopy(base);doc['start']=label;doc['context']['descriptors']['profile']='a4-pair'
  pool={};doc['pool']=pool
  def val(x):
   if isinstance(x,int):name='n'+str(x);pool[name]=x;return name
   if x==[]:pool['empty']=['tuple',[]];return 'empty'
   refs=list(map(val,x));name='input';pool[name]=['tuple',refs];return name
  for k in (0,1,2,3,7):val(k)
  val([])
  doc['admissions']['input']=val(x)
  doc['grant']={'W':20000,'C':2000}
  doc['program']['definitions']=defs;doc['selection']=['main','s0',1]
  (p/f'{label}-initial-{j}.json').write_text(json.dumps(doc,indent=2)+'\n')
(p/'PREDICTIONS.json').write_text(json.dumps(pred,indent=2)+'\n')
