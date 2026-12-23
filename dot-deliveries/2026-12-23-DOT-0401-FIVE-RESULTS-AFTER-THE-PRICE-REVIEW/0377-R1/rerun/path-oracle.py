import pathlib,sys,json,resource,itertools,random,collections,importlib.util
P=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(P))
from mark import Marks
from marked_model import Marked
import notation
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
CAP=4096
class TooMany(Exception):pass
def cat(*parts):
 out=[()]
 for xs in parts:
  if len(out)*len(xs)>CAP:raise TooMany
  out=[a+b for a in out for b in xs]
 return out
def E(*x):return [tuple((x,))]
def definition(ps,root,sites):return dict(parameters=ps,root=root,sites=sites)
def local(n):return ['local',n]
def lit(k='zero'):return ['literal',k]
def main(s,r='l'):return {'entry':'main','definitions':{'main':definition(['p'],r,s)}}
def cases():
 yield 'unused-p',main({'l':['let','z','x'],'z':lit(),'x':local('main.l')})
 yield 'unused-let',main({'l':['let','p','z'],'p':local('main.p'),'z':lit()})
 yield 'both-unused',main({'l':['let','z','o'],'z':lit(),'o':lit('one')})
 yield 'both-used',main({'l':['let','i','out'],'i':lit(),'out':['prim','add',['p','x']],'p':local('main.p'),'x':local('main.l')})
 # main -> f; multiple parameters/variables all-unused except one; nested let root.
 f={'parameters':['a','b'],'rules':[{'patterns':[['var','u'],['var','v']],'body':'l'}],'sites':{'l':['let','z','x'],'z':lit(),'x':local('f.l')}}
 yield 'rule-root-let',{'entry':'main','definitions':{'main':definition(['p'],'call',{'call':['call','f',['x','y']],'x':local('main.p'),'y':lit('one')}),'f':f}}
 # root let inside chosen branch; payload unused, also no actual else.
 for j in (0,1):
  yield 'branch-root-let-'+str(j),main({'c':['case_of','subject','option',[[0,'l0'],[1,'l1']],None],'subject':['case','option',j,'p'],'p':local('main.p'),'l0':['let','z0','x0'],'z0':lit(),'x0':local('main.l0'),'l1':['let','z1','x1'],'z1':lit('one'),'x1':local('main.l1')},'c')
 yield 'outside-null-else',main({'l':['let','z','c'],'z':lit(),'c':['case_of','p','option',[[0,'x'],[1,'o']],None],'p':local('main.p'),'x':local('main.l'),'o':lit('one')})
 yield 'real-else',main({'l':['let','z','c'],'z':lit(),'c':['case_of','subject','option',[[0,'x']],'o'],'subject':['case','option',1,'p'],'p':local('main.p'),'x':local('main.l'),'o':lit('one')})
 yield 'shared-child',main({'out':['prim','add',['l','l']],'l':['let','z','x'],'z':local('main.p'),'x':local('main.l')},'out')
 yield 'multi-params',{'entry':'main','definitions':{'main':definition(['p'],'call',{'call':['call','f',['x','y','z']],'x':lit(),'y':lit('one'),'z':local('main.p')}),'f':definition(['a','b','c'],'l',{'l':['let','z','x'],'z':lit(),'x':local('f.c')})}}
 # Same display spelling in two simultaneously held binders; branch local read would be ambiguous, so only outer read AFTER branch.
 f={'parameters':['q'],'rules':[{'patterns':[['var','b0']],'body':'out'}],'sites':{'out':['tuple',['r0','after']],'r0':['case_of','subject','option',[[0,'l']], 'fallback'],'subject':['case','option',0,'z'],'z':lit(),'l':['let','o','x'],'o':lit('one'),'x':local('f.l'),'fallback':lit(),'after':local('f.r0.b0')}}
 yield 'overlapping-display-unread-inner',{'entry':'main','definitions':{'main':definition(['p'],'call',{'call':['call','f',['x']],'x':local('main.p')}),'f':f}}
def random_graph(i):
 r=random.Random(401000+i);sites={};n=0
 def add(a,name=None):
  nonlocal n
  if name is None:n+=1;name='s'+str(n)
  sites[name]=a;return name
 def expr(depth,env,force=False):
  nonlocal n
  t='let' if force else r.choice(['leaf','leaf','let','case','prim','tuple']) if depth else 'leaf'
  if t=='leaf':return add(local(r.choice(env)) if env and r.randrange(2)else lit(r.choice(['zero','one'])))
  if t=='let':
   n+=1;name='s'+str(n);a=expr(depth-1,env);b=expr(depth-1,env+['main.'+name]);return add(['let',a,b],name)
  if t=='case':
   n+=1;name='s'+str(n);sub=expr(depth-1,env);a=expr(depth-1,env+['main.'+name+'.b0'])
   if r.randrange(2):arms=[[0,a],[1,expr(depth-1,env+['main.'+name+'.b1'])]];other=None
   else:arms=[[0,a]];other=expr(depth-1,env)
   return add(['case_of',sub,'option',arms,other],name)
  if t=='tuple':return add(['tuple',[expr(depth-1,env)for _ in range(r.randrange(3))]])
  a=expr(depth-1,env);b=a if r.randrange(4)==0 else expr(depth-1,env);return add(['prim','add',[a,b]])
 return main(sites,expr(3,['main.p'],True))
def paths(g,d):
 z=g['definitions'][d];sites=z['sites']
 def expr(s,p):
  a=sites[s];op=a[0]
  if op=='local':return cat(E('read',a[1]),E('point',p,'after-read'))
  if op=='literal':return [()]
  if op=='let':
   name=d+'.'+s;tok=(p,'let-begin',name);return cat(expr(a[1],p+(0,)),E('acq',tok),E('point',p,'let-begin'),expr(a[2],p+(1,)),E('pop',tok))
  if op=='case_of':
   sub=expr(a[1],p+(0,));ways=[]
   for i,(_,b)in enumerate(a[3]):
    pp=p+(i+1,);name=d+'.'+s+'.b'+str(i);tok=(pp,'begin',name)
    ways+=cat(E('acq',tok),E('point',pp,'select'),E('point',pp,'begin'),expr(b,pp),E('pop',tok))
   if a[4] is not None:
    pp=p+(len(a[3])+1,);ways+=cat(E('point',pp,'else'),expr(a[4],pp))
   ways+=E('point',p,'outside')
   return cat(sub,ways)
  cs=a[2]if op in ('call','prim')else a[1]if op=='tuple'else [a[3]]if op=='case'else a[1:]
  return cat(*(expr(c,p+(i,))for i,c in enumerate(cs)))
 def acqs(ts):return cat(*(E('acq',t)for t in ts))
 def pops(ts):return cat(*(E('pop',t)for t in reversed(ts)))
 ps=z['parameters']
 if 'root'in z:
  p=('root',);ts=[(p,'begin',d+'.'+n)for n in ps];return cat(acqs(ts),E('point',p,'begin'),expr(z['root'],p),pops(ts))
 def vars(p):return [p[1]]if p[0]=='var'else sum([vars(x)for x in p[3]],[])
 result=[]
 for i,r in enumerate(z['rules']):
  p=('rule',i);ts=[(p,'parameters-end',d+'.'+n)for n in ps];vs=[(p,'begin',d+'.r'+str(i)+'.'+n)for q in r['patterns']for n in vars(q)]
  result+=cat(acqs(ts),acqs(vs),E('point',p,'parameters-end'),E('point',p,'begin'),expr(r['body'],p),pops(vs),pops(ts))
  if len(result)>CAP:raise TooMany
 return result
def check(g):
 m=Marks(g).run();counts=collections.Counter()
 for d in g['definitions']:
  ps=paths(g,d);prefix_future={}
  # Resolve reads to acquisition tokens using lexical lexical stack, not marker code.
  traces=[]
  for way in ps:
   env=collections.defaultdict(list);trace=[]
   for e in way:
    op=e[0]
    if op=='acq':env[e[1][2]].append(e[1])
    elif op=='pop':assert env[e[1][2]].pop()==e[1]
    elif op=='read':assert env[e[1]];e=('read',env[e[1]][-1])
    trace.append(e)
   traces.append(tuple(trace))
   future=set()
   for i in range(len(trace)-1,-1,-1):
    e=trace[i]
    if e[0]=='point':prefix_future.setdefault(tuple(trace[:i+1]),set()).update(future)
    if e[0]=='read':future.add(e[1])
  for trace in traces:
   env=collections.defaultdict(list);live=set();begun=set();ended=set();acquired=set()
   for i,e in enumerate(trace):
    op=e[0]
    if op=='acq':
     x=e[1];assert x not in acquired;acquired.add(x);live.add(x);env[x[2]].append(x)
    elif op=='pop':
     x=e[1];assert x in ended,(d,x);assert env[x[2]].pop()==x
    elif op=='read':assert e[1] in live,(d,e,trace)
    else:
     _,path,phase=e
     begun|={x for x in live if x[:2]==(path,phase)}
     fut=prefix_future[trace[:i+1]]
     expected={x for x in live&begun if x not in fut}
     # hidden parameters cannot be read; acquisition/begin after actual match.
     got=set()
     for n in m.points[d,path,phase]:
      assert env[n],(d,path,phase,n)
      x=env[n][-1];assert x in live;got.add(x)
     assert got==expected,(d,path,phase,got,expected,trace)
     live-=got;ended|=got
   assert not live and acquired==ended
   counts.update(paths=1,bindings=len(acquired))
 return counts
def actual(g):
 d=notation.start(g,{'constants':{'zero':0,'one':1},'choices':{}},7,1000000,1000000);d['grant']['L']=1000000;d['context']['descriptors']['profile']='a4-live'
 s=Marked(d,False);sm=s.run();r=Marked(d,True);rm=r.run();assert sm['outcome']=='return'==rm['outcome'] and sm['value']==rm['value'] and sm['paid']==rm['paid'];assert all(b['V']<=a['V']for a,b in zip(sm['events'],rm['events']))
 return dict(value=rm['value'],W=rm['paid'],names=len(r.names),ends=[x['name']for x in r.deaths if isinstance(x['reason'],tuple)])
if __name__=='__main__':
 total=collections.Counter();cap=0
 for name,g in cases():
  q=check(g);a=actual(g);print(name,dict(q),a,flush=True);total+=q
 for i in range(500):
  try:q=check(random_graph(i));total+=q
  except TooMany:cap+=1
 print('TOTAL',dict(total),'500 drawn, cap',cap)
