"""Independent original finite-state certificate reader. No peer imports or numpy.
Derive affine constants from literal wraps of identity words N=1,2, then
cross-check formula and actual nonidentity control words. Python set algebra.
"""
from itertools import permutations,product
from collections import deque,Counter
from functools import lru_cache
import json,pathlib,sys
Q=pathlib.Path
TYPES={'2':(2,),'22':(2,2),'3':(3,),'33':(3,3),**{str(i):(i,) for i in range(4,8)},'G':(4,)}
OPS=['22','3','33','4','5','6','7','G']
L={k:sum(v) for k,v in TYPES.items()}
PHASE={'2':2,'22':2,'3':3,'33':3,'4':4,'5':4,'6':4,'7':4,'G':4}
def cycle_lengths(w):
 assert sorted(w)==list(range(len(w)))
 remaining=set(w);lengths=[]
 while remaining:
  i=min(remaining);j=i;count=0
  while j in remaining:remaining.remove(j);j=w[j];count+=1
  assert j==i
  lengths.append(count)
 return tuple(sorted(lengths))
def inv(w):return sum(1 for i,x in enumerate(w) for y in w[i+1:] if x>y)
def desc(w):return tuple(i for i,(x,y) in enumerate(zip(w,w[1:]),1) if x>y)
def maj(w):return sum(desc(w))
def D(w):return inv(w)-maj(w)
@lru_cache(None)
def words(kind):return tuple(w for w in permutations(range(L[kind])) if cycle_lengths(w)==TYPES[kind])
def wrap(w,a,t,side):
 N=len(t);outer=[v if v<a else v+N for v in w];u=outer[:a]+[v+a for v in t]+outer[a:]
 if side:
  v=a-1 if side=='low' else a+N-1;i,j=u.index(v),u.index(v+1);assert abs(i-j)>1
  u[i],u[j]=u[j],u[i]
 return tuple(u)
def constants(w,a,side):
 u1=wrap(w,a,(0,),side);u2=wrap(w,a,(0,1),side)
 A=D(u2)-D(u1);C=D(u1)-A;delta=len(desc(u1));assert len(desc(u2))==delta
 # Independent closed-form check; count high outer labels on the left, joints and old descents.
 d=desc(w);j=sum(k>a for k in d);ell=int(a>0 and w[a-1]>=a);r=int(a<len(w) and w[a]<a)
 c=sum(v>=a for v in w[:a]);sgn=0
 if side:
  i=w.index(a-1 if side=='low' else a)
  sgn=(1 if i<a else -1) if side=='low' else (-1 if i<a else 1)
 assert (A,C,delta)==(2*c-j-r,D(w)+a*(int(a in d)-ell-r)+sgn,len(d)-int(a in d)+ell+r)
 return (L0:=len(w),a,A,C,delta)
def mapsets(plant=False):
 result={};raw=0;law_checks=0
 for kind in OPS:
  maps={}
  for w in words(kind):
   cuts=range(L[kind]+1) if kind in ('22','3','33') else range(1,L[kind])
   for a in cuts:
    sides=[None] if kind!='G' else [side for side,k in [('low',a-1),('high',a)] if w.index(k) not in (a-1,a)]
    for side in sides:
     raw+=1;k=constants(w,a,side)
     if plant and side:
      i=w.index(a-1 if side=='low' else a);sgn=(1 if i<a else -1) if side=='low' else (-1 if i<a else 1)
      k=(*k[:3],k[3]-sgn,k[4])
     maps.setdefault(k,(w,a,side))
  result[kind]=maps
  for k,(w,a,side) in maps.items():
   N0,a0,A,C,delta=k
   for t in ((1,0),(1,2,0),(2,0,1),(1,0,3,2),(1,2,3,0),(0,2,1,3),(4,0,1,2,3)):
    u=wrap(w,a,t,side);n=len(t);law_checks+=1
    if not plant:assert D(u)==D(t)+A*n-a*len(desc(t))+C and len(desc(u))==len(desc(t))+delta,(k,t)
    # For growth only designated one-cycle inner words in this control are a complete type premise.
    if not side:assert cycle_lengths(u)==tuple(sorted(cycle_lengths(w)+cycle_lengths(t)))
    elif cycle_lengths(t)==(n,):assert cycle_lengths(u)==(n+4,)
 return result,raw,law_checks
def inside(s):return all(abs(a)<=b for a,b in zip(s,(4,3,24)))
def state(w,h):return (len(w)-2*len(desc(w)),h,2*D(w)-h*len(w))
@lru_cache(None)
def roots(kind):
 out={}
 for w in words(kind):
  for h in range(-3,4):
   s=state(w,h)
   if inside(s):out.setdefault(s,w)
 return out
def move(s,key):
 x,h,z=s;L,a,A,C,delta=key;H=h+2*A-a
 return (x+L-2*delta,H,z+a*x+2*C-H*L)
def closure_ops(ph):return {2:['22','3','33','4','5','6','7'],3:['33','4','5','6','7'],4:['G','4','5','6','7']}[ph]
def goal(S):return any(h==0 and z==0 for x,h,z in S)
def images(S,maps,k):return frozenset(t for s in S for key in maps[k] if inside(t:=move(s,key)))
def graphcheck(maps,save=None):
 # Core fixed point. Parity x=N and z=hN mod2; remove only states.
 cores=[frozenset((x,h,z) for x,h,z in product(range(-1,2),range(-1,2),range(-6,7)) if x%2==p and (z-h*p)%2==0) for p in (0,1)]
 rounds=0
 while True:
  rounds+=1;new=[set(s) for s in cores]
  for k in OPS:
   if k=='3':continue
   for p in (0,1):new[(p+L[k])%2].intersection_update(images(cores[p],maps,k))
  if new==cores:break
  cores=[frozenset(s) for s in new]
 assert all(goal(s) for s in cores)
 for k in OPS:
  if k!='3':
   for p in (0,1):assert cores[(p+L[k])%2]<=images(cores[p],maps,k)
 todo=deque((PHASE[k],L[k]%2,frozenset(roots(k)),(k,)) for k in TYPES if k!='G')
 seen={};inside_count=0;deepest=0;bad=[];skipped=0;arrivals={}
 while todo:
  ph,p,S,path=todo.popleft();nxt=closure_ops(ph)
  if goal(cores[p]) and cores[p]<=S:
   inside_count+=1;S=cores[p];nxt=['3'] if ph==2 else []
  key=(ph,p,S)
  if key in seen:continue
  if len(seen)>=5000:raise RuntimeError('graph cap 5000')
  seen[key]=(path,tuple(nxt));deepest=max(deepest,len(path))
  if not goal(S):bad.append(path)
  for k in nxt:todo.append((PHASE[k],(p+L[k])%2,images(S,maps,k),path+(k,)))
 assert not bad and not todo
 # Export direct checked witness graph with cores as special rows. Normalization uses inclusion, not equality.
 ks=list(seen);index={x:i for i,x in enumerate(ks)}
 def norm(ph,p,S):return (ph,p,cores[p] if cores[p]<=S else S)
 core_rows=[]
 # All phases/parities of cores are valid abstract invariant rows; phase2 needs single-3 transition.
 for ph in (2,3,4):
  for p in (0,1):
   k=(ph,p,cores[p]);
   if k not in index:index[k]=len(ks);ks.append(k)
 # Some phase-2 parity combinations unreachable; if single-3 image not found in seen, omit them and keep actual reachable rows only.
 # Construct graph for original explored nodes: transitions on normalized core reduced by special core preservation lemma.
 graph=[]
 for q,(ph,p,S) in enumerate(ks[:len(seen)]):
  path,nxt=seen[ph,p,S]
  edges={}
  for k in nxt:
   target=norm(PHASE[k],(p+L[k])%2,images(S,maps,k));assert target in index
   edges[k]=index[target]
  graph.append(dict(phase=ph,parity=p,states=sorted(S),edges=edges,core=S==cores[p],path=path))
 # Edge witnesses for core closure and all explicit graph transitions.
 def support(S,k,T):
  need=set(T);proof=[]
  for s in sorted(S):
   for key in sorted(maps[k]):
    t=move(s,key)
    if t in need:
     proof.append((s,t,key,maps[k][key]));need.remove(t)
     if not need:return proof
  assert not need,(k,need)
  return proof
 cw=[];ew=[];rw=[]
 for p in (0,1):
  for k in OPS:
   if k!='3':cw.append((p,k,support(cores[p],k,cores[(p+L[k])%2])))
 for q,g in enumerate(graph):
  for k,r in g['edges'].items():ew.append((q,k,r,support(g['states'],k,graph[r]['states'])))
 for k in TYPES:
  if k=='G':continue
  key=norm(PHASE[k],L[k]%2,frozenset(roots(k)));q=index[key];rw.append((k,q,[(s,roots(k)[s]) for s in graph[q]['states']]))
 cert=dict(cores=[sorted(s) for s in cores],rows=graph,core_edges=cw,edges=ew,roots=rw)
 def verify_certificate(cert):
  # Structural completeness and explicit membership/preimage obligations, no reliance on search log.
  core=cert['cores'];R=cert['rows'];assert len(core)==2 and all(goal(s) for s in core)
  assert {(p,k) for p,k,_ in cert['core_edges']}==set(product((0,1),[k for k in OPS if k!='3']))
  assert {k for k,_,_ in cert['roots']}==set(TYPES)-{'G'}
  def verify_support(S,T,k,ps):
   assert set(t for s,t,key,w in ps)==set(T)
   for s,t,key,w in ps:assert s in S and key in maps[k] and maps[k][key]==w and move(s,key)==t
  for p,k,ps in cert['core_edges']:verify_support(core[p],core[(p+L[k])%2],k,ps)
  assert len({(i,k) for i,k,r,ps in cert['edges']})==len(cert['edges'])
  for i,g in enumerate(R):
   assert goal(g['states']);assert all(inside(s) for s in g['states'])
   expect=['3'] if g['core'] and g['phase']==2 else ([] if g['core'] else closure_ops(g['phase']))
   assert set(g['edges'])==set(expect)
   if g['core']:assert g['states']==core[g['parity']]
   for k,j in g['edges'].items():
    assert R[j]['phase']==PHASE[k] and R[j]['parity']==(g['parity']+L[k])%2
    p=[ps for x,op,y,ps in cert['edges'] if (x,op,y)==(i,k,j)];assert len(p)==1;verify_support(g['states'],R[j]['states'],k,p[0])
  for k,r,ps in cert['roots']:
   assert R[r]['phase']==PHASE[k] and R[r]['parity']==L[k]%2
   assert {s for s,w in ps}==set(R[r]['states'])
   for s,w in ps:assert cycle_lengths(w)==TYPES[k] and state(w,s[1])==s
 verify_certificate(cert)
 import copy
 bad1=copy.deepcopy(cert);bad1['rows'][0]['states']=[s for s in bad1['rows'][0]['states'] if not goal([s])]
 bad2=copy.deepcopy(cert);bad2['rows'][0]['edges'].pop(next(iter(bad2['rows'][0]['edges'])))
 for p in (bad1,bad2):
  try:verify_certificate(p)
  except AssertionError:pass
  else:raise AssertionError('missing control refusal')
 print('core',list(map(len,cores)),'rounds',rounds,'goals',[[x for x,h,z in sorted(s) if h==z==0] for s in cores])
 print('sets explored',len(graph),'arrivals containing core',inside_count,'longest recipe',deepest,'open',len(todo),'bad',len(bad))
 print('direct core edges',len(cw),'graph edges',len(ew),'root certificates',len(rw),'target obligations',sum(len(x[-1]) for x in cw+ew),'root words',sum(len(x[-1]) for x in rw),'controls 2/2 refused')
 if save:Q(save).write_text(json.dumps(cert,separators=(',',':'))+'\n')
 return cert

def parts(n,lo=1):
 if not n:yield ();return
 for k in range(lo,n+1):
  for t in parts(n-k,k):yield (k,)+t

def recipe(lam):
 a=lam.count(2);b=lam.count(3);r=[]
 if a:r+=['2' if a%2 else '22']+['22']*((a-1)//2)
 if b%2:r+=['3']
 r+=['33']*(b//2)
 for m in lam:
  if m>=4:r+=[str(4+m%4)]+['G']*(m//4-1)
 return tuple(r)
def witnesses(maps,bound=20):
 # Actual sample words, not the unbounded proof. Cache actual witness per state of recipe.
 @lru_cache(None)
 def recover(r):
  if len(r)==1:return roots(r[0])
  S=recover(r[:-1]);k=r[-1];out={}
  for s in sorted(S):
   for key,lay in maps[k].items():
    t=move(s,key)
    if inside(t) and t not in out:out[t]=wrap(lay[0],lay[1],S[s],lay[2])
  return out
 def w(lam):
  r=recipe(lam);ones=lam.count(1)
  if not r:return tuple(range(ones))
  S=recover(r);s=next(s for s in sorted(S) if goal([s]));v=S[s];return v+tuple(range(len(v),len(v)+ones))
 count=0
 for n in range(1,bound+1):
  for lam in parts(n):
   v=w(lam);assert cycle_lengths(v)==lam and inv(v)==maj(v),(lam,v);count+=1
 print('direct words',count,'n≤',bound)
 for lam in ((3,)*17,(2,)*20+(3,)*3,(61,),(2,3,5,9,14,30),(7,)*9,(2,2,3,3,3)+(4,)*11):
  v=w(lam);assert cycle_lengths(v)==lam and inv(v)==maj(v);print('large',sum(lam),inv(v),maj(v))

def compare_prior(maps,prior):
 x=json.load((Q(prior)/'MAPS.json').open());x={k:{tuple(k0):tuple([tuple(w),a,s]) for k0,(w,a,s) in rows} for k,rows in x.items()};assert set(x)==set(maps)
 for k in x:
  assert set(x[k])==set(maps[k]),k
  for key,(w,a,side) in x[k].items():
   side={"left":"low","right":"high",None:None}[side]
   assert constants(w,a,side)==key and cycle_lengths(w)==TYPES[k]
 print('prior operation affine map key sets equal, counts', {k:len(v) for k,v in x.items()})
 # Compare earlier trimmed rows to original core/reachable sets by inclusion, no review of earlier certificate.
 old=json.load((Q(prior)/'TRIMMED.json').open());print('prior trimmed rows',len(old['states']),'memberships',sum(len(s) for _,s in old['states']))
if __name__=='__main__':
 mode=sys.argv[1];maps,raw,law=mapsets();print('maps', {k:len(v) for k,v in maps.items()},'candidate gadgets',raw,'finite arithmetic controls',law,flush=True)
 if mode=='graph':graphcheck(maps,sys.argv[2]);compare_prior(maps,sys.argv[3])
 elif mode=='witnesses':witnesses(maps,int(sys.argv[2]))
 elif mode=='plant':
  p,_,_=mapsets(True)
  n=0
  for key,(w,a,side) in p['G'].items():
   for t in ((1,0),(1,2,0),(1,2,3,0)):
    L0,a0,A,C,de=key;n+=D(wrap(w,a,t,side))!=D(t)+A*len(t)-a*len(desc(t))+C
  assert n;print('omitted growth sign mismatches',n);graphcheck(p)
 else:raise ValueError(mode)
