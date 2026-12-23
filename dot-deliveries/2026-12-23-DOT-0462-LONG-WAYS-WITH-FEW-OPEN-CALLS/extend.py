import pathlib,json,sys,copy
from programs import Q,D,emit,prime,R
meta=json.loads((D/'GENERATED-BINDINGS.json').read_text())
primes,_=R.chain()
rows,q=primes[200]
k=(10**299-1+q-1)//q;k+=k%2
for j in range(20000):
 n=(k+2*j)*q+1
 a=R.witness(n,q,k+2*j)
 if a:
  v=[copy.deepcopy(rows)+[[n,k+2*j,a]],n];assert len(str(n))==300 and R.oracle_prime(v)
  for s in ('old','tail'):emit('prime300-'+s,prime('prime',s),v,1,meta)
  break
else:raise RuntimeError('300 digit search cap')
v=[[[3,1,2]],3]
assert R.oracle_prime(v)
for s in ('old','tail'):emit('prime1-one-row-'+s,prime('prime',s),v,1,meta)
(D/'GENERATED-BINDINGS.json').write_text(json.dumps(meta,indent=2)+'\n')
print('added',len(meta))
