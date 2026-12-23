"""Symbolic n6/7 price envelopes. Only integer partitions of vertex-cycle lengths."""
import math,json
from pathlib import Path
P=Path(__file__).parent
def partitions(n,lo=1):
 if n==0:yield ()
 else:
  for a in range(lo,n+1):
   for tail in partitions(n-a,a):yield (a,)+tail
def by_type(n):
 p=math.factorial(n);num=0;rows=[]
 for a in partitions(n):
  z=1
  for k in set(a):u=a.count(k);z*=k**u*math.factorial(u)
  multiplicity=p//z
  c=sum(k//2 for k in a)+sum(math.gcd(x,y) for i,x in enumerate(a) for y in a[i+1:])
  contribution=multiplicity*(1<<c);num+=contribution
  rows.append((a,multiplicity,c,contribution))
 assert sum(r[1] for r in rows)==p and num%p==0
 return num//p,rows
def envelope(n,q):
 m=n*(n-1)//2;p=math.factorial(n);L=1<<m
 # Bounds on invoked bodies, intentionally conservative; see REPORT.
 V=20+(n+2)**2+5*(m+2)+p*(20+4*(n+2)**2+4*(m+n+2)*(n+2))
 def G(k):return 2+k*(2*m+10)
 def S(k):return 2+k*((p+1)*(m+3)+5)
 F={'canonical':V+G(L)+S(L),'burnside':V+p*(m*(m+1)+3*m+8)+q+11,'certify':V+G(q)+S(q)+q*(p+2)+10}
 # 543 maximum sites observed from all three exact n4 static docs.
 M=p*L;B=max(1,M.bit_length());Pwidth=(4*B+4).bit_length();w=5*B+4+4*Pwidth;c=max(B,2)
 arms={}
 for f,x in F.items():
  E=1+543*x;arms[f]={'body_bound':x,'paid_bound':E,'W_bound':E*w,'C_bound':E*c}
 return dict(n=n,m=m,L=L,p=p,q=q,B=B,event_W=w,event_C=c,arms=arms)
out=[]
for n in (6,7):
 q,rows=by_type(n);d=envelope(n,q);d['cycle_type_rows']=rows;out.append(d);print(json.dumps(d))
(P/'ESTIMATES.json').write_text(json.dumps(out,indent=2)+'\n')
