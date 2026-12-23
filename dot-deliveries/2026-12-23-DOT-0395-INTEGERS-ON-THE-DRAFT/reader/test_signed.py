import resource
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
def pack(x):return (0,x) if x>=0 else (1,-x-1)
def unpack(z):
 t,u=z
 assert type(t) is int and t in (0,1) and type(u) is int and u>=0
 return u if t==0 else -u-1
def div_case(a,b):
 ap,u=a;bp,v=b
 if b==(0,0):return ((0,0),a)
 D=v if bp==0 else v+1
 k,s=divmod(u,D)
 if ap==0:
  q=(0,k) if bp==0 or k==0 else (1,k-1)
  return q,(0,s)
 return ((1,k) if bp==0 else (0,k+1)), (0,D-1-s)
hand=[(0,0,0,0),(7,0,0,7),(-7,0,0,-7),(0,3,0,0),(0,-3,0,0),(7,3,2,1),(7,-3,-2,1),(-7,3,-3,2),(-7,-3,3,2),(6,3,2,0),(6,-3,-2,0),(-6,3,-2,0),(-6,-3,2,0),(2,5,0,2),(2,-5,0,2),(-2,5,-1,3),(-2,-5,1,3),(-1,1,-1,0),(-1,-1,1,0),(1,-1,-1,0)]
for a,b,q,r in hand:
 out=div_case(pack(a),pack(b));assert out==(pack(q),pack(r));print(a,b,out)
for a in range(-32,33):
 for b in range(-32,33):
  Q,R=div_case(pack(a),pack(b));q,r=unpack(Q),unpack(R)
  assert Q==pack(q) and R==pack(r)
  if b==0:assert (q,r)==(0,a)
  else:
   assert a==b*q+r and 0<=r<abs(b)
   k=a//abs(b);assert (q,r)==(k if b>0 else -k,a-k*abs(b))
print('PASS 20 frozen hand, 4225 host-model pairs; no Loom run')
