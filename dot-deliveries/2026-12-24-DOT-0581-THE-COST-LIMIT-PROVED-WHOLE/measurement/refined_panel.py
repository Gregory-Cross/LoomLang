import pathlib,json,random,collections,statistics
import measure as M
import old_bound as B
from refined import refined
Q=M.Q
def prime_panel():
 rng=random.Random(577)
 # Recreate RNG advance from the frozen 0577 pair generators, without accessing their unbound programs.
 for _ in range(80):
  rng.randrange(256);rng.randrange(256)
 primes=[2,3,5,7,11,13,17,19,23,29,31,37,41,43]
 generators=[(n,g) for n in primes[1:] for g in range(2,n) if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q,k in M.factor(n-1))]
 rng.shuffle(generators)
 for j in range(120):
  n,g=generators[j//3];p=M.cert(n);p['g']=g
  if j%3==1:
   p['factors'][-1]['t']+=1+j//3
  if j%3==2:
   m=j%4
   if m==0:v=(n,j,())
   elif m==1:v=(n,('case','claim',3,0,(42,j)))
   elif m==2:v=(n,('case','claim',3,0,('case','pcert',2,1,(n+100+j,()))))
   else:v=(n,('case','claim',3,0,('case','pcert',2,0,(1,j))))
  else:v=M.adapt08({'question':{'n':n},'evidence':{'proof':p}})
  yield 'fresh-'+str(j),v
 for p in sorted(M.item('08').glob('input-*.json')):
  yield p.stem,M.adapt08(M.load(p)['data'])
prior=next((Q/'inputs/dot-deliveries').glob('*0577*'))/'measurement'
rows={}
for p in prior.glob('RATIOS-*.jsonl'):
 for l in p.read_text().splitlines():
  r=json.loads(l)
  if r['program']=='08':rows[r['id']]=r
grp=collections.defaultdict(list)
for i,v in prime_panel():
 r=rows[i];assert r['start_value_sha']==M.sha(M.raw(v)),i
 old=B.bound(v);new=refined(v);paid=r['paid'];assert tuple(r['formula'])==old
 assert all(x<=y<=z for x,y,z in zip(paid,new,old)),(i,paid,new,old)
 rec=dict(id=i,old=old,new=new,paid=paid,old_ratio=[o/x if x else None for o,x in zip(old,paid)],new_ratio=[o/x if x else None for o,x in zip(new,paid)])
 print(json.dumps(rec,separators=(',',':')))
 cat='shelf' if i.startswith('input') else ('right','wrong','malformed')[int(i[6:])%3]
 grp[cat].append(rec)
import sys
for cat,g in grp.items():
 print(cat,'count',len(g),'strict',sum(r['old']!=r['new'] for r in g),'new ratios',[(min(a),statistics.median(a),max(a)) if a else None for j in range(2) for a in [[r['new_ratio'][j] for r in g if r['new_ratio'][j] is not None]]],file=sys.stderr)
