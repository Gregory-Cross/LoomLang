from math import gcd,lcm,isqrt
a=1786772701928802632268715130455793
b=1059683225053915111058165141686995
print('gcd',gcd(a,b))
M=720
ps=[]
s=bytearray(b'\x01')*100001;s[:2]=b'\x00\x00'
for i in range(2,isqrt(len(s)-1)+1):
 if s[i]:s[i*i::i]=b'\x00'*len(s[i*i::i])
rows=[]
for p in range(2,len(s)):
 if not s[p]:continue
 x,y=0,1
 for m in range(1,M+1):
  x,y=y,(x+y)%p
  if x==0:break
 else:continue
 if M%m:continue
 x,y=a%p,b%p
 for r in range(m):
  if x==0:rows.append((p,r,m));break
  x,y=y,(x+y)%p
print(rows)
cov=set()
for p,r,m in rows:cov.update(range(r,M,m))
print('covered',len(cov),'miss',list(set(range(M))-cov)[:80])
