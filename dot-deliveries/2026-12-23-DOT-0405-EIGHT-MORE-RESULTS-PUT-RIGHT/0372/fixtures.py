"""Construct finite educational game graphs, independent labels and local certificate verifier."""
from checker import *
from collections import deque,Counter
from itertools import product
from functools import lru_cache

def end(row):
 u,t,m=row;return t if t else 3-u if not m else 0

def labels_independent(R):
 # Retrograde queue, independent of certificate ranks and generator's attractor rounds.
 n=len(R);rev=[[] for _ in R];labels=[0]*n;count=[len(r[2]) for r in R];q=deque()
 for i,r in enumerate(R):
  for j in r[2]:rev[j].append(i)
  lab=end(r)
  if lab:labels[i]=lab
  if lab in (1,2):q.append(i)
 while q:
  j=q.popleft();w=labels[j]
  for i in rev[j]:
   if labels[i]:continue
   u=R[i][0]
   if w==u:labels[i]=w;q.append(i)
   else:
    count[i]-=1
    if count[i]==0:labels[i]=w;q.append(i)
 return tuple(x or 3 for x in labels)

def attract(R,w):
 n=len(R);rank={i:0 for i,row in enumerate(R) if end(row)==w};t=0
 while True:
  add=[]
  for i,(u,terminal,M) in enumerate(R):
   if i in rank or end(R[i]):continue
   if (any(x in rank for x in M) if u==w else all(x in rank for x in M)):add.append(i)
  if not add:return rank
  t+=1;assert t<=n;rank.update({i:t for i in add})

def certificate(R,start=0):
 n=len(R);W={w:attract(R,w) for w in (1,2)};assert not set(W[1])&set(W[2]);lab=[1 if i in W[1] else 2 if i in W[2] else 3 for i in range(n)];assert tuple(lab)==labels_independent(R)
 C=[]
 for i,(u,t,M) in enumerate(R):
  w=lab[i];r=W[w][i] if w!=3 else 0
  if end(R[i]):ch=n
  elif w==3:ch=next(j for j,x in enumerate(M) if lab[x]==3)
  elif u==w:ch=next(j for j,x in enumerate(M) if lab[x]==w and W[w][x]<r)
  else:ch=n
  C.append((w,r,ch))
 return R,tuple(C),start,lab[start]

def independent(root):
 try:
  R,C,s,w=root;n=len(R);assert type(R)==type(C)==tuple and n>0 and len(C)==n and type(s)==type(w)==int and 0<=s<n and 1<=w<=3
  for u,t,M in R:
   assert type(u)==type(t)==int and u in (1,2) and 0<=t<=3 and type(M)==tuple and all(type(j)==int and 0<=j<n for j in M) and tuple(sorted(set(M)))==M and (not t or not M)
  for a,b,c in C:assert type(a)==type(b)==type(c)==int and 1<=a<=3 and 0<=b<=n and 0<=c<=n
  # Independent global game value plus local strategy proof obligations for exact supplied table.
  assert tuple(x[0] for x in C)==labels_independent(R) and C[s][0]==w
  for i,(u,t,M) in enumerate(R):
   lab,r,k=C[i]
   if end(R[i]):assert (lab,r,k)==(end(R[i]),0,n)
   elif lab==3:assert r==0 and k<len(M) and C[M[k]][0]==3 and all(C[j][0]!=u for j in M)
   elif u==lab:assert r>0 and k<len(M) and C[M[k]][0]==lab and C[M[k]][1]<r
   else:assert r>0 and k==n and all(C[j][0]==lab and C[j][1]<r for j in M)
  return w
 except (AssertionError,TypeError,IndexError,ValueError,KeyError):return None

def makegraph(start,succ):
 # Canonical BFS state keys, sorted adjacency by numeric ID after exploration.
 ids={start:0};states=[start];R=[]
 for x in states:
  u,t,children=succ(x);L=[]
  for y in children:
   if y not in ids:ids[y]=len(states);states.append(y)
   L.append(ids[y])
  R.append((u,t,tuple(sorted(set(L)))))
 return tuple(R),states

def nim(h):
 def succ(s):
  a,u=s;return u,0,tuple((a[:i]+(j,)+a[i+1:],3-u) for i in range(len(a)) for j in range(a[i]))
 R,X=makegraph((tuple(h),1),succ);L=labels_independent(R)
 for (a,u),w in zip(X,L):
  b=0
  for t in a:b^=t
  assert w==(u if b else 3-u)
 return R,X

def takeaway(k):
 def succ(s):
  a,u=s;return u,0,tuple((a-j,3-u) for j in (1,2) if a>=j)
 R,X=makegraph((k,1),succ);assert all(w==(u if a%3 else 3-u) for (a,u),w in zip(X,labels_independent(R)))
 return R,X

LINES=((0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6))
def terminal(b):
 w={b[a] for a,c,d in LINES if b[a]!=0 and b[a]==b[c]==b[d]};assert len(w)<=1
 return next(iter(w)) if w else 3 if 0 not in b else 0

def ttt(b,u):
 def succ(s):
  b,u=s;t=terminal(b);return u,t,() if t else tuple((b[:i]+(u,)+b[i+1:],3-u) for i in range(9) if not b[i])
 R,X=makegraph((tuple(b),u),succ)
 # Independent minimax on immutable board cells, not constructed graph or attractor.
 @lru_cache(None)
 def score(a,u):
  # Independent rows/column/diagonal layout assembled, terminal priority before expanding.
  line=[a[0:3],a[3:6],a[6:9],a[0:9:3],a[1:9:3],a[2:9:3],(a[0],a[4],a[8]),(a[2],a[4],a[6])]
  if (1,1,1) in line:return 1
  if (2,2,2) in line:return -1
  if 0 not in a:return 0
  s=[]
  for i,x in enumerate(a):
   if x==0:
    q=list(a);q[i]=u;s.append(score(tuple(q),3-u))
  return max(s) if u==1 else min(s)
 mp={1:1,-1:2,0:3};assert all(mp[score(a,t)]==w for (a,t),w in zip(X,labels_independent(R)))
 return R,X

def chain(n):return tuple([(1,1,())]+[(1,0,(i-1,)) for i in range(1,n)])
def replace(t,i,x):return t[:i]+(x,)+t[i+1:]

def main():
 panel=[];meta={};seen=set();objects={}
 def add(key,obj,expected,cohort):
  assert independent(obj)==expected,(key,independent(obj),expected);x=pack(obj);k=sha(encode(x));assert k not in seen,key;seen.add(k);panel.append(dict(key=key,input=x,expected=expected,cohort=cohort))
 def base(key,R,exp,states=None,start=0,cohort='game'):
  x=certificate(R,start);assert x[-1]==exp,(key,x[-1],exp);objects[key]=x;add(key,x,exp,cohort);meta[key]=dict(n=len(R),m=sum(len(r[2]) for r in R),labelCounts=dict(Counter(x[0] for x in x[1])),maxRank=max(r[1] for r in x[1]),start=start,expected=exp,states=states);print(key,meta[key]['n'],meta[key]['m'],exp,meta[key]['maxRank'],flush=True)
 base('dead-end',((1,0,()),),2)
 base('preterminal',((2,1,()),),1)
 base('forced-chain',chain(4),1,start=3)
 # Distinct from reader: self-loop draw with losing exit; draw terminal explicitly separate.
 base('cycle-draw',((1,0,(0,1)),(2,2,())),3)
 base('escape-cycle',((1,0,(0,1)),(2,0,(2,3)),(1,1,()),(2,1,())),1)
 R,X=takeaway(7);base('take-away7',R,1,X)
 R,X=nim((1,2,3));base('Nim-123',R,2,X)
 R,X=ttt((1,2,1,2,1,0,0,0,0),2);base('tic-tac-toe-late',R,1,X)
 base('terminal-draw',((1,3,()),),3,cohort='control')
 R,X=ttt((0,)*9,1);base('tic-tac-toe-full',R,3,X,cohort='full-game')
 # 60 distinct tiny graph variants: fixed terminal P1 at start plus varied unreachable terminals/self-loops.
 kinds=((1,1,()),(2,1,()),(1,2,()),(2,2,()),(1,3,()),(2,3,()))
 for i,tail in enumerate(product(kinds,repeat=3)):
  if i>=60:break
  x=certificate(((1,1,()),)+tail)
  for w in (2,3):add(f'false-{i:02}-{w}',replace(x,3,w),None,'false-claim')
 # 12 families ×10, vary the number of legal terminal draw padding positions to make unique inputs.
 for j in range(10):
  extra=((2,3,()),)*j
  # known p1 win by edge to 2, legal losing alternative3, opponent state1 all win to2.
  R=((1,0,(1,2,3)),(2,0,(2,)),(1,1,()),(1,2,()))+extra;x=certificate(R);n=len(R);C=x[1]
  # draw with both nonloss strategies; 0 must choose1; 1 chooses0; loser endpoints available.
  RD=((1,0,(1,3)),(2,0,(0,2)),(1,1,()),(2,2,()))+extra;Y=certificate(RD);CD=Y[1]
  # cycle forced into alleged winner (both owner1 choose), invalid equal/decreasing cyclic rankings.
  RC=((1,0,(1,)),(2,0,(0,)))+extra;Q=certificate(RC);CQ=replace(replace(Q[1],0,(1,2,0)),1,(1,1,len(RC)));Q=replace(replace(Q,1,CQ),3,1)
  variants=[('owner-unreachable',replace(x,0,replace(R,3,(3,2,())))),('dest',replace(x,0,replace(R,0,(1,0,(1,2,n))))),('terminal-edge',replace(x,0,replace(R,2,(1,1,(2,))))),('duplicate',replace(x,0,replace(R,0,(1,0,(1,2,2,3))))),('cert-shape',replace(x,1,replace(C,3,(2,0)))),('choice-index',replace(x,1,replace(C,0,(1,C[0][1],n)))),('chosen-losing',replace(x,1,replace(C,0,(1,C[0][1],2)))),('rank-cycle',Q),('opponent-all',replace(x,0,replace(R,1,(2,0,(2,3))))),('draw-chosen-losing',replace(Y,1,replace(CD,0,(3,0,1)))),('draw-all',replace(Y,0,replace(RD,0,(1,0,(1,2,3))))),('end-rank',replace(x,1,replace(C,2,(1,1,n))))]
  for k,bad in variants:add(f'bad-{k}-{j:02}',bad,None,'bad-evidence')
 assert len(panel)==250,len(panel);(P/'PANEL.json').write_bytes(encode(panel));(P/'GAMES.json').write_bytes(encode(meta));print('panel',len(panel),'wrong',240,flush=True)
if __name__=='__main__':main()
