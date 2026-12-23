import ctypes as c,random,json,sys,hashlib,resource
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
class Nat(c.Structure):_fields_=[('count',c.c_size_t),('limbs',c.POINTER(c.c_uint32))]
P=c.POINTER(Nat);lib=c.CDLL(sys.argv[1]);lib.m1_nat_clear.argtypes=[P]
for op in ('mul','and','or','xor','shl','shr'):
 f=getattr(lib,'n7_'+op);f.argtypes=[P,P,P];f.restype=c.c_bool
lib.n7_divmod.argtypes=[P,P,P,P];lib.n7_divmod.restype=c.c_bool
def value(x):
 assert x.count and x.limbs and (x.count==1 or x.limbs[x.count-1])
 return sum(int(x.limbs[i])<<(32*i)for i in range(x.count))
def nat(x):
 n=max(1,(x.bit_length()+31)//32);a=(c.c_uint32*n)(*[(x>>(32*i))&0xffffffff for i in range(n)]);return Nat(n,a),a
count=0;dig=hashlib.sha256()
def pair(x,y):
 global count
 X,ax=nat(x);Y,ay=nat(y)
 expected={'mul':x*y,'and':x&y,'or':x|y,'xor':x^y}
 for op,z in expected.items():
  o=Nat();assert getattr(lib,'n7_'+op)(c.byref(o),c.byref(X),c.byref(Y));assert value(o)==z;lib.m1_nat_clear(c.byref(o))
 q,r=Nat(),Nat();assert lib.n7_divmod(c.byref(q),c.byref(r),c.byref(X),c.byref(Y));assert (value(q),value(r))==(divmod(x,y)if y else(0,x));lib.m1_nat_clear(c.byref(q));lib.m1_nat_clear(c.byref(r))
 k=y%257;K,ak=nat(k)
 for op,z in [('shl',x<<k),('shr',x>>k)]:
  o=Nat();assert getattr(lib,'n7_'+op)(c.byref(o),c.byref(X),c.byref(K));assert value(o)==z;lib.m1_nat_clear(c.byref(o))
 assert value(X)==x and value(Y)==y
 count+=1;dig.update(f'{x:x},{y:x}\n'.encode())
for x in range(64):
 for y in range(64):pair(x,y)
print('small',count,dig.hexdigest(),flush=True)
rng=random.Random(407);seen=set()
while len(seen)<100000:
 i=len(seen);a,b=(rng.randint(1,24),rng.randint(1,24)) if i<99000 else (rng.randint(1,256),rng.randint(1,256)) if i<99900 else (rng.randint(257,2048),rng.randint(1,2048))
 x,y=rng.getrandbits(a),rng.getrandbits(b)
 if (x,y)in seen:continue
 seen.add((x,y));pair(x,y)
 if len(seen)%10000==0:print('drawn',len(seen),count,dig.hexdigest(),flush=True)
for w in (1,2,31,32,33,63,64,65,127,128,129,256,512,1024,2048):
 nums=(0,1,(1<<w)-1,1<<w,(1<<w)+1)
 for x in nums:
  for y in nums:pair(x,y)
for x in [0,1,2**2048-1]:
 X,ax=nat(x);Y,ay=nat(1<<128)
 o=Nat();assert lib.n7_shr(c.byref(o),c.byref(X),c.byref(Y)) and value(o)==0;lib.m1_nat_clear(c.byref(o))
 ok=lib.n7_shl(c.byref(o),c.byref(X),c.byref(Y));assert ok==(x==0)
 if ok:assert value(o)==0;lib.m1_nat_clear(c.byref(o))
 else:assert not o.count and not o.limbs
print('complete',count,'huge shift controls 6',dig.hexdigest(),flush=True)
