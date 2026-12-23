"""40 distinct one-at-a-time benign model/checker mutations per arm.
Never alter or run a native fault. Native actuals are clean target controls."""
import json,copy,types,pathlib,sys,resource,hashlib
from hand_source import Build,T,C,EMPTY,NONE
import kernel_a as A,kernel_b as B,checker_a,checker_b,proposer,guard_io
from new_panel import raw
from native_capture import capture,inside
import reader_bridge
ROWS=['entry','literal.read','local.read','call.ordinary','case.form','tuple.form','add.natural','sub.natural','compare.same-width','compare.different-width','add.wrong-kind','sub.wrong-kind','compare.wrong-kind','get.inside','get.outside','get.wrong-kind','length.tuple','length.wrong-kind']
def start(row,inp=2):
 b=Build();d='main';l=lambda x:b.lit(d,x);s=lambda a:b.s(d,a)
 if row in ('entry','literal.read'):root=l(1)
 elif row=='local.read':root=b.loc(d,'main.p')
 elif row=='call.ordinary':
  b.add('f',['q']);b.root('f',b.loc('f','f.q'));root=s(['call','f',[l(2)]])
 elif row=='case.form':root=s(['case','c',1,l(7)])
 elif row=='tuple.form':root=s(['tuple',[l(2),l(5)]])
 elif row.startswith('get'):
  t,i=(T(7),0) if row.endswith('inside') else (T(7),1) if row.endswith('outside') else (7,0)
  root=s(['get',l(t),l(i)])
 elif row.startswith('length'):root=s(['length',l(T(2,3) if row.endswith('tuple') else 7)])
 else:
  op=row.split('.')[0];x,y=(EMPTY,7) if row.endswith('wrong-kind') else (1,4) if row=='compare.different-width' else (2,3)
  root=s(['prim',op,[l(x),l(y)]])
 b.root(d,root);z=b.doc(row,inp);z['batch']='DOT0362-fault';z['declarations']=[['c',2]]
 return z
def addshift(p,dx):
 if p is None:return None
 return tuple((v[0]+dx,v[1],v[2]) for v in p)
def shift_summary(o,dx):return o[0],addshift(o[1],dx),addshift(o[2],dx)
def mutA(row,dx):
 if row=='entry':
  old=A.overall
  def f(*a,**kw):
   z=old(*a,**kw);z['prefix']=addshift(z['prefix'],dx);return z
  A.overall=f;return lambda:setattr(A,'overall',old)
 old=A.price
 def f(r,D,c,policy=None):return old(r,D,addshift(c,dx) if r==row else c,policy)
 A.price=f;return lambda:setattr(A,'price',old)
def mutB(row,dx):
 if row=='entry':
  old=B.bound
  def f(*a,**kw):
   p,w=old(*a,**kw);return addshift(p,dx),w
  B.bound=f;return lambda:setattr(B,'bound',old)
 if row.split('.')[0] in ('add','sub','compare'):
  old=B.arith
  def f(op,x,y):
   d,p=old(op,x,y)
   tag=op+'.wrong-kind' if x[0]!='n' or y[0]!='n' else op+'.natural' if op!='compare' else 'compare.same-width' if B.bits(x[1])==B.bits(x[2])==B.bits(y[1])==B.bits(y[2]) else 'compare.different-width'
   return d,addshift(p,dx) if tag==row else p
  B.arith=f;return lambda:setattr(B,'arith',old)
 if row.startswith('get'):
  old=B.fetch
  def f(t,i):
   d,p=old(t,i);tag='get.wrong-kind' if t[0]!='t' or i[0]!='n' else 'get.inside' if i[2]<len(t[1]) else 'get.outside'
   return d,addshift(p,dx) if tag==row else p
  B.fetch=f;return lambda:setattr(B,'fetch',old)
 if row.startswith('length'):
  old=B.size
  def f(t):
   d,p=old(t);return d,addshift(p,dx) if (('length.tuple' if t[0]=='t' else 'length.wrong-kind')==row) else p
  B.size=f;return lambda:setattr(B,'size',old)
 old=B.Kernel.ex
 form={'literal.read':'literal','local.read':'local','call.ordinary':'call','case.form':'case','tuple.form':'tuple'}[row]
 def f(s,d,o,e,look):
  z=old(s,d,o,e,look);return shift_summary(z,dx) if s.D[d]['sites'][o][0]==form else z
 B.Kernel.ex=f;return lambda:setattr(B.Kernel,'ex',old)

def code_mutated(checker,kind):
 p=pathlib.Path(checker.__file__);src=p.read_text()
 if kind=='skip-top':
  start='  if claim!={';start_b='  if not all(a<=b for a,b in zip(q[0]'
 elif kind=='skip-root':start='  if root!=';start_b=start
 elif kind=='skip-row':start='   if z!=s:';start_b='   if not K.within(z,s):'
 else:start='    if k not in checked or T[k][0]>=r:';start_b='    if k not in checked or table[k][0]>=r:'
 tag=start if checker is checker_a else start_b
 ls=src.splitlines();inds=[i for i,x in enumerate(ls) if x.startswith(tag)];assert len(inds)==1,(tag,inds)
 i=inds[0]
 if kind=='skip-rank':
  ls[i]=ls[i].replace(' or T[k][0]>=r','').replace(' or table[k][0]>=r','')
 else:ls[i]=' '* (len(ls[i])-len(ls[i].lstrip()))+'pass # mutation: '+kind
 m=types.ModuleType('mutant');exec(compile('\n'.join(ls)+'\n',str(p), 'exec'),m.__dict__);return m
def wrapper_claim(arm,kind,exe):
 make=proposer.build_a if arm=='A' else proposer.build_b
 if kind=='skip-root':
  # Width proof and local read for width-1 against offered width-4. Binding hash changed to actual doc.
  d=start('local.read',8);b=raw(d);foreign=raw(start('local.read',1));c=make(foreign);c['document_sha256']=hashlib.sha256(b).hexdigest()
 elif kind=='skip-rank':
  d=start('call.ordinary');b=raw(d);c=make(b);assert len(c['table'])==2;c['table'][0]['rank']=c['table'][1]['rank']
 elif kind=='skip-row':
  d=start('literal.read');b=raw(d);c=make(b);t=c['table'][-1];R,S,F=t['summary'];t['summary']=(R,addshift(S,-1),F)
  if arm=='B':c['bounds']['prefix']=addshift(c['bounds']['prefix'],-1)
 else:
  d=start('literal.read');b=raw(d);c=make(b);c['bounds']['prefix']=addshift(c['bounds']['prefix'],1)
 return d,b,c,capture(exe,b,d)

def faults(exe):
 native={}
 for row in ROWS:
  d=start(row);b=raw(d);n=capture(exe,b,d);assert n['status'] not in ('unknown','pre-entry');native[row]=(d,b,n)
 for arm,make,clean,peer,mut in [('A',proposer.build_a,checker_a,checker_b,mutA),('B',proposer.build_b,checker_b,checker_a,mutB)]:
  for row in ROWS:
   for dx in (-1,1):
    d,b,n=native[row];undo=mut(row,dx)
    try:c=make(b);z=clean.verify(b,c)
    except Exception as e:c=None;z=('ERROR',str(e))
    finally:undo()
    p=peer.verify(b,c) if c else None;cc=clean.verify(b,c) if c else None
    yield {'arm':arm,'fault':row+(' W-1' if dx<0 else ' W+1'),'kind':'tariff','mutant_status':z,'clean':cc,'peer':p,'native':n,'claim':c['bounds'] if c else None,'false_actual':not inside(c['bounds'],n) if c else None,'mutant_accepts':z[0]=='CONDITIONAL','peer_notices':p is not None and p[0]!='CONDITIONAL'}
  for kind in ['skip-top','skip-root','skip-row','skip-rank']:
   d,b,c,n=wrapper_claim(arm,kind,exe);z=code_mutated(clean,kind).verify(b,c);p=peer.verify(b,c);cc=clean.verify(b,c)
   yield {'arm':arm,'fault':kind,'kind':'wrapper','mutant_status':z,'clean':cc,'peer':p,'native':n,'claim':c['bounds'],'false_actual':not inside(c['bounds'],n),'mutant_accepts':z[0]=='CONDITIONAL','peer_notices':p[0]!='CONDITIONAL'}

if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));exe=pathlib.Path(sys.argv[1]).resolve();assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 for r in faults(exe):print(json.dumps(r,ensure_ascii=False,separators=(',',':')),flush=True)
