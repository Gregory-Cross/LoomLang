import random,hashlib,json,collections
from integer import evaluate
rng=random.Random(490)
edges=[0,1,-1,2,-2]+[x for n in range(1,65) for i in (-1,0,1) for x in (2**n+i,-2**n+i)]
def pair(i):
 if i<100:return edges[i],edges[-i-1]
 if i%2:return rng.choice(edges),rng.choice(edges)
 return tuple(rng.randrange(-(1<<rng.randrange(1,65)),1<<rng.randrange(1,65)) for _ in range(2))
def en(x):return ('P',x) if x>=0 else ('N',-x-1)
def expected(op,x,y):
 if op=='fromNat':return en(abs(x))
 if op=='toNat':return ('Defined',x) if x>=0 else ('Undefined',)
 if op=='neg':return en(-x)
 if op=='add':return en(x+y)
 if op=='sub':return en(x-y)
 if op=='mul':return en(x*y)
 if op=='compare':return (x>y)-(x<y)
 if y==0:return ('Undefined',)
 q=x//abs(y);r=x-q*abs(y)
 return ('Defined',en(q if y>0 else -q),r)
counts=collections.Counter();hasher=hashlib.sha256();signs=collections.Counter()
pairs=[pair(i) for i in range(2000)]
# ensure explicitly zero divisors and all sign quadrants without resampling
pairs[:9]=[(0,0),(1,0),(-1,0),(7,3),(-7,3),(7,-3),(-7,-3),(0,-1),(0,1)]
for x,y in pairs:
 signs[(str((x>0)-(x<0)),str((y>0)-(y<0)))]+=1
 for op in ('fromNat','toNat','neg','add','sub','mul','divmod','compare'):
  args=(abs(x),) if op=='fromNat' else (en(x),) if op in ('toNat','neg') else (en(x),en(y))
  r=evaluate(op,*args);assert r['value']==expected(op,x,y),(op,x,y,r)
  assert r['W']==sum(r['parts']) and r['W']>0 and r['C']>=1
  assert evaluate(op,*args,grant=(r['W']-1,r['C']))['status']=='WorkCheck'
  assert evaluate(op,*args,grant=(r['W'],r['C']-1))['status']=='ConstructionCheck'
  assert evaluate(op,*args,grant=(r['W'],r['C']))['debit']==[r['W'],r['C']]
  counts[op]+=1;hasher.update(json.dumps([op,x,y,r],sort_keys=True).encode()+b'\n')
print('pair signs',dict(signs))
print('exact comparisons',dict(counts),'allowance controls',sum(counts.values())*3,'digest',hasher.hexdigest())
for op,args in [('fromNat',(0,)),('toNat',(en(-1),)),('neg',(en(-1),)),('add',(en(-8),en(7))),('sub',(en(-2),en(-3))),('mul',(en(-3),en(-5))),('divmod',(en(-7),en(3))),('divmod',(en(7),en(-3))),('divmod',(en(-7),en(-3))),('divmod',(en(-2),en(0)))]:
 print(op,args,evaluate(op,*args))
