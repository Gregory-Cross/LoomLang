"""Exact bound program20 public mathematical source census. No execution.
Per-quote numerical E4 caps are not bound on card0667."""
import pathlib,hashlib,json,sys,collections,math,functools
PIN='45a392e9b16e82e0b455e7bdae610807a2298b845d6913373d5046e3e99e5e2c'
def analyse(path):
 b=pathlib.Path(path).read_bytes();assert hashlib.sha256(b).hexdigest()==PIN
 D=json.loads(b)['program']['definitions'];counts={}
 def add(*v):
  r=collections.Counter()
  for p in v:r.update(p)
  return r
 def mx(*v):return collections.Counter({k:max(p.get(k,0) for p in v) for k in set().union(*(p.keys() for p in v))})
 def children(v):
  if v[0] in ('local','literal'):return []
  if v[0] in ('call','prim'):return v[2]
  if v[0] in ('get','let'):return v[1:]
  if v[0]=='length':return [v[1]]
  if v[0]=='case':return [v[3]]
  if v[0]=='case_of':return [v[1]]+[x[1] for x in v[3]]+([v[4]] if v[4] else [])
  raise ValueError(v)
 for f,d in D.items():
  S=d['sites'];seen=collections.Counter()
  def visit(k):
   seen[k]+=1;assert seen[k]==1,(f,k)
   for x in children(S[k]):visit(x)
  visit(d['root']);assert set(seen)==set(S)
 @functools.cache
 def body(f):
  S=D[f]['sites']
  def walk(k):
   v=S[k];t=v[0]
   if t in ('local','literal'):return collections.Counter({'read':1})
   if t=='let':return add(*(walk(x) for x in v[1:]))
   if t=='case_of':return add(walk(v[1]),mx(*[walk(x[1]) for x in v[3]],walk(v[4]) if v[4] else collections.Counter()))
   if t=='call':
    callee=v[1];local=collections.Counter({'call':1})
    return add(local,*(walk(x) for x in v[2]),body(callee) if callee in ('eq','lt','bit','neighbors') else collections.Counter())
   if t=='prim':return add(collections.Counter({v[1]:1}),*(walk(x) for x in v[2]))
   if t in ('get','length','case'):return add(collections.Counter({t:1}),*(walk(x) for x in children(v)))
   raise ValueError(v)
  return walk(D[f]['root'])
 for f in D:counts[f]=dict(sorted(body(f).items()))
 return counts
def nodes(n,k):return 1 if k==0 or k>n else 2*math.comb(n+1,k)-1
def cap(counts,n,s,t):
 c=collections.Counter({'entry':1})
 for name,m in [('main',1),('validRows',n+1),('sym',n*(n+1)),('search',nodes(n,s)+nodes(n,t))]:
  for op,num in counts[name].items():c[op]+=m*num
 return dict(sorted(c.items()))
if __name__=='__main__':
 counts=analyse(sys.argv[1]);n,s,t=(map(int,sys.argv[2:]) if len(sys.argv)>2 else (42,5,5))
 print(json.dumps(dict(bodies=counts,n=n,s=s,t=t,search_nodes=[nodes(n,s),nodes(n,t)],event_bounds=cap(counts,n,s,t)),indent=2))
