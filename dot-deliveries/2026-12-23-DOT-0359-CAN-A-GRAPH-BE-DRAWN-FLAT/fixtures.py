"""Independent exact graph/face/path fixtures. Never called by E3 checker."""
from collections import defaultdict,deque
from itertools import combinations,product
import random,json,hashlib
from pathlib import Path
from checker import Case
P=Path(__file__).resolve().parent
def encode(x):return (json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def pack(x):
 if type(x)==int:return x
 if type(x)==tuple:return [pack(a) for a in x]
 if isinstance(x,Case):return {'case':[x.name,x.tag,pack(x.payload)]}
 raise TypeError(x)
def unpack(x):
 if type(x)==int:return x
 if type(x)==list:return tuple(map(unpack,x))
 if type(x)==dict:
  n,t,a=x['case'];return Case(n,t,unpack(a))
 raise TypeError(x)
def natural(x):return type(x)==int and x>=0
PAIRS5=tuple(combinations(range(5),2));PAIRS33=tuple(product(range(3),range(3,6)))
def forest(n,edges):
 adj=[[] for _ in range(n)]
 for i,(u,v) in enumerate(edges):
  adj[u].append((v,i));adj[v].append((u,i))
 rows=[None]*n
 for r in range(n):
  if rows[r] is not None:continue
  rows[r]=(r,0,len(edges));q=deque([r])
  while q:
   u=q.popleft()
   for v,i in adj[u]:
    if rows[v] is None:rows[v]=(r,rows[u][1]+1,i);q.append(v)
 return tuple(rows)
def make_rot(n,edges,rot=None):
 if rot is None:
  rot=[[] for _ in range(n)]
  for i,(u,v) in enumerate(edges):rot[u].append(2*i);rot[v].append(2*i+1)
 rot=tuple(tuple(r) for r in rot);nd=2*len(edges)
 assert len(rot)==n and sorted(d for r in rot for d in r)==list(range(nd))
 sig={d:r[(j+1)%len(r)] for r in rot for j,d in enumerate(r)}
 pos={d:(u,j) for u,r in enumerate(rot) for j,d in enumerate(r)}
 assert all(pos[2*i][0]==u and pos[2*i+1][0]==v for i,(u,v) in enumerate(edges))
 faces=[];where={};rem=set(range(nd))
 while rem:
  d=min(rem);cycle=[];cur=d
  while cur in rem:
   where[cur]=(len(faces),len(cycle));cycle.append(cur);rem.remove(cur);cur=sig[cur^1]
  assert cur==d;faces.append(tuple(cycle))
 D=tuple((*pos[d],*where[d],d^1) for d in range(nd))
 return n,tuple(edges),0,(rot,D,tuple(faces),forest(n,edges))
def comp_euler(obj):
 n,E,_,(R,D,H,A)=obj;roots=sorted(set(r[0] for r in A))
 return [(sum(r[0]==rt for r in A),sum(A[u][0]==rt for u,v in E),sum(A[D[h[0]][0]][0]==rt for h in H)) for rt in roots]
def orient_faces(faces):
 """Orient connected polygonal sphere boundary input by opposite shared-edge directions."""
 faces=[tuple(f) for f in faces];occ=defaultdict(list)
 for i,r in enumerate(faces):
  for u,v in zip(r,r[1:]+r[:1]):
   assert u!=v;occ[tuple(sorted((u,v)))].append((i,u,v))
 assert all(len(x)==2 for x in occ.values())
 adj=[[] for _ in faces]
 for ((i,u,v),(j,a,b)) in occ.values():
  same=(u==a and v==b);adj[i].append((j,same));adj[j].append((i,same))
 flip={0:False};q=deque([0])
 while q:
  i=q.popleft()
  for j,same in adj[i]:
   need=flip[i]^same
   if j in flip:assert flip[j]==need
   else:flip[j]=need;q.append(j)
 assert len(flip)==len(faces)
 return tuple(tuple(reversed(r)) if flip[i] else r for i,r in enumerate(faces))
def from_faces(n,faces):
 faces=orient_faces(faces);edges=tuple(sorted({tuple(sorted((u,v))) for r in faces for u,v in zip(r,r[1:]+r[:1])}))
 ids={e:i for i,e in enumerate(edges)};sig={};toward=[]
 for r in faces:
  ds=[2*ids[tuple(sorted((u,v)))]+int(u>v) for u,v in zip(r,r[1:]+r[:1])]
  toward.append(tuple(ds))
  for d,e in zip(ds,ds[1:]+ds[:1]):
   assert d^1 not in sig;sig[d^1]=e
 rot=[[] for _ in range(n)]
 for i,(u,v) in enumerate(edges):rot[u].append(2*i);rot[v].append(2*i+1)
 for u,ds in enumerate(rot):
  r=[];cur=min(ds)
  while cur not in r:r.append(cur);cur=sig[cur]
  assert cur==r[0] and set(r)==set(ds);rot[u]=r
 obj=make_rot(n,edges,rot);assert {frozenset(r) for r in obj[3][2]}=={frozenset(r) for r in toward}
 return obj
def noncert(n,edges,mode,branches,verts):
 E=tuple(edges);B=tuple(branches);P=[];O=[(0,0)]*n
 for i,u in enumerate(B):assert O[u]==(0,0);O[u]=(1,i)
 pairs=PAIRS5 if mode==1 else PAIRS33
 assert len(pairs)==len(verts)
 for i,(p,(a,b)) in enumerate(zip(verts,pairs)):
  p=tuple(p);assert p[0]==B[a] and p[-1]==B[b]
  ids=[]
  for u,v in zip(p,p[1:]):ids.append(next(j for j,e in enumerate(E) if set(e)=={u,v}))
  for j,u in enumerate(p[1:-1],1):assert O[u]==(0,0);O[u]=(i+2,j)
  P.append((p,tuple(ids)))
 return n,E,mode,(B,tuple(P),tuple(O))
def direct(mode):
 b=5 if mode==1 else 6;pairs=PAIRS5 if mode==1 else PAIRS33
 return noncert(b,pairs,mode,tuple(range(b)),pairs)
def subdiv(mode):
 b=5 if mode==1 else 6;pairs=PAIRS5 if mode==1 else PAIRS33
 paths=tuple((u,b+i,v) for i,(u,v) in enumerate(pairs));edges=tuple(e for p in paths for e in zip(p,p[1:]))
 return noncert(b+len(pairs),edges,mode,tuple(range(b)),paths)
def solids():
 tet=from_faces(4,[(0,1,2),(0,1,3),(0,2,3),(1,2,3)])
 cube=from_faces(8,[(0,1,2,3),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)])
 octa=from_faces(6,[(0,2+i,2+(i+1)%4) for i in range(4)]+[(1,2+i,2+(i+1)%4) for i in range(4)])
 # north0, south11, upper1..5, lower6..10; two triangular belts.
 icof=[]
 for i in range(5):
  j=(i+1)%5;prev=(i-1)%5
  icof.extend([(0,1+i,1+j),(11,6+i,6+j),(1+i,1+j,6+i),(1+i,6+prev,6+i)])
 ico=from_faces(12,icof)
 # In dual each primal vertex yields a cyclic sequence of incident primal faces.
 R,D,faces,A=ico[3];dual_faces=[tuple(D[d][2] for d in r) for r in R]
 dod=from_faces(len(faces),dual_faces)
 return [('tetrahedron',tet),('cube',cube),('octahedron',octa),('dodecahedron',dod),('icosahedron',ico)]
def headliners():
 out=solids()
 edges=tuple((i,(i+1)%5) for i in range(5))+tuple((5+i,5+(i+2)%5) for i in range(5))+tuple((i,5+i) for i in range(5))
 paths=((2,3),(2,1,6),(2,7),(8,3),(8,6),(8,5,7),(9,4,3),(9,6),(9,7))
 pet=noncert(10,edges,2,(2,8,9,3,6,7),paths)
 mixed=make_rot(6,((0,0),(0,1),(0,1),(1,2),(3,3)),((0,1,2,4),(3,5,6),(7,),(8,9),(),()))
 return out+[('petersen',pet),('K5',direct(1)),('K33',direct(2)),('mixed',mixed),('empty',make_rot(0,()))]
def extra():
 return [('singleton',make_rot(1,())),('edgeless-3',make_rot(3,())),('triangle',make_rot(3,((0,1),(1,2),(2,0)))),
 ('bridge',make_rot(2,((0,1),))),('loop',make_rot(1,((0,0),))),('parallel',make_rot(2,((0,1),(0,1)))),
 ('subdiv-K5',subdiv(1)),('subdiv-K33',subdiv(2))]
def replace(x,i,v):return x[:i]+(v,)+x[i+1:]
def valid_graph(n,E):return natural(n) and type(E)==tuple and all(type(e)==tuple and len(e)==2 and all(natural(v) and v<n for v in e) for e in E)
def independent(obj):
 """Distinct direct set/orbit/path checker, not AST or constructor code."""
 try:
  assert type(obj)==tuple and len(obj)==4
  n,E,mode,c=obj;assert valid_graph(n,E) and natural(mode) and 0<=mode<=2
  m=len(E)
  if mode==0:
   R,D,H,A=c;assert all(type(t)==tuple for t in (R,D,H,A));assert len(R)==len(A)==n and len(D)==2*m
   for r in R+H+D+A:assert type(r)==tuple and all(natural(d) for d in r)
   flat=[d for r in R for d in r];flatf=[d for r in H for d in r];assert sorted(flat)==sorted(flatf)==list(range(2*m)) and all(H)
   tails=[u for e in E for u in e];sigma={d:r[(j+1)%len(r)] for r in R for j,d in enumerate(r)}
   posa={d:(u,j) for u,r in enumerate(R) for j,d in enumerate(r)}
   posh={d:(i,j) for i,r in enumerate(H) for j,d in enumerate(r)}
   assert all(posa[d][0]==tails[d] and D[d]==(*posa[d],*posh[d],d^1) for d in range(2*m))
   assert all(sigma[d^1]==h[(j+1)%len(h)] for h in H for j,d in enumerate(h))
   # Independently traverse real connected sets rather than trusting parent labels.
   adj=[set() for _ in range(n)]
   for u,v in E:adj[u].add(v);adj[v].add(u)
   todo=set(range(n))
   while todo:
    seed=min(todo);V={seed};q=[seed]
    while q:
     for v in adj[q.pop()]-V:V.add(v);q.append(v)
    todo-=V;roots={A[v][0] for v in V};assert len(roots)==1
    rt=next(iter(roots));assert rt in V
    for u in V:
     r,dep,p=A[u];assert dep<n and r==rt
     if u==rt:assert dep==0 and p==m
     else:
      assert dep>0 and p<m and u in E[p];w=E[p][1] if E[p][0]==u else E[p][0];assert w!=u and A[w][1]==dep-1
    ec=sum(u in V for u,v in E);fc=sum(tails[h[0]] in V for h in H)
    assert len(V)-ec+(fc if ec else 1)==2
   return 'planar'
  B,P,O=c;bn=5 if mode==1 else 6;pairs=PAIRS5 if mode==1 else PAIRS33
  assert len(B)==bn and len(set(B))==bn and all(natural(v) and v<n for v in B) and len(P)==len(pairs) and len(O)==n
  used=set(B);eidused=set();inverse=[(0,0)]*n
  for i,u in enumerate(B):inverse[u]=(1,i)
  for p,((vs,ids),(a,b)) in enumerate(zip(P,pairs)):
   assert len(vs)==len(ids)+1 and len(ids)>0 and vs[0]==B[a] and vs[-1]==B[b]
   assert all(natural(v) and v<n for v in vs) and len(set(vs))==len(vs)
   assert not set(vs[1:-1])&used;used.update(vs[1:-1])
   for j,u in enumerate(vs[1:-1],1):inverse[u]=(p+2,j)
   for u,v,i in zip(vs,vs[1:],ids):
    assert natural(i) and i<m and i not in eidused and u!=v and set(E[i])=={u,v};eidused.add(i)
  assert tuple(inverse)==O;return 'K5' if mode==1 else 'K33'
 except (AssertionError,ValueError,IndexError,TypeError,KeyError,AttributeError):return 'refused'
def panel():
 rng=random.Random(3592026);out=[];seen=set()
 def add(key,v,want,cohort,truth):
  if v in seen:return False
  seen.add(v);got=independent(v);assert got==want,(key,got,want)
  out.append(dict(key=key,input=pack(v),expected=want,cohort=cohort,truth=truth));return True
 primary=headliners();extra_cases=extra()
 for k,obj in primary+extra_cases:
  wanted=('planar','K5','K33')[obj[2]]
  add(k,obj,wanted,'headliner' if (k,obj) in primary else 'control',wanted)
 # Independent graph is nonplanar by verified explicit subdivision; all random rotations genuine, checked Euler obstruction.
 non=[obj for k,obj in primary+extra_cases if obj[2]]
 plan=[obj for k,obj in primary+extra_cases if not obj[2]]
 i=0
 while i<120:
  obj=non[i%len(non)];n,E,_,_=obj
  R=[[] for _ in range(n)]
  for j,(u,v) in enumerate(E):R[u].append(2*j);R[v].append(2*j+1)
  for r in R:rng.shuffle(r)
  false=make_rot(n,E,R);assert any(v-e+(f if e else 1)!=2 for v,e,f in comp_euler(false))
  if add(f'false-plan-{i:03d}',false,'refused','false-plan','nonplanar'):i+=1
 i=0;pl=[x for x in plan if x[0]>=6 and x[1]]
 while i<40:
  obj=pl[i%len(pl)];n,E,_,_=obj;mode=1+(i%2);bn=5 if mode==1 else 6;pairs=PAIRS5 if mode==1 else PAIRS33
  B=tuple(rng.sample(range(n),bn));O=[(0,0)]*n
  for j,b in enumerate(B):O[b]=(1,j)
  P=tuple(((B[a],B[b]),(rng.randrange(len(E)),)) for a,b in pairs)
  if add(f'false-nonplan-{i:03d}',(n,E,mode,(B,P,tuple(O))),'refused','false-nonplan','planar'):i+=1
 # Systematic one-location mutations, sample within each witness type; not false graph claims.
 pm=[];nm=[]
 for obj in plan:
  n,E,mode,c=obj;R,D,H,A=c
  for d,r in enumerate(D):
   for j in range(5):pm.append((obj[:3]+(replace(c,1,replace(D,d,replace(r,j,10000+d+j))),),'dart-field'))
  for i,r in enumerate(R):
   if r:pm.append((obj[:3]+(replace(c,0,replace(R,i,r+(r[0],))),),'rotation-repeat'))
  for i,r in enumerate(H):
   pm.append((obj[:3]+(replace(c,2,replace(H,i,r[:-1])),),'face-short'))
  for i,r in enumerate(A):
   for j in range(3):pm.append((obj[:3]+(replace(c,3,replace(A,i,replace(r,j,10000+i+j))),),'forest-field'))
  if D:pm.append((obj[:3]+(replace(c,1,D[:-1]),),'dart-missing'))
  if H:pm.append((obj[:3]+(replace(c,2,H+((H[0][0],),)),),'face-extra'))
 for obj in non:
  n,E,mode,c=obj;B,P,O=c
  for i,b in enumerate(B):
   nm.append((obj[:3]+(replace(c,0,replace(B,i,B[(i+1)%len(B)])),),'branch-repeat'))
  for i,(vs,es) in enumerate(P):
   nm.append((obj[:3]+(replace(c,1,replace(P,i,(vs,es[:-1]))),),'path-length'))
   nm.append((obj[:3]+(replace(c,1,replace(P,i,(replace(vs,0,B[(i+1)%len(B)]),es))),),'path-endpoint'))
   nm.append((obj[:3]+(replace(c,1,replace(P,i,(vs,replace(es,len(es)-1,len(E))))),),'edge-id'))
   if len(vs)>2:nm.append((obj[:3]+(replace(c,1,replace(P,i,(replace(vs,1,B[0]),es))),),'branch-internal'))
  for i,r in enumerate(O):
   nm.append((obj[:3]+(replace(c,2,replace(O,i,(r[0]+100,r[1]))),),'owner-role'))
   nm.append((obj[:3]+(replace(c,2,replace(O,i,(r[0],r[1]+100))),),'owner-pos'))
  nm.append((obj[:3]+(replace(c,1,P[:-1]),),'missing-path'))
 # Guarantee at least one per mutation category; then choose rest deterministic.
 for bank,limit,tag in [(pm,70,'plan-bad'),(nm,50,'non-bad')]:
  rng.shuffle(bank);categories=set(x[1] for x in bank);i=0
  for kind in sorted(categories):
   for obj,k in bank:
    if k==kind and independent(obj)=='refused' and add(f'{tag}-{i:03d}-{k}',obj,'refused',tag,'same true graph claim'):
     i+=1;break
  for obj,k in bank:
   if i>=limit:break
   if independent(obj)=='refused' and add(f'{tag}-{i:03d}-{k}',obj,'refused',tag,'same true graph claim'):i+=1
  assert i==limit
 # Malformed graph/whole-envelope controls (not counted as mathematical false).
 x=primary[0][1];n,E,mode,c=x;bad=[(),(n,E,0),x+(0,),replace(x,0,()),replace(x,2,3),replace(x,1,E+((0,n),)),replace(x,1,E+((0,),)),replace(x,1,E+((0,Case('truth',0,())),)),replace(x,3,()),replace(x,3,replace(c,0,c[0]+((),))),replace(x,3,replace(c,2,c[2]+((),))),replace(x,3,replace(c,3,c[3]+((0,0,0),)))]
 for i,v in enumerate(bad):assert add(f'malformed-{i:02d}',v,'refused','malformed','invalid envelope/graph/witness')
 assert len(out)==310,(len(out),len(seen))
 return out
if __name__=='__main__':
 rows=panel();(P/'PANEL.json').write_bytes(encode(rows))
 print('cases',len(rows),'headliners',[(k,(v[0],len(v[1]),sum(len(x) for x in v[3][2]) if v[2]==0 else len(v[3][1]))) for k,v in headliners()])
