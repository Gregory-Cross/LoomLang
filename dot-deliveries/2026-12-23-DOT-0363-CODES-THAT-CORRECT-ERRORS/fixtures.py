"""Exact host GF2 constructions and independent certificate controls; no E3 proposer calls."""
from itertools import combinations
from collections import Counter
import random,json,hashlib
from checker import pack,unpack,encode,Case
from pathlib import Path
P=Path(__file__).resolve().parent
def bitsvec(a,n):return tuple((a>>i)&1 for i in range(n))
def bitmask(v):return sum(x<<i for i,x in enumerate(v))
def rank_and_dual(G,n):
 rows=[bitmask(g) for g in G];pivot=[];i=0
 for j in range(n):
  k=next((k for k in range(i,len(rows)) if rows[k]&(1<<j)),None)
  if k is None:continue
  rows[i],rows[k]=rows[k],rows[i]
  for k in range(len(rows)):
   if k!=i and rows[k]&(1<<j):rows[k]^=rows[i]
  pivot.append(j);i+=1
  if i==len(rows):break
 free=[j for j in range(n) if j not in pivot];H=[]
 for j in free:
  r=1<<j
  for k,p in enumerate(pivot):
   if rows[k]&(1<<j):r|=1<<p
  H.append(bitsvec(r,n))
 return len(pivot),tuple(H)
def dot(a,b):return sum(x*y for x,y in zip(a,b,strict=True))%2
def bank(G,n):
 # Host independent enumerate every coefficient integer and compute XOR of selected masks.
 masks=[bitmask(g) for g in G]
 def create(i):
  acc=0
  for j,m in enumerate(masks):
   if i&(1<<j):acc^=m
  return bitsvec(acc,n)
 assert len(G)<=16
 return tuple(create(i) for i in range(1<<len(G)))
def info(G,n):
 W=bank(G,n);unique=set(W);hist=Counter(sum(w) for w in unique)
 d=min((k for k in hist if k),default=0);k,H=rank_and_dual(G,n)
 assert len(unique)==1<<k and all(dot(g,h)==0 for g in G for h in H)
 assert rank_and_dual(H,n)[0]==n-k
 i=next((i for i,w in enumerate(W) if sum(w)==d),0)
 return k,d,dict(sorted(hist.items())),W,(bitsvec(i,len(G)),W[i]),H
def hamming(s):
 n=(1<<s)-1;G=[]
 for j in range(1,n+1):
  if j&(j-1)==0:continue
  G.append(tuple(int(i==j or (i&(i-1)==0 and i&j!=0)) for i in range(1,n+1)))
 H=tuple(tuple((i>>b)&1 for i in range(1,n+1)) for b in range(s-1,-1,-1))
 assert all(dot(g,h)==0 for g in G for h in H)
 return n,tuple(G),H
def extend(G):return tuple(g+(sum(g)%2,) for g in G)
def golay():
 support={0,1,5,6,7,9,11}
 return tuple(tuple(int(i-j in support) for i in range(23)) for j in range(12))
def rm(s):return ((1,)*(1<<s),)+tuple(tuple((i>>b)&1 for i in range(1<<s)) for b in range(s))
def standard():
 h7,G7,H7=hamming(3);h15,G15,H15=hamming(4);G23=golay()
 return [
 ('repetition5',5,((1,)*5,),1,5,1),
 ('even-parity5',5,tuple(tuple(int(j==i or j==4) for j in range(5)) for i in range(4)),4,2,2),
 ('Hamming7',h7,G7,4,3,1),
 ('Hamming15',h15,G15,11,3,1),
 ('extended-Hamming8',8,extend(G7),4,4,4),
 ('simplex7',7,H7,3,4,4),
 ('simplex15',15,H15,4,8,4),
 ('RM1-4',16,rm(4),5,8,4),
 ('Golay23',23,G23,12,7,1),
 ('extended-Golay24',24,extend(G23),12,8,4)]
def syndrome(H,I):
 a=0
 for r in H:a=2*a+(sum(r[i] for i in I)%2)
 return a
def strong_evidence(n,G,d,q,H=None):
 assert d>=q and (d-q)%2==0
 t=(d-q)//2
 if H is None:H=() if t==0 else rank_and_dual(G,n)[1]
 sets=[I for l in range(t+1) for I in combinations(range(n),l)]
 syn=[syndrome(H,I) for I in sets]
 sortedIndices=tuple(sorted(range(len(sets)),key=lambda z:(syn[z],z)))
 pos={i:j for j,i in enumerate(sortedIndices)}
 S=tuple((I,syn[i],pos[i]) for i,I in enumerate(sets))
 return H,q,t,S,sortedIndices
def certificate(n,G,mode=0,q=1,d=None,witness=None):
 k,d0,hist,W,w,H=info(G,n);d=d0 if d is None else d;w=w if witness is None else witness
 if mode==3:return (n,G,0,3,(),())
 if mode==0:return n,G,d,0,w,W
 if mode==1:return n,G,d,1,w,()
 return n,G,d,2,w,strong_evidence(n,G,d,q)
def natural(x):return type(x)==int and x>=0
def vec(x,n):return type(x)==tuple and len(x)==n and all(natural(a) and a<2 for a in x)
def independent(obj):
 """Independent literal table+syndrome-set checker; no lex-successor or E3 model shared."""
 try:
  assert type(obj)==tuple and len(obj)==6
  n,G,d,mode,w,ev=obj;assert natural(n) and natural(d) and natural(mode) and mode<=3 and type(G)==tuple and all(vec(r,n) for r in G)
  if mode==3:
   assert d==0 and w==()==ev and not any(any(g) for g in G);return 3
  assert d>0 and type(w)==tuple and len(w)==2
  a,x=w;assert vec(a,len(G)) and vec(x,n)
  word=tuple(sum(a[j]*G[j][i] for j in range(len(G)))%2 for i in range(n))
  assert word==x and sum(x)>0
  if mode==1:
   assert ev==() and sum(x)<d;return 1
  assert sum(x)==d
  if mode==0:
   W=bank(G,n);assert ev==W and all(not sum(z) or sum(z)>=d for z in W);return 0
  H,q,t,S,R=ev;assert type(H)==tuple and all(vec(h,n) for h in H)
  assert q in (1,2,4) and natural(q) and natural(t) and d==2*t+q and t<=n
  assert all(dot(g,h)==0 for g in G for h in H)
  assert all(sum(g)%q==0 for g in G)
  if q==4:assert all(dot(a,b)==0 for a in G for b in G)
  subsets=tuple(I for l in range(t+1) for I in combinations(range(n),l))
  assert type(S)==type(R)==tuple and len(S)==len(R)==len(subsets)
  assert sorted(R)==list(range(len(S))) and all(natural(i) for i in R)
  seen=set()
  for i,(I,sy,pos) in enumerate(S):
   assert I==subsets[i] and natural(sy) and sy==syndrome(H,I) and natural(pos) and pos<len(R) and R[pos]==i
   assert sy not in seen;seen.add(sy)
  assert all(S[R[i]][1]<S[R[i+1]][1] for i in range(len(R)-1))
  return 2
 except (AssertionError,ValueError,TypeError,IndexError,AttributeError,KeyError):return None
def replace(x,i,y):return x[:i]+(y,)+x[i+1:]
def scramble(G,n,rng):
 order=list(range(n));rng.shuffle(order);rows=list(G);rng.shuffle(rows)
 return tuple(tuple(r[i] for i in order) for r in rows)
def panel():
 rng=random.Random(3632026);out=[];seen=set();codes=[]
 def add(key,obj,expect,kind,truth,code=''):
  if obj in seen:return False
  seen.add(obj);got=independent(obj);assert got==expect,(key,got,expect)
  out.append(dict(key=key,input=pack(obj),expected=expect,cohort=kind,truth=truth,code=code));return True
 primary=[]
 for name,n,G,k,d,q in standard():
  kh,dh,hist,W,w,H=info(G,n);assert (kh,dh)==(k,d),(name,kh,dh)
  codes.append(dict(name=name,n=n,dimension=k,rows=len(G),minimum=d,weights=hist,G=pack(G),H=pack(H),witness=pack(w),q=q))
  p=(n,G,d,0,w,W);s=(n,G,d,2,w,strong_evidence(n,G,d,q))
  add(name+'-plain',p,0,'literature-plain','exact',name);add(name+'-strong',s,2,'literature-strong','exact',name);primary.extend([(name,p),(name,s)])
 # Dependent rows (including zero) and a zero column, rank-zero and strict counterexamples.
 h7,G7,H7=hamming(3)
 extra=[('dependent',3,((1,1,1),(1,1,1),(0,0,0)),1),('zero-column',8,tuple(g+(0,) for g in G7),1)]
 for name,n,G,q in extra:
  k,d,hist,W,w,H=info(G,n);codes.append(dict(name=name,n=n,dimension=k,rows=len(G),minimum=d,weights=hist,G=pack(G),H=pack(H),witness=pack(w),q=q))
  p=certificate(n,G,0,q);s=certificate(n,G,2,q)
  add(name+'-plain',p,0,'control','exact',name);add(name+'-strong',s,2,'control','exact',name);primary.extend([(name,p),(name,s)])
 for name,n,G in [('zero-rows',4,((0,)*4,(0,)*4)),('no-rows',5,()),('length-zero',0,((),()))]:
  add(name,certificate(n,G,3),3,'control','one-word',name)
 for name in ['Hamming7','Golay23','extended-Golay24','repetition5']:
  n,G,k,d,q=next((n,G,k,d,q) for a,n,G,k,d,q in standard() if a==name)
  add(name+'-too-large',certificate(n,G,1,q,d+1),1,'control','claim-too-large',name)
 # False exact claim with real witness of a larger weight and *genuine complete* plain table.
 small=[(name,n,G) for name,n,G,k,d,q in standard() if name in ('Hamming7','even-parity5','extended-Hamming8')]
 i=0
 while i<60:
  name,n,G=small[i%len(small)];G=scramble(G,n,rng);k,d,hist,W,w,H=info(G,n)
  candidates=[j for j,x in enumerate(W) if sum(x)>d];j=rng.choice(candidates);x=W[j];w=(bitsvec(j,len(G)),x)
  obj=(n,G,sum(x),0,w,W)
  if add(f'false-plain-{i:03d}',obj,None,'false-plain','claimed distance too large',name):i+=1
 # False strong with actual weight4 witness, valid even code/H and complete but colliding syndrome table.
 i=0;n=5;G0=next(G for name,n,G,k,d,q in standard() if name=='even-parity5')
 while i<20:
  G=scramble(G0,n,rng);k,d,hist,W,w,H=info(G,n);j=rng.choice([j for j,x in enumerate(W) if sum(x)==4]);w=(bitsvec(j,len(G)),W[j])
  obj=(n,G,4,2,w,strong_evidence(n,G,4,2,H))
  assert len(set(r[1] for r in obj[5][3]))<len(obj[5][3])
  if add(f'false-strong-{i:03d}',obj,None,'false-strong','claimed distance too large','even-parity5'):i+=1
 # Corrupt true certificate: targeted classes; keep affordable small codes only.
 pm=[];sm=[]
 for name,obj in primary:
  if name in ('Hamming15','Golay23','extended-Golay24'):continue
  n,G,d,mode,w,ev=obj;a,x=w
  bankp=pm if mode==0 else sm
  for i,b in enumerate(a):bankp.append((replace(obj,4,(replace(a,i,1-b),x)),'coeff'))
  for i,b in enumerate(x):bankp.append((replace(obj,4,(a,replace(x,i,1-b))),'word'))
  bankp.append((replace(obj,4,(a,x[:-1])),'witness-length'))
  if mode==0:
   bankp.append((replace(obj,5,ev[:-1]),'missing-word'))
   bankp.append((replace(obj,5,ev+((0,)*n,)),'extra-word'))
   bankp.append((replace(obj,5,replace(ev,0,replace(ev[0],0,1))),'zero-base'))
   for j,r in enumerate(ev[1:],1):
    i=j%n;bankp.append((replace(obj,5,replace(ev,j,replace(r,i,1-r[i]))),'word-transition'))
  else:
   H,q,t,S,R=ev
   bankp.extend([(replace(obj,5,replace(ev,1,3)),'q'),(replace(obj,5,replace(ev,2,t+1)),'t'),(replace(obj,5,replace(ev,3,S[:-1])),'missing-subset'),(replace(obj,5,replace(ev,4,R[:-1])),'missing-sort')])
   for j,row in enumerate(S):
    bankp.append((replace(obj,5,replace(ev,3,replace(S,j,replace(row,1,row[1]+1)))),'syndrome'))
    bankp.append((replace(obj,5,replace(ev,3,replace(S,j,replace(row,2,len(S))))),'position'))
    if row[0]:bankp.append((replace(obj,5,replace(ev,3,replace(S,j,replace(row,0,row[0]+(row[0][0],))))),'subset-duplicate'))
   if len(R)>1:bankp.append((replace(obj,5,replace(ev,4,replace(R,0,R[1]))),'sort-duplicate'))
   if H:bankp.append((replace(obj,5,replace(ev,0,replace(H,len(H)-1,replace(H[-1],n-1,1-H[-1][-1])))),'H-bit'))
 for choices,count,cohort in [(pm,50,'plain-bad'),(sm,60,'strong-bad')]:
  rng.shuffle(choices);i=0
  for kind in sorted({x[1] for x in choices}):
   for obj,label in choices:
    if label==kind and independent(obj) is None and add(f'{cohort}-{i:03d}-{kind}',obj,None,cohort,'true claim invalid evidence'):i+=1;break
  for obj,label in choices:
   if i>=count:break
   if independent(obj) is None and add(f'{cohort}-{i:03d}-{label}',obj,None,cohort,'true claim invalid evidence'):i+=1
  assert i==count
 # False too-large verdict (requested lower/equal d, not a refutation) and zero words.
 i=0;n=7;_,G0,_=hamming(3)
 while i<20:
  G=scramble(G0,n,rng);k,d,hist,W,w,H=info(G,n)
  claim=rng.randint(1,d)
  obj=(n,G,claim,1,w,())
  if add(f'false-too-large-{i:03d}',obj,None,'false-too-large','claim not too large','Hamming7'):i+=1
 x=primary[0][1];n,G,d,mode,w,ev=x
 bad=[(),x[:-1],x+(0,),replace(x,0,()),replace(x,1,G+((0,0),)),replace(x,1,G+((0,0,0,0,2),)),replace(x,2,0),replace(x,3,4),replace(x,4,((),())),(n,G,0,3,(),())]
 for i,v in enumerate(bad):assert add(f'malformed-{i:02d}',v,None,'malformed','outside format or false rank0')
 assert len(out)==251,(len(out),len(seen)) # 31 correct + 220 wrong
 return out,codes
if __name__=='__main__':
 a,c=panel();(P/'PANEL.json').write_bytes(encode(a));(P/'CODES.json').write_bytes(encode(c))
 print('cases',len(a),Counter(x['cohort']for x in a))
 for r in c:print(r['name'],r['n'],r['dimension'],r['minimum'],r['weights'])
