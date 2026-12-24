"""Own analogue pairs, not unavailable original cloud pair starts."""
import json,pathlib,sys
from copy import deepcopy
Q=pathlib.Path(sys.argv[1]).resolve(); out=Q/'delivery/examples/14-long-loop-pairs/starts';out.mkdir(exist_ok=True)
L=lambda p:('local',p); N=lambda p:('literal',p); P=lambda op,a,b:('prim',op,a,b); G=lambda a,b:('get',a,b); C=lambda f,*a:('call',f,*a); T=lambda *a:('tuple',*a); Let=lambda a,b:('let',a,b); Case=lambda a,b,c,choice='order',tag=1:('case_of',a,b,c,choice,tag)
# @let and @branch are lexical placeholders substituted at their occurrence.
def defn(name,params,tree,long=False):
 sites={};nextid=0
 def go(x,env):
  nonlocal nextid
  i=('long_written_occurrence_' if long else 's')+str(nextid);nextid+=1
  op,*v=x
  if op=='local':y=[op,env.get(v[0],name+'.'+v[0])]
  elif op=='literal':y=[op,v[0]]
  elif op=='prim':y=[op,v[0],[go(v[1],env),go(v[2],env)]]
  elif op=='get':y=[op,go(v[0],env),go(v[1],env)]
  elif op=='call':y=[op,v[0],[go(a,env) for a in v[1:]]]
  elif op=='tuple':y=[op,[go(a,env) for a in v]]
  elif op=='let':y=[op,go(v[0],env),go(v[1],dict(env,**{'@let':name+'.'+i}))]
  elif op=='case_of':
   a,b,c,ch,tag=v;y=[op,go(a,env),ch,[[tag,go(b,dict(env,**{'@branch':name+'.'+i+'.b0'}))]],go(c,env)]
  else:raise ValueError(op)
  sites[i]=y;return i
 root=go(tree,{})
 return dict(parameters=params,root=root,sites=sites)
def build(n,rule,after):
 # vector of ones; canonical distinct contents, empty/none for order and option
 pool={'z':0,'o':1,'two':2,'e':['tuple',[]],'none':['case','option',2,0,'e'],'v':['tuple',['o']*n]}
 if n not in (0,1,2):pool['n']=n; nl='n'
 else:nl={0:'z',1:'o',2:'two'}[n]
 start={'batch':'Loop','start':f'r{rule}-{n}-{after}','context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a3b-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':'v'},'offered':['h'],'builtin_pool':['e','none'],'grant':{'W':10000000,'C':1000000},'declarations':[],'program':{'entry':'d','definitions':{}},'selection':['d','s0',1]}
 ds=start['program']['definitions'];i=L('i');t=L('t');s=L('s');nn=L('n');one=N('o');zero=N('z')
 idx=P('sub',i,one);elem=G(t,idx);new=P('add',s,elem);nxt=P('sub',i,one)
 params=['t','i','s'];args=[t,nxt,new];initial=[L('p'),N(nl),zero];test=P('compare',i,zero);answer=s
 # base countdown indexed
 if rule==1:
  loop=C('f',*initial)
  # enclosing helper ignores dummy; before it waits with dummy already obtained
  ds['h']=defn('h',['a','b'],L('a' if after else 'b'))
  ds['d']=defn('d',['p'],C('h',loop,zero) if after else C('h',zero,loop))
 elif rule==2:
  if after:params=['i','s','t'];args=[nxt,new,t];initial=[N(nl),zero,L('p')]
 elif rule==3:
  if not after:params+=['claim'];args += [L('claim')];initial += [zero]
 elif rule==4:
  if not after:
   params+=['n'];initial=[L('p'),zero,zero,N(nl)];test=P('compare',i,nn);args=[t,P('add',i,one),P('add',s,G(t,i)),nn]
 elif rule==5 and after:
  prev='none'
  for k in range(n):
   pool[f'p{k}']=['tuple',['o',prev]];pool[f'c{k}']=['case','option',2,1,f'p{k}'];prev=f'c{k}'
  start['admissions']['h']=prev
  params=['t','s'];initial=[L('p'),zero]
  # option none branch zero; option.1 payload is tuple, use getters on branch binder
  b=L('@branch')
  # branch selected on 1, default none return sum
  step=C('f',G(b,one),P('add',s,G(b,zero)))
  ds['f']=defn('f',params,Case(t,step,s,'option',1));ds['d']=defn('d',['p'],C('f',*initial));return start,n
 elif rule==6:
  if after:new=Let(elem,P('add',s,P('add',L('@let'),L('@let'))))
  else:new=P('add',s,P('add',elem,elem))
  args=[t,nxt,new]
 elif rule==7:
  # two-component update returned then unpacked vs components passed directly
  if not after:
   ds['h']=defn('h',['i','s'],T(L('i'),L('s')))
   # let helper result, then get two fields before next turn
   step=Let(C('h',nxt,new),C('f',t,G(L('@let'),zero),G(L('@let'),one)))
   ds['f']=defn('f',params,Case(test,s,step));ds['d']=defn('d',['p'],C('f',*initial));return start,n
 elif rule==8 and after:
  # even n only, two consecutive entries; second index i-2.
  args=[t,P('sub',i,N('two')),P('add',new,G(t,P('sub',i,N('two'))))]
 elif rule==9:
  # subtract equal width values, same zero result; iterate and accumulate zero
  w=7 if after else (1<<199)+7;pool['wide']=w
  args=[t,nxt,P('add',s,P('sub',N('wide'),N('wide')))]
 elif rule==10:
  if after:start['grant']={'W':1000000,'C':100000}
  else:start['grant']={'W':1000000000000000,'C':1000000000000000}
 if 'd' not in ds:ds['d']=defn('d',['p'],C('f',*initial))
 ds['f']=defn('f',params,Case(test,answer,C('f',*args)),long=(rule==10 and not after))
 # long d selection remains own s0; long f sites safely regenerated
 return start,2*n if rule==6 else 0 if rule==9 else n
if __name__=='__main__':
 for n in (10,40,100):
  for rule in range(1,11):
   for after in (False,True):
    j,answer=build(n,rule,after)
    if n==100:(out/f'r{rule}-{int(after)}.json').write_text(json.dumps(j,separators=(',',':'))+'\n')
