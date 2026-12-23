import integers as I
import random,math,hashlib,json, pathlib
def encode(x):return I.P(x) if x>=0 else I.N(-x-1)
def decode(x):assert x[0] in (0,1) and type(x[1])==int and x[1]>=0;return x[1] if x[0]==0 else -x[1]-1
r=random.Random(4612026)
boundary=[0,1,-1]+[s*n for k in (1,2,31,32,63,64,127,128,255,256,512) for n in (2**k-1,2**k,2**k+1) for s in (-1,1)]
pairs=[(boundary[i%len(boundary)],boundary[(i*17+3)%len(boundary)]) for i in range(400)]
for j in range(4600):
 a,b=(r.getrandbits(r.randrange(513))*r.choice((-1,1)) for i in range(2))
 pairs.append((a,0 if j%37==0 else b))
h=hashlib.sha256();ns={}
for a,b in pairs:
 x,y=encode(a),encode(b)
 assert I.compare(x,y)==(a>b)-(a<b)
 for name,got,e in [('neg',I.neg(x),-a),('add',I.add(x,y),a+b),('sub',I.sub(x,y),a-b),('mul',I.mul(x,y),a*b),('frompair',I.frompair(abs(a),abs(b)),abs(a)-abs(b))]:
  assert got==encode(e) and decode(got)==e,name
 assert I.absval(x)==abs(a)
 q,z=map(decode,I.qr(x,y))
 if b:
  U,V=divmod(a,abs(b));assert (q,z)==(U if b>0 else -U,V)
  assert q*b+z==a and 0<=z<abs(b)
 else:assert (q,z)==(0,a)
 g,c,d=map(decode,I.gcd_factors(x,y));assert g==math.gcd(a,b) and g*c==a and g*d==b and (g==0 or math.gcd(c,d)==1)
 ns[str((a<0,b<0,b==0))]=ns.get(str((a<0,b<0,b==0)),0)+1
 h.update(json.dumps([a,b,q,z,g,c,d]).encode()+b'\n')
print(json.dumps(dict(pairs=len(pairs),checks_per_pair=9,sign_counts=ns,oracle_sha256=h.hexdigest())))
# determinant 3x3 by Leibniz, polynomial Horner, gcd certificate.
M=[[-2,3,4],[5,-1,2],[7,8,-3]]
import itertools
d=I.P(0)
for perm in itertools.permutations(range(3)):
 v=I.P(1)
 for i,j in enumerate(perm):v=I.mul(v,encode(M[i][j]))
 if sum(perm[i]>perm[j] for i in range(3) for j in range(i+1,3))%2:v=I.neg(v)
 d=I.add(d,v)
assert decode(d)==sum((-1)**sum(p[i]>p[j]for i in range(3)for j in range(i+1,3))*math.prod(M[i][p[i]]for i in range(3))for p in itertools.permutations(range(3)))
c=[-3,2,-5,7];p=I.P(0)
for k in reversed(c):p=I.add(I.mul(p,encode(-4)),encode(k))
assert decode(p)==sum(k*(-4)**i for i,k in enumerate(c))
print('det=',decode(d),'gcd certificate=',tuple(map(decode,I.gcd_factors(encode(-84),encode(30)))),'poly=',decode(p))
