"""Candidate exact graph allowance, ordinary E3 model only; no semantic certificate precheck.
Raw tuple encoding as documented. Public run.py adapter at base permits distance only.
"""
GRAPH_SHA256='1be2d86c3b92b0f43b69939c2abd30b6798ddbff6930560efc52a59d43845250'
def bits(n):return max(1,n.bit_length())
def plus(*ps):return tuple(sum(p[i] for p in ps) for i in range(2))
def scale(k,p):return tuple(k*x for x in p)
def grant(row, negative_local=90):
 n,m,p,M=(row[k] for k in ('n','m','p','M'))
 D=bits(max(6,n,m,p,M,3*M,(p+1)*M)); U=(1,0); Q=(4*D+4+4*bits(4*D+4),2); A=(5*D+3+4*bits(4*D+4),D); S=(5*D+2+4*bits(4*D+4),D); J=(2*D+2,0); L=(D+1,D); T=(3*D+4,4); F=(D+2,2)
 def bill(*counts):return plus(*(scale(c,b) for c,b in zip(counts,[U,Q,A,S,J,L,T,F])))
 def split(k,step,end):return plus(scale(k,step),end)
 sc=plus(scale(5,U),Q); vertex=plus(scale(9,U),scale(2,sc)); natok=plus(scale(3,U),sc)
 signed=plus(bill(21,0,0,0,2,1,0,0),scale(3,sc),scale(2,natok)); end=plus(scale(3,U),Q)
 mask=plus(scale(8,U),L,sc,split(n,plus(bill(14,1,1,0,1,0,0,0),sc),end))
 pot=plus(scale(8,U),L,sc,split(n,plus(bill(13,1,1,0,1,0,0,0),signed),end))
 edgevalid=plus(bill(19,0,0,0,3,1,0,0),sc,scale(2,vertex),signed)
 edgesvalid=split(m,plus(bill(15,1,1,0,1,0,0,0),edgevalid),end)
 fwd=plus(bill(11,0,0,2,2,0,0,0),scale(2,sc)); ineq=plus(bill(13,0,4,0,6,0,0,0),sc)
 fe=plus(bill(42,0,0,6,9,0,0,0),scale(2,fwd),scale(4,sc),ineq)
 ef=split(m,plus(bill(16,1,1,0,1,0,0,0),fe),end); fw=split(m,plus(bill(17,1,1,0,3,0,0,0),fwd),end)
 def bounded(k):return plus(scale(14,U),L,sc,split(k,plus(bill(37,1,3,1,7,0,0,0),vertex,sc),bill(5,1,0,0,0,0,1,0)))
 if row['route']=='finite':branch=plus(bill(101,0,2,8,18,2,0,1),scale(10,sc),scale(2,mask),pot,ef,bounded(p))
 elif row['route']=='noPath':branch=plus(bill(29,0,0,2,3,1,0,0),scale(3,sc),mask,fw)
 else:
  # All frozen negative panel inputs use empty prewalk, 1-edge cycle, and n-1 postwalk.
  branch=plus(bill(negative_local,0,0,2,10,5,0,0),scale(9,sc),vertex,bounded(row['pre']),bounded(row['cyc']),bounded(row['post']))
 dispatch=plus(scale(33,U),J,scale(3,sc),branch)
 return plus(U,bill(43,0,0,0,5,2,0,0),scale(2,sc),scale(2,vertex),natok,edgesvalid,dispatch)

def tup(x,k=None):return type(x) is tuple and (k is None or len(x)==k)
def nat(x):return type(x) is int and x>=0
def vec(x,k=None):return tup(x,k) and all(nat(a) for a in x)
def pair(x):return vec(x,2) and (x[0]==0 or x[1]==0)
def describe(x):
 if not tup(x,5):return None
 n,s,t,G,c=x
 if not (nat(n) and nat(s) and nat(t) and 1<=s<=n and 1<=t<=n and tup(G) and tup(c) and c and nat(c[0])):return None
 if not all(tup(e,3) and nat(e[0]) and nat(e[1]) and 1<=e[0]<=n and 1<=e[1]<=n and pair(e[2]) for e in G):return None
 mode=c[0]; m=len(G)
 if mode==0:
  if not tup(c,5):return None
  _,S,T,P,path=c
  if not (vec(S,n) and vec(T,n) and tup(P,n) and all(pair(p) for p in P) and vec(path)):return None
  r=dict(route='finite',n=n,m=m,p=len(path))
 elif mode==1:
  if not (tup(c,2) and vec(c[1],n)):return None
  r=dict(route='noPath',n=n,m=m,p=0)
 elif mode==2:
  if not (tup(c,5) and nat(c[1]) and all(vec(v) for v in c[2:])):return None
  pre,cyc,post=map(len,c[2:]);r=dict(route='negative',n=n,m=m,p=max(pre,cyc,post),pre=pre,cyc=cyc,post=post)
 else:return None
 def maxima(v):
  if nat(v):return v
  return max((maxima(a) for a in v),default=0)
 r['M']=maxima(x)
 return r
def valid(x):return describe(x) is not None
def allowance(x):
 r=describe(x)
 if r is None:raise ValueError('outside proved right-form domain')
 return grant(r)
def entry(name,graph_sha256,x,profile='a3b-pair'):
 if name!='09-shortest-walk' or graph_sha256!=GRAPH_SHA256 or profile!='a3b-pair' or not valid(x):return None
 return allowance(x)
