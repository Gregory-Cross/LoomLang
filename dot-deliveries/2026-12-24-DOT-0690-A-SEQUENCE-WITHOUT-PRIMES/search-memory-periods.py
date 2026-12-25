from math import gcd,lcm,isqrt
a=1786772701928802632268715130455793;b=1059683225053915111058165141686995
s=bytearray(b'\x01')*1000001;s[:2]=b'\x00\x00'
for i in range(2,isqrt(len(s)-1)+1):
 if s[i]:s[i*i::i]=b'\x00'*len(s[i*i::i])
# Candidate periods smooth with modest common lcm, generate primes by recurrence only at needed ranks.
# Rank of apparition divides p±1 for p other than 2,5 (not necessary assumption; final verifies).
periods=[720,1440,2160,2880,5040,2520,3600,7200,10080,15120,30240]
for M in periods:
 ds=[d for d in range(1,M+1) if M%d==0]
 rows=[]
 for p in range(2,len(s)):
  if not s[p]:continue
  if p not in (2,5) and gcd(M,p-1)<3 and gcd(M,p+1)<3:continue
  # compute F_M mod p by exact fast doubling
  def f(n):
   if not n:return 0,1
   x,y=f(n//2);u=x*((2*y-x)%p)%p;v=(x*x+y*y)%p
   return (v,(u+v)%p) if n&1 else (u,v)
  if f(M)[0]:continue
  for m in ds:
   if not f(m)[0]:break
  x,y=a%p,b%p
  for r in range(m):
   if x==0:rows.append((p,r,m));break
   x,y=y,(x+y)%p
 cov=set()
 for p,r,m in rows:cov.update(range(r,M,m))
 print(M,len(cov),len(rows),rows,flush=True)
 if len(cov)==M:break
