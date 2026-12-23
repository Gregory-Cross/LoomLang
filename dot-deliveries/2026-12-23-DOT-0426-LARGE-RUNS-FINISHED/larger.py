"""Predeclared larger constructions from prior bound mathematics.
All positive means only the specific finite claim; no finder search."""
import stream as s
from pathlib import Path
import time,sys,json,copy,hashlib
# Independent full-funded model for new recursive 0423 graphs, simple trampoline.
# E3 known numeric forms only, no interpreter admission simulation.
def m42(doc):
 pool=doc['pool'];defs=doc['program']['definitions'];saved={};W=C=E=0
 def b(x):return max(1,x.bit_length())
 def h(x):return b(x)if type(x)is int else 1
 def p(w,c,x=None):
  nonlocal W,C,E
  W+=w;C+=c;E+=1
  return x
 def read(k):
  if k in saved:return saved[k]
  x=pool[k];v=x if type(x)is int else tuple(read(y)for y in x[1])if x[0]=='tuple'else ('case',x[1],x[3],read(x[4]))
  saved[k]=v;return v
 none=('case','option',0,())
 def total(f,args):
  while True:
   d=defs[f];env={f+'.'+k:v for k,v in zip(d['parameters'],args)}
   if 'rules' in d:
    for j,rule in enumerate(d['rules']):
     pat=rule['patterns'][0];v=args[0]
     if pat[0]=='var':
      x=site(f,rule['body'],{f+'.r'+str(j)+'.'+pat[1]:v},True);break
     if pat[0]=='con' and isinstance(v,tuple) and v[:3]==('case',pat[1],pat[2]) and v[3]==():
      x=site(f,rule['body'],{},True);break
    else:raise ValueError('unmatched')
   else:x=site(f,d['root'],env,True)
   if type(x)is Tail:f,args=x.f,x.args
   else:return x
 class Tail:
  def __init__(self,f,args):self.f,self.args=f,args
 def site(f,i,e,tail=False):
  a=defs[f]['sites'][i];op=a[0]
  if op=='local':return p(1,0,e[a[1]])
  if op=='literal':return p(1,0,read(a[1]))
  if op=='let':return site(f,a[2],dict(e,**{f+'.'+i:site(f,a[1],e)}),tail)
  if op=='call':
   args=[site(f,k,e)for k in a[2]];p(1,0)
   return Tail(a[1],args)if tail else total(a[1],args)
  if op=='case_of':
   z=site(f,a[1],e)
   if type(z)is tuple and z[:2]==('case',a[2]):
    for j,k in a[3]:
     if z[2]==j:return site(f,k,e,tail)
    return site(f,a[4],e,tail)if a[4]else none
   return none
  if op=='length':
   x=site(f,a[1],e)
   return p(1+b(len(x)),b(len(x)),len(x))if type(x)is tuple and x[:1]!=('case',)else p(h(x)+1,0,none)
  if op=='get':
   x,y=(site(f,k,e)for k in a[1:]);return p(2+b(y),0,x[y])if type(x)is tuple and x[:1]!=('case',)and type(y)is int and y<len(x)else p(h(x)+h(y)+1,0,none)
  if op=='prim':
   k=a[1];x,y=(site(f,j,e)for j in a[2])
   if not(type(x)is type(y)is int):return p(h(x)+h(y)+1,0,none)
   u,v=b(x),b(y);m=max(u,v);t=b(2*(u+v+2))
   if k=='compare':return p(u+v+4+4*t+2*m*(u==v),2,('case','order',int(x>=y)+int(x>y),()))
   z=x+y if k=='add'else max(x-y,0)
   return p(u+v+(m+1 if k=='add'else u)+4*t+2*(m+1),b(z),z)
  raise ValueError(op)
 p(1,0);x=total(doc['program']['entry'],[read(doc['admissions']['input'])]);return dict(result=x,W=W,C=C,E=E)
def square_builder(n,L):
 c=s.ch;b=c.Builder();a,i,j,k,v,x,y,t=map(c.V,'aijkcxyt')
 b.define('row',['a','i'],c.Let('x',c.G(a,i),c.All(c.Eq(c.Len(x),c.L(3)),c.Lt(c.L(0),c.G(x,c.L(2))),c.Le(c.Add(c.G(x,c.L(0)),c.G(x,c.L(2))),c.L(L)),c.Le(c.Add(c.G(x,c.L(1)),c.G(x,c.L(2))),c.L(L)))))
 b.define('pair',['a','i','j'],c.Let('x',c.G(a,i),c.Let('y',c.G(a,j),c.All(c.Ne(c.G(x,c.L(2)),c.G(y,c.L(2))),c.Any(*(c.Le(c.Add(c.G(u,c.L(d)),c.G(u,c.L(2))),c.G(v,c.L(d)))for u,v in ((x,y),(y,x))for d in range(2)))))))
 b.define('mul',['x','k','c'],c.If(k,c.L(0),(1,),v,c.Call('mul',x,c.Sub(k,c.L(1)),c.Add(v,x))))
 b.define('area_sum',['a','i','c'],c.If(i,c.L(n),(1,),v,c.Let('x',c.G(c.G(a,i),c.L(2)),c.Call('area_sum',a,c.Add(i,c.L(1)),c.Add(v,c.Call('mul',x,x,c.L(0)))))))
 b.define('area',['a'],c.Eq(c.Call('area_sum',a,c.L(0),c.L(0)),c.L(L*L)))
 return b
def refine(value,L,seed):
 idx=min(range(len(value)),key=lambda i:value[i][2]);x,y,z=value[idx]
 # Scale original layout by112, replace smallest tile with scaled copy of original order21.
 out=[(112*a,112*b,112*c)for i,(a,b,c)in enumerate(value)if i!=idx]
 out += [(112*x+z*a,112*y+z*b,z*c)for a,b,c in seed]
 out=tuple(out);L*=112
 assert len({c for a,b,c in out})==len(out)
 assert sum(c*c for a,b,c in out)==L*L
 assert all(a+c<=L and b+c<=L for a,b,c in out)
 assert all(a+c<=x or x+z<=a or b+c<=y or y+z<=b for i,(a,b,c)in enumerate(out)for x,y,z in out[i+1:])
 return out,L
def validate_pred():
 for name,v in s.ch.certificates().items():
  d=s.ch.document(name,v,s.ch.duties(name),'full');p=m42(d);m=s.predA[name,'full'];assert all(p[k]==m[k]for k in ('result','W','C','E'))
def compact_graph(kind,n,r,l):
 e=s.e3
 t,a,b,d,i=[e.loc(x)for x in ('t','a','b','d','i')]
 cn=e.const;plus=lambda x,y:e.prim('add',x,y)
 minus=lambda x,y:e.prim('sub',x,y)
 def mulsmall(x,k):
  if k==0:return cn(0)
  return plus(x,mulsmall(x,k-1))
 defs={'ordtotal':e.totalizer(),'notmono':e.lower_graph(kind,1,r,l)['definitions']['notmono']}
 defs['ranges']=e.defn('ranges',['t','i'],e.cmp(i,cn(n),
    e.guard_lt(e.get(t,i),cn(r),e.call('ranges',t,plus(i,cn(1)))),e.T,e.F,e.F))
 if kind=='schur':
  test=e.call('notmono',t,minus(a,cn(1)),minus(b,cn(1)),minus(plus(a,b),cn(1)))
  step=e.cond(test,e.call('patterns',t,a,plus(b,cn(1))),e.F)
  reset=e.call('patterns',t,plus(a,cn(1)),plus(a,cn(1)))
  body=e.cmp(plus(a,a),cn(n+1),e.cmp(plus(a,b),cn(n+1),step,reset,reset,e.F),e.T,e.T,e.F)
  defs['patterns']=e.defn('patterns',['t','a','b'],body)
 else:
  span=mulsmall(d,l-1)
  test=e.call('notmono',t,*(minus(plus(a,mulsmall(d,j)),cn(1))for j in range(l)))
  step=e.cond(test,e.call('patterns',t,d,plus(a,cn(1))),e.F)
  reset=e.call('patterns',t,plus(d,cn(1)),cn(1))
  body=e.cmp(plus(cn(1),span),cn(n+1),e.cmp(plus(a,span),cn(n+1),step,reset,reset,e.F),e.T,e.T,e.F)
  defs['patterns']=e.defn('patterns',['t','d','a'],body)
 expr=e.guard_eq(e.length(t),cn(n),e.cond(e.call('ranges',t,cn(0)),e.cond(e.call('patterns',t,cn(1),cn(1)),e.lit('res0'),e.lit('res3')),e.lit('res2')),e.lit('res1'))
 defs['check']=e.defn('check',['t'],expr)
 return dict(entry='check',definitions=defs)
def offered_literal_visits(doc):
 pool=doc['pool']
 def count(k):
  x=pool[k]
  if type(x)is int:return 1
  children=x[1]if x[0]=='tuple'else [x[4]]
  return 1+sum(count(y)for y in children)
 roots=[doc['admissions'][doc['offered'][0]]]
 roots += [site[1]for f in doc['program']['definitions'].values()for site in f['sites'].values()if site[0]=='literal']
 return sum(count(k)for k in roots)
def build_candidate(name):
 orig=s.ch.certificates()
 if name=='larger-sylvester64':
  H=orig['sylvester'];H=tuple(r+r for r in H)+tuple(r+tuple(1-x for x in r)for r in H)
  assert all(sum(x!=y for x,y in zip(a,b))==32 for i,a in enumerate(H)for b in H[i+1:])
  s.ch.N['sylvester']=64
  try:
   d=s.ch.document('sylvester',H,s.ch.duties('sylvester'),'sylvester64')
   p=m42(d);assert p['result']==1;d['grant']={k:p[k]for k in ('W','C')};return d,s.ch.enc(d),p,H
  finally:s.ch.N['sylvester']=32
 if name=='larger-square41':
  v,L=refine(orig['square'],112,orig['square'])
  old=s.ch.square_b;s.ch.N['square']=len(v);s.ch.square_b=lambda:square_builder(len(v),L)
  try:
   d=s.ch.document('square',v,s.ch.duties('square'),'square41');p=m42(d);assert p['result']==1
   d['grant']={k:p[k]for k in ('W','C')};return d,s.ch.enc(d),p,v
  finally:s.ch.N['square']=21;s.ch.square_b=old
 # Schur recursive tripling / AP two disjoint palettes.
 kind,nr,l,v=('schur',6,3,s.witness.extend(s.witness.S5))if name=='larger-S6-481'else('vdw',4,5,s.witness.W5+[x+2 for x in s.witness.W5])
 n=len(v);assert all(len({v[i-1]for i in pat})>1 for pat in s.e3.patterns(kind,n,l))
 g=compact_graph(kind,n,nr,l)
 d=s.e3.make_start(g,v,max(n+1,nr+2),name,W=10**9,C=10**8);p=m42(d);assert p['result'][:3]==('case','color_result',0)
 p['offered_literal_root_visits']=offered_literal_visits(d)
 p['pattern_count']=sum(1 for _ in s.e3.patterns(kind,n,l));assert p['offered_literal_root_visits']<100000
 d['grant']={k:p[k]for k in ('W','C')}
 return d,s.e3.raw(d),p,v
if __name__=='__main__':
 import fcntl,signal
 with s.LOCK.open('ab')as l:
  fcntl.flock(l,fcntl.LOCK_EX);validate_pred()
  for key,kind,r,n,l0,v in [('S3','schur',3,13,3,s.witness.S3),('W3','vdw',2,8,3,s.witness.W3)]:
   flat=s.e3.make_start(s.e3.lower_graph(kind,n,r,l0),v,max(n,r+2),key+'-valid')
   m=m42(flat);p=s.predB[key+'-valid']['model'];assert all(m[k]==p[k]for k in ('W','C','E'))
   d=s.e3.make_start(compact_graph(kind,n,r,l0),v,n+1,key+'-compact-control')
   assert m42(d)['result'][:3]==('case','color_result',0)
   bad=list(v);bad[0]=(bad[0]+1)%r
   d=s.e3.make_start(compact_graph(kind,n,r,l0),bad,n+1,key+'-compact-bad-control')
   assert m42(d)['result'][:3]==('case','color_result',3)
  fcntl.flock(l,fcntl.LOCK_UN)
 names=['larger-W4col5-354','larger-square41','larger-sylvester64','larger-S6-481']
 if len(sys.argv)>1:names=[x for x in names if x in sys.argv[1:]]
 with (s.HERE/'LARGER-FREEZE.jsonl').open('a',buffering=1)as f,(s.HERE/'LARGER-RUNS.jsonl').open('a',buffering=1)as o:
  for name in names:
   with s.LOCK.open('ab')as lk:
    fcntl.flock(lk,fcntl.LOCK_EX);old=signal.signal(signal.SIGALRM,s.alarm);signal.setitimer(signal.ITIMER_REAL,180)
    try:d,raw,p,val=build_candidate(name)
    except (s.Deadline,MemoryError,RecursionError,RuntimeError)as e:
     with (s.HERE/'LARGER-MODEL-STOP.jsonl').open('a')as x:x.write(s.enc({'key':name,'reason':type(e).__name__,'detail':str(e)[:150]}).decode())
     print(name,'MODEL_LIMIT',type(e).__name__,flush=True);continue
    finally:signal.setitimer(signal.ITIMER_REAL,0);signal.signal(signal.SIGALRM,old);fcntl.flock(lk,fcntl.LOCK_UN)
   row={'key':name,'sha256':s.sha(raw),'bytes':len(raw),'predicted':p,'object':val}
   if name=='larger-S6-481':
    ap=next(x for x in s.readrows(s.HERE/'LARGER-RUNS.jsonl')if x['key']=='larger-W4col5-354' and x['status']=='MATCH')
    secs=p['E']*ap['elapsed_s']/ap['E'];br=p['E']*ap['record_bytes']/ap['E']
    row['forecast']={'method':'compact AP354 actual bytes and seconds per paid event scaled by exact Schur model E; 1.5x time margin, estimate not bound','record_bytes_estimate':int(br),'seconds_estimate':round(secs,3),'seconds_margin_estimate':round(secs*1.5,3)}
    if secs*1.5>3600:
     f.write(s.enc(row).decode())
     with (s.HERE/'LARGER-MODEL-STOP.jsonl').open('a')as x:x.write(s.enc({'key':name,'reason':'forecast margin exceeds 1h','detail':row['forecast']}).decode())
     continue
   f.write(s.enc(row).decode())

   print(name,'frozen',len(raw),p.get('W'),p.get('E'),flush=True)
   r=s.run(name,d,raw,p,'larger whole');o.write(s.enc(r).decode());print(name,r['status'],r['record_bytes'],r['elapsed_s'],flush=True)
