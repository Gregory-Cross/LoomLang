"""Draft entries for examples/allow.py. Return a candidate only on enumerated hand-proof domain.
Never promote these to PROVED before the pending source-specific kernel join/review.
"""
from formulas import walk,planar,colouring,bits
def nat(x):return type(x) is int and x>=0
def fields(x,n=None):return type(x) is tuple and (n is None or len(x)==n) and not (x and x[0]=='case')
def nums(x,n=None):return fields(x,n) and all(nat(v)for v in x)
def rows(x,n,k):return fields(x,n) and all(nums(r,k)for r in x)
def mx(v):return v if nat(v) else max((mx(x)for x in v),default=0) if fields(v) else 0
def walk_entry(x):
 if not fields(x,5):return None
 n,s,t,G,c=x
 if not all(nat(v) for v in (n,s,t)) or not (1<=s<=n and 1<=t<=n) or not fields(G):return None
 if not all(fields(e,3) and nat(e[0]) and nat(e[1]) and 1<=e[0]<=n and 1<=e[1]<=n and nums(e[2],2)for e in G):return None
 if not fields(c,5) or type(c[0]) is not int or c[0]!=0:return None
 _,S,T,P,path=c
 if not nums(S,n) or not nums(T,n) or not rows(P,n,2) or not nums(path):return None
 return walk(n,len(G),len(path),mx(x))
def planar_entry(x):
 if not fields(x,4):return None
 n,G,mode,c=x
 if not nat(n) or type(mode)is not int or mode!=0 or not fields(G) or not fields(c,4):return None
 if not all(nums(e,2) and all(v<n for v in e)for e in G):return None
 R,D,F,A=c;m=len(G)
 if not fields(R,n) or not all(nums(r)for r in R) or not rows(D,2*m,5) or not fields(F) or not all(nums(f)for f in F) or not rows(A,n,3):return None
 return planar(n,m,len(F),sum(map(len,R)),sum(map(len,F)),sum(i==r[0]for i,r in enumerate(A)),mx(x))
def code_bound(n,m,d):
 P=(1<<m)-1;B=bits(max(6,n,m,1<<m,d));p=bits(4*B+4)
 U=444+102*n+120*m+55*n*m+90*P+38*n*P
 Q=32+8*n+8*m+5*n*m+6*P+3*n*P
 A=12+7*n+9*m+2*n*m+4*P+2*n*P
 J=17+7*n+6*m+4*n*m+5*P+3*n*P
 H=12+2*m+P;F=3
 return 1+U+(4*B+4+4*p)*Q+(5*B+3+4*p)*A+(B+2)*J+(B+1)*H+3*F, 2*Q+B*(A+H)+2*F
def code_entry(x):
 if not fields(x,6):return None
 n,G,d,claim,witness,W=x
 if not nat(n) or not nat(d) or type(claim)is not int or claim!=0 or not fields(G) or not fields(witness,2) or not fields(W):return None
 m=len(G)
 # Compare supplied table length by its bit pattern; do not create a huge integer for an absent certificate.
 if not len(W) or len(W).bit_count()!=1 or len(W).bit_length()-1!=m:return None
 def binary(v,k):return nums(v,k) and all(b<=1 for b in v)
 if not all(binary(r,n)for r in G)or not binary(witness[0],m)or not binary(witness[1],n)or not all(binary(r,n)for r in W):return None
 return code_bound(n,m,d)
def colour_entry(x):
 if not fields(x,5):return None
 n,k,G,C,Q=x
 if not nat(n) or not nat(k) or k>n or not nums(G,n) or not nums(C,n)or not nums(Q,k):return None
 if any(v.bit_length()>n for v in G):return None
 l=bits(max(5,n))
 if any(bits(v)>l for v in C+Q):return None
 return colouring(n,k)
ENTRIES={'09-shortest-walk':walk_entry,'11-planar-triangle':planar_entry,'13-code-distance':code_entry,'20-colouring-certificate':colour_entry}
def candidate(name,x):
 f=ENTRIES.get(name);return f(x) if f else None
