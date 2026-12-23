"""Recursive direct document interpreter (only the frozen ordinary subset)."""
from collections import Counter
import json
class Stop(Exception):
 def __init__(self,result):self.result=result
def show(x):
 if isinstance(x,int):return x
 if x[0]=='tuple':return '⟨'+','.join(map(lambda a:str(show(a)),x[1:]))+'⟩'
 return x[1]+'.'+str(x[2])+'('+str(show(x[3]))+')'
def inside(p,x,binds,dep=0):
 if p[0]=='var':binds.append([p[1],x]);return None
 _,c,j,ch=p
 if not isinstance(x,tuple) or x[0]!='case':return [dep,'not-case']
 if x[1]!=c:return [dep,'other-choice']
 if x[2]!=j:return [dep,'other-alternative']
 if not ch:return None if x[3]==('tuple',) else [dep,'nonempty-payload']
 return inside(ch[0],x[3],binds,dep+1)
def matcher(rules,args):
 log=[]
 for i,r in enumerate(rules):
  binds=[];cause=None
  for a,(p,x) in enumerate(zip(r['patterns'],args),1):
   err=inside(p,x,binds)
   if err:cause=[a,*err];break
  log.append([i,cause,binds])
  if cause is None:return i,log,dict(binds)
 return None,log,{}
def run(doc):
 defs=doc['program']['definitions'];pool={}
 for k,x in doc['pool'].items():
  if type(x)==int:pool[k]=x
  elif x[0]=='tuple':pool[k]=('tuple',*(pool[a] for a in x[1]))
  else:pool[k]=('case',x[1],x[3],pool[x[4]])
 W=doc['grant']['W'];C=doc['grant']['C'];start=(W,C);paid=0;vis=Counter();rows=Counter();trace=[];assigned=set();nextact=1;tasks=0
 def tick(d,s):
  nonlocal tasks
  tasks+=1
  if tasks>10000:raise RuntimeError('CAPPED')
  vis[d,s]+=1;return vis[d,s]
 def h(x):return max(1,x.bit_length()) if isinstance(x,int) else 1
 def event(d,s,n,act,depth,row,req,wit=(),args=()):
  nonlocal W,C,paid
  if row=='call.ordinary':
   assert len(wit)==len(args) and len(set(wit))==len(wit)
   assert all(1<=x<=paid and x not in assigned for x in wit)
   assigned.update(wit)
  good=W>=req[0] and C>=req[1]
  got=req if good else (0,0)
  W-=got[0];C-=got[1]
  prefix=paid
  if good:paid+=1;rows[row]+=1
  trace.append(['E',d,s,n,act,depth,row,req,got,(W,C),prefix,tuple(wit),tuple(args)])
  return paid if good else None
 def eval_(d,s,env,act,depth,tail):
  nonlocal nextact
  n=tick(d,s);node=defs[d]['sites'][s];k=node[0]
  def e(t,ta=False,ee=env):return eval_(d,t,ee,act,depth,ta)
  def pay(x,row,req):
   p=event(d,s,n,act,depth,row,req)
   if p is None:raise Stop({'stop':{'axis':'work' if W<req[0] else 'construction'},'site':[d,s,n]})
   return x,p
  if k=='literal':return pay(pool[node[1]],'literal.read',(1,0))
  if k=='local':return pay(env[node[1]],'local.read',(1,0))
  if k=='tuple':
   xs=[e(z)[0] for z in node[1]]
   return pay(('tuple',*xs),'tuple.form',(sum(map(h,xs))+len(xs)+1,len(xs)+1))
  if k=='case':
   x=e(node[3])[0]
   return pay(('case',node[1],node[2],x),'case.form',(h(x)+2,2))
  if k=='let':
   x,p=e(node[1]);trace.append(['L',d,s,n,act,depth,x,p,paid])
   return e(node[2],tail,dict(env,**{d+'.'+s:x}))
  if k=='case_of':
   trace.append(['A-enter',d,s,n,act,depth,paid]);x,p=e(node[1]);assert isinstance(x,tuple) and x[0]=='case' and x[1]==node[2]
   for pos,(j,t) in enumerate(node[3]):
    if j==x[2]:
     trace.append(['A-select',d,s,n,act,depth,pos,x,p,paid]);return e(t,tail,dict(env,**{d+'.'+s+'.b'+str(pos):x[3]}))
   assert node[4] is not None
   trace.append(['A-select',d,s,n,act,depth,'else',x,p,paid]);return e(node[4],tail)
  assert k=='call'
  target=node[1];parts=[e(z) for z in node[2]];args=[x for x,p in parts];wit=[p for x,p in parts]
  c=event(d,s,n,act,depth,'call.ordinary',(1,0),wit,args)
  f=defs[target]
  if c is None:
   if 'rules' in f:trace.append(['M',d,s,n,act,depth,target,'unreached',tuple(args),[],None,paid])
   raise Stop({'stop':{'axis':'work'},'site':[d,s,n]})
  nextact+=1;newact=nextact;jump=(target==d and tail);newdepth=depth if jump else depth+1
  if 'rules' in f:
   chosen,log,sub=matcher(f['rules'],args)
   trace.append(['M',d,s,n,act,depth,target,[newact,newdepth,'jump' if jump else 'call'],tuple(args),log,chosen,paid])
   if chosen is None:raise Stop({'failure':{'payload':{'definition':target,'arguments':[show(x) for x in args]},'held':[]},'site':[d,s,n]})
   ee={target+'.r'+str(chosen)+'.'+x:y for x,y in sub.items()}
   x,_=eval_(target,f['rules'][chosen]['body'],ee,newact,newdepth,True)
  else:
   ee={target+'.'+p:x for p,x in zip(f['parameters'],args)}
   x,_=eval_(target,f['root'],ee,newact,newdepth,True)
  return x,c
 e=doc['program']['entry'];f=defs[e];arg=pool[doc['admissions'][doc['offered'][0]]]
 try:
  v=tick(e,'entry');p=event(e,'entry',v,1,1,'top.entry',(1,0))
  if p is None:raise Stop({'stop':{'axis':'work'},'site':[e,'entry',v]})
  x,_=eval_(e,f['root'],{e+'.'+f['parameters'][0]:arg},1,1,True)
  result={'result':show(x)}
 except Stop as exc:result=exc.result
 proj={k:v for k,v in result.items() if k!='site'}
 proj.update(public_actions=[],later_readable_state={})
 out={'start':doc['start'],'terminal':result,'ordinary':proj,'linked_exact':dict(proj,selected_debit=[1,0],available=[start[0]-1,start[1]]),'paid':[start[0]-W,start[1]-C],'balance':[W,C],'events_paid':paid,'counts':dict(rows),'trace':trace}
 return json.loads(json.dumps(out,ensure_ascii=False))
