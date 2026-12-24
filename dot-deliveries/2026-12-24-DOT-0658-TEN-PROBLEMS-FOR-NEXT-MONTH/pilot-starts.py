# Benign typed mathematical certificate checkers, ordinary E4.
import json,pathlib
D=pathlib.Path(__file__).parent
def N(x):return ('nat',x)
def X():return ('local',)
def op(o,a,b):return ('prim',o,a,b)
def get(t,i):return ('get',t,N(i))
def test(a,b,yes,no=N(0),tag=1):return ('check',a,b,tag,yes,no)
a=lambda x,y:op('add',x,y)
m=lambda x,y:op('mul',x,y)
rem=lambda x,p:get(op('divmod',x,N(p)),1)
crt=test(X(),N(15),test(rem(X(),3),N(2),test(rem(X(),5),N(1),N(1))),tag=0)
w=lambda i:get(X(),i)
triangle=test(a(a(w(0),w(1)),w(2)),N(3),test(m(N(3),w(1)),N(3),test(m(N(3),w(2)),N(3),N(1))))
sos=test(a(m(w(0),w(0)),m(w(1),w(1))),w(2),test(m(N(2),a(w(0),w(1))),w(3),test(N(2),w(4),N(1))))
def doc(name,tree,value):
 pool={}; by={}
 def put(v):
  if isinstance(v,list):v=tuple(v)
  if v in by:return by[v]
  key='p'+str(len(by)); by[v]=key
  if isinstance(v,tuple):pool[key]=['tuple',[put(x) for x in v]]
  else:pool[key]=v
  return key
 key=put(value)
 sites={}
 def compile(t):
  i='s'+str(len(sites));sites[i]=None
  q=t[0]
  if q=='nat':node=['literal',put(t[1])]
  elif q=='local':node=['local','main.x']
  elif q=='prim':node=['prim',t[1],[compile(t[2]),compile(t[3])]]
  elif q=='get':node=['get',compile(t[1]),compile(t[2])]
  elif q=='check':
   subject=compile(('prim','compare',t[1],t[2])); y=compile(t[4]); n=compile(t[5])
   node=['case_of',subject,'order',[[t[3],y]],n]
  else:raise ValueError(q)
  sites[i]=node;return i
 root=compile(tree)
 return {'batch':'math-pilots-658','start':name,'context':{'admission':'A0','admission_map':'M0','build':'B0','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P0','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':key},'offered':['h'],'builtin_pool':[],'grant':{'W':10000,'C':10000},'declarations':[],'program':{'entry':'main','definitions':{'main':{'parameters':['x'],'root':root,'sites':sites}}},'selection':['main','entry',1]}
cases=[('crt-yes',crt,11,1,281,19),('crt-no',crt,10,0,159,10),('triangle-yes',triangle,[1,1,1],1,268,14),('triangle-no',triangle,[0,1,2],0,272,14),('sos-yes',sos,[1,2,5,6,2],1,368,18),('sos-no',sos,[1,2,5,7,2],0,332,16)]
out=[]
for n,t,v,e,w,c in cases:out.append({'document':doc(n,t,v),'expected_result':e,'hand_price':[w,c]})
(D/'PILOTS-FROZEN.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
