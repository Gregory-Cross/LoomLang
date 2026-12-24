"""Frozen public mathematical graph search, no evaluator, no price tariffs."""
import itertools,json,pathlib,random,sys
def graph(n,g):
 r=[0]*n
 for i,(u,v) in enumerate(itertools.combinations(range(n),2)):
  if (g>>i)&1:r[u]|=1<<v;r[v]|=1<<u
 return r
def data(n,s,t,r):return [n,s,t,r]
def forbidden(x):
 n,s,t,r=x
 if len(r)!=n or s<1 or t<1 or any(a>=2**n or a>>i&1 for i,a in enumerate(r)) or any((r[i]>>j&1)!=(r[j]>>i&1) for i in range(n) for j in range(n)):return ['truth',0]
 for k,mode in [(s,1),(t,2)]:
  if k>n:continue
  for xs in itertools.combinations(range(n),k):
   if all((r[i]>>j&1)==(mode==1) for i,j in itertools.combinations(xs,2)):return ['ramsey',mode]
 return ['ramsey',0]
def main(p,o):
 rows=[]
 def add(name,x,expected=None):rows.append(dict(name=name,input=x,expected=forbidden(x) if expected is None else expected))
 for n in range(5):
  for g in range(1<<(n*(n-1)//2)):
   r=graph(n,g)
   for s,t in itertools.product((1,2,3),repeat=2):add(f'n{n}g{g}s{s}t{t}',data(n,s,t,r))
 rng=random.Random(667)
 for n in (5,6,8,10,12,17):
  for i in range(24):
   r=graph(n,rng.randrange(1<<(n*(n-1)//2)));s,t=rng.choice([(3,3),(4,4),(5,5),(n+1,n+2),(1,1)])
   add(f'draw{n}-{i}',data(n,s,t,r))
  r=graph(n,0)
  add(f'wrongdiag{n}',data(n,3,3,[r[0]|1]+r[1:]))
  add(f'wrongasym{n}',data(n,3,3,[r[0]|2]+r[1:]))
  add(f'wrongwide{n}',data(n,3,3,r[:-1]+[1<<(n+3)]))
  add(f'wrongthreshold{n}',data(n,0,3,r))
 # Historical graph42 exact source input: don't recompute expected from observed model; stated bound data.
 for k in (1,2):add(f'shelf{k}',json.loads((p/f'input-{k}.json').read_text())['data'])
 j=json.loads((p/'graph-42.start.json').read_text());g=json.loads((p/'program.json').read_text());assert j['program']==g['program']
 def get(k):
  z=j['pool'][k]
  if type(z)==int:return z
  assert z[0]=='tuple';return [get(v) for v in z[1]]
 x=get(j['admissions'][j['offered'][0]]);add('shelf42',x,['ramsey',0])
 pathlib.Path(o).write_text(json.dumps(rows,separators=(',',':'))+'\n');print(len(rows))
if __name__=='__main__':main(pathlib.Path(sys.argv[1]),sys.argv[2])
