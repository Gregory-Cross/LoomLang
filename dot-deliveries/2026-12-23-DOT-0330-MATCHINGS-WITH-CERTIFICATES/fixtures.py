"""Deterministic educational fixture proposer; independent direct certificate oracle."""
from checker import *
import itertools

def make_graph(m,n,edges):
 return tuple(tuple(j for j in range(1,n+1) if (i,j) in edges) for i in range(1,m+1))
def witness(m,n,G):
 # finite augmenting paths for example labels; each right visited once/search
 R=[0]*n
 def dfs(i,seen):
  for j in G[i-1]:
   if j in seen:continue
   seen.add(j)
   if R[j-1]==0 or dfs(R[j-1],seen):
    R[j-1]=i;return True
  return False
 for i in range(1,m+1):dfs(i,set())
 L=[0]*m
 for j,i in enumerate(R,1):
  if i:L[i-1]=j
 S={i for i in range(1,m+1) if L[i-1]==0};T=set()
 frontier=list(sorted(S))
 while frontier:
  i=frontier.pop()
  for j in G[i-1]:
   if j==L[i-1] or j in T:continue
   T.add(j)
   if R[j-1] and R[j-1] not in S:S.add(R[j-1]);frontier.append(R[j-1])
 cert=Case("certificate",0,(tuple((x,int(i not in S)) for i,x in enumerate(L,1)),tuple((x,int(j in T)) for j,x in enumerate(R,1))))
 hall=Case("certificate",1,(tuple((0,int(i in S)) for i in range(1,m+1)),tuple((0,int(j in T)) for j in range(1,n+1)))) if S else None
 return cert,hall
def encode_graph(m,n,G,rep,cert):
 payload=G if rep else tuple(tuple(int(j in row) for j in range(1,n+1)) for row in G)
 return (m,n,Case("representation",rep,payload),cert)
def graph_and_claim(obj):
 def need(p):
  if not p:raise ValueError()
 def tup(x,k):need(type(x) is tuple and len(x)==k)
 try:
  tup(obj,4);m,n,g,c=obj
  need(nat(m) and nat(n));need(isinstance(g,Case) and g.name=="representation" and g.tag in (0,1))
  tup(g.payload,m);E=set()
  for i,row in enumerate(g.payload,1):
   need(type(row) is tuple)
   if g.tag==0:
    tup(row,n);need(all(nat(t) and t in (0,1) for t in row))
    E.update((i,j) for j,b in enumerate(row,1) if b)
   else:
    need(all(nat(j) and 1<=j<=n for j in row))
    need(tuple(sorted(set(row)))==row);E.update((i,j) for j in row)
  need(isinstance(c,Case) and c.name=="certificate" and c.tag in (0,1))
  tup(c.payload,2);A,B=c.payload
  tup(A,m);tup(B,n)
  for side,k in ((A,n),(B,m)):
   for p in side:
    tup(p,2);a,b=p;need(nat(a) and a<=k and nat(b) and b in (0,1))
  MA={(i,a) for i,(a,b) in enumerate(A,1) if a}
  MB={(a,j) for j,(a,b) in enumerate(B,1) if a}
  SA={i for i,(a,b) in enumerate(A,1) if b}
  SB={j for j,(a,b) in enumerate(B,1) if b}
  if c.tag==0:
   need(MA==MB and MA<=E and len(MA)==len(SA)+len(SB))
   need(all(i in SA or j in SB for i,j in E))
   return "largest matching",f"matching={len(MA)}=cover; every edge covered"
  need(not MA and not MB and len(SB)<len(SA))
  need(all(i not in SA or j in SB for i,j in E))
  return "no complete matching",f"N(S) subset T, |T|={len(SB)}<|S|={len(SA)}"
 except (ValueError,TypeError,AttributeError):return "refused","at least one exact premise failed"
def brute(m,n,G):
 # independent finite maximum size via all partial injective assignments; only small examples.
 def rec(i,R):
  if i==m:return 0
  return max([rec(i+1,R)]+[1+rec(i+1,R|{j}) for j in G[i] if j not in R])
 return rec(0,set())
def graphs():
 specs=[
 ("empty",0,0,set()),("right-only",0,3,set()),("left-only",3,0,set()),
 ("isolated",1,1,set()),("unit",1,1,{(1,1)}),
 ("complete23",2,3,{(i,j) for i in range(1,3) for j in range(1,4)}),
 ("bottleneck",4,3,{(1,1),(2,1),(3,2),(3,3),(4,3)}),
 ("alternating",4,4,{(1,1),(1,2),(2,1),(3,2),(3,3),(4,4)}),
 ("complete55",5,5,{(i,j) for i in range(1,6) for j in range(1,6)}),
 ("ladder8",8,8,{(i,j) for i in range(1,9) for j in range(1,9) if abs(i-j)<=1})]
 for name,m,n,E in specs:yield name,m,n,make_graph(m,n,E)
def replace(x,path,value):
 if not path:return value
 i,*tail=path
 if isinstance(x,Case):
  assert i=="payload";return Case(x.name,x.tag,replace(x.payload,tail,value))
 return x[:i]+(replace(x[i],tail,value),)+x[i+1:]
def planned():
 seen=set()
 def put(name,x,kind,edit,source):
  key=(x,kind)
  if key in seen:return
  seen.add(key)
  expected,reason=graph_and_claim(x)
  assert kind!="positive" or expected!="refused"
  if kind=="negative":assert edit
  yield dict(name=name,obj=x,kind=kind,edit=edit,source=source,expected=expected,reason=reason)
 positives=[]
 for name,m,n,G in graphs():
  c,h=witness(m,n,G)
  assert sum(a!=0 for a,b in c.payload[0])==brute(m,n,G)
  for variant,cert in (("max",c),("hall",h)):
   if cert is None:continue
   for rep in (0,1):
    s=f"{name}-{variant}-"+("sparse" if rep else "dense");x=encode_graph(m,n,G,rep,cert)
    yield from put(s,x,"positive","",s)
    if rep:positives.append((s,x))
 # Fixed one-slot mutation enumeration, round robin over graph/claims so Hall included.
 pools=[]
 for s,x in positives:
  A,B=x[3].payload;raw=[]
  def mut(path,val,label):
   y=replace(x,path,val)
   if y!=x:raw.append((y,label))
  for k,side in enumerate((A,B)):
   p=(3,"payload",k)
   for val,label in ((0,"wrong-kind"),(side+((0,0),),"extra"),(side[:-1],"truncated")):mut(p,val,f"side{k}-{label}")
   for i,(mate,mark) in enumerate(side):
    # atomic replacement of one mate or mark; no simultaneous repair
    for t in (0,1,2,3,4,5,6,7,8,9,10,(),Case("truth",1,())):
     mut(p+(i,0),t,f"side{k}-{i}-mate={t}")
    for t in (0,1,2,(),Case("truth",1,())):mut(p+(i,1),t,f"side{k}-{i}-mark={t}")
    mut(p+(i,), (mate,mark,0),f"side{k}-{i}-extra")
    mut(p+(i,), mate,f"side{k}-{i}-scalar")
  mut((3,),Case("certificate",1-x[3].tag,x[3].payload),"claim-switch")
  mut((3,),Case("truth",1,x[3].payload),"wrong-claim")
  pools.append((s,raw))
 made=0
 for k in range(max(map(lambda p:len(p[1]),pools))):
  for s,raw in pools:
   if k>=len(raw):continue
   x,edit=raw[k]
   got=list(put(f"mutation-{made:03d}",x,"negative",edit,s))
   if got:
    made+=1;yield from got
    if made>=260:break
  if made>=260:break
 assert made==260
 # Whole-input separate one-field controls including nonedges and malformed last row.
 for s,x in positives:
  if s not in ("bottleneck-max-sparse","ladder8-max-sparse","left-only-hall-sparse"):continue
  G=x[2].payload
  for k,row in enumerate((0,(),(0,), (1,1), (999,), (2,1))):
   if not G:continue
   y=replace(x,(2,"payload",len(G)-1),row)
   if y!=x:yield from put(f"{s}-graph-edit{k}",y,"graph-control","last graph row",s)
  yield from put(f"{s}-outer-extra",x+(0,),"graph-control","outer extra",s)
  yield from put(f"{s}-negative-size",((),)+x[1:],"graph-control","nonnatural dimension",s)
  yield from put(f"{s}-wrong-rep",replace(x,(2,),Case("truth",1,G)),"graph-control","wrong graph tag",s)
 # Explicit two genuine mathematical premise failures, not just shape.
 # Reciprocal mate pair on nonexistent edge with cover equal size, and submaximum empty matching with empty cover.
 for name,m,n,G,L,R in [
  ("missing-matching-edge",1,1,((),),((1,1),),((1,0),)),
  ("submaximum",1,1,((1,),),((0,0),),((0,0),)),
  ("duplicate-left-vertex",2,2,((1,),(1,)),((1,1),(1,1)),((1,0),(0,0))),
  ("uncovered-late-edge",2,2,((1,),(2,)),((1,1),(0,0)),((1,0),(0,0)))]:
  x=encode_graph(m,n,G,1,Case("certificate",0,(L,R)))
  yield from put(name,x,"graph-control","fixed witness fault",name)
 for rep,ns in ((1,(16,32,64,128,256,512,1024,2048,4096,8192,16384)),(0,(16,32,64,128,256,512))):
  for n in ns:
   G=tuple((i,) for i in range(1,n+1))
   c=Case("certificate",0,(tuple((i,1) for i in range(1,n+1)),tuple((i,0) for i in range(1,n+1))))
   yield from put(f"scale-{'sparse' if rep else 'dense'}-{n}",encode_graph(n,n,G,rep,c),"scale","",f"diagonal-{n}")
