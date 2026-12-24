import json,pathlib
D=pathlib.Path(__file__).parent/'first'
def L(x): return ('local',x)
def N(x): return ('literal',x)
def P(op,a,b): return ('prim',op,a,b)
def C(name,*args): return ('call',name,*args)
def G(t,i): return ('get',t,i)
def Len(t):return ('length',t)
def When(a,b,alt,yes,no):return ('case_of',P('compare',a,b),alt,yes,no)
def Let(name,value,body):return ('let',name,value,body)
def Option(j,a):return ('case','option',j,a)
def emit(name,params,expr):
 s={}; counter=0
 def go(e):
  nonlocal counter
  k=e[1] if e[0]=='let' else 's'+str(counter); counter+=1
  tag=e[0]
  if tag=='local': row=[tag,name+'.'+e[1]]
  elif tag=='literal':row=[tag,'empty' if e[1]==() else 'n'+str(e[1])]
  elif tag=='prim':row=[tag,e[1],[go(e[2]),go(e[3])]]
  elif tag=='call':row=[tag,e[1],[go(x) for x in e[2:]]]
  elif tag=='get':row=[tag,go(e[1]),go(e[2])]
  elif tag=='length':row=[tag,go(e[1])]
  elif tag=='case_of':row=[tag,go(e[1]),'order',[[e[2],go(e[3])]],go(e[4])]
  elif tag=='case':row=[tag,e[1],e[2],go(e[3])]
  elif tag=='let':row=[tag,go(e[2]),go(e[3])]
  else:raise ValueError(e)
  assert k not in s; s[k]=row;return k
 root=go(expr)
 return {'parameters':params,'root':root,'sites':s}
def Def(name,params,expr):return (name,emit(name,params,expr))
def pairentry(name,count=2):return Def('main',['x'],C(name,*[G(L('x'),N(i)) for i in range(count)]))
def mk(t,inputs,defs):
 pool={'n'+str(i):i for i in range(8)}
 pool['empty']=['tuple',[]]
 def add(v):
  if isinstance(v,int):
   k='n'+str(v);pool[k]=v;return k
  children=[add(x) for x in v]
  row=['tuple',children]
  k=next((k for k in pool if pool[k]==row),'tuple'+str(len(pool)))
  pool[k]=row;return k
 adm=[add(i) for i in inputs]
 definitions=dict(defs)
 for i,ref in enumerate(adm,1):
  doc={'batch':'visitor-b','start':t,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':ref},'offered':['input'],'grant':{'W':1000000,'C':100000},'declarations':[],'builtin_pool':[],'program':{'entry':'main','definitions':definitions},'selection':['main',definitions['main']['root'],1]}
  (D/f'{t}-{i}.json').write_text(json.dumps(doc,indent=2)+'\n')
a,b,q,r=map(L,['a','b','q','r'])
x,k,n,i,j,total,li=map(L,['x','k','n','i','j','total','li'])
zero,one,two,three,seven=map(N,[0,1,2,3,7])
add=lambda a,b:P('add',a,b)
sub=lambda a,b:P('sub',a,b)
mul=lambda a,b:P('mul',a,b)
bit=lambda a,b:P('and',a,b)
shr=lambda a,b:P('shr',a,b)
div=lambda a,b:P('divmod',a,b)
mk('T01',[[7,11],[13,4]],[pairentry('max'),Def('max',['a','b'],add(a,sub(b,a)))])
mk('T02',[[4,7],[0,9]],[pairentry('linear'),Def('linear',['a','b'],add(mul(three,a),mul(two,b)))])
mk('T03',[[17,5],[7,0]],[pairentry('ceil'),Def('ceil',['a','b'],When(b,zero,1,zero,Let('qr',div(a,b),C('up',G(L('qr'),zero),G(L('qr'),one))))),Def('up',['q','r'],When(r,zero,1,q,add(q,one)))])
mk('T04',[[90,2],[1,5]],[pairentry('field'),Def('field',['x','k'],bit(shr(x,k),seven))])
mk('T05',[0,9],[Def('main',['x'],C('pred',x)),Def('pred',['x'],When(x,zero,1,Option(0,N(())),Option(1,sub(x,one))))])
mk('T06',[[0,1,2,3,8,9],[]],[Def('main',['x'],C('walk',zero,zero,x,Len(x))),Def('walk',['i','total','li','n'],When(i,n,0,C('walk',add(i,one),add(total,bit(G(li,i),one)),li,n),total))])
mk('T07',[45,0],[Def('main',['x'],C('count',x,zero)),Def('count',['x','total'],When(x,zero,1,total,C('count',shr(x,one),add(total,bit(x,one)))))])
mk('T08',[[48,18],[0,0]],[pairentry('gcd'),Def('gcd',['a','b'],When(b,zero,1,a,C('gcd',b,G(div(a,b),one))))])
mk('T09',[[1,2,3,2,1],[1,2]],[Def('main',['x'],C('walk',x,zero,sub(Len(x),one))),Def('walk',['li','i','j'],When(i,j,0,When(G(li,i),G(li,j),1,C('walk',li,add(i,one),sub(j,one)),zero),one))])
mk('T10',[[17,5,3,2],[17,5,2,7]],[pairentry('verify',4),Def('verify',['a','b','q','r'],When(b,zero,1,zero,When(r,b,0,When(a,add(mul(b,q),r),1,one,zero),zero)))])
