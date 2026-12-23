"""Frozen finite panel and three independent count methods. No actual Loom execution."""
import json,itertools,sys,collections,time,hashlib,platform
from pathlib import Path
from program import run,make_doc,text_program
sys.setrecursionlimit(30000)
P=Path(__file__).parent
expected=[1,1,2,4,11,34,156]
def catalog(n):
 edges=list(itertools.combinations(range(n),2));pos={e:i for i,e in enumerate(edges)}
 ps=tuple(itertools.permutations(range(n)))
 routes=tuple(tuple(pos[tuple(sorted((p[x],p[y])))] for x,y in edges) for p in ps)
 return len(edges),ps,routes
def bits(m,v):return tuple((v>>(m-1-i))&1 for i in range(m))
def image(m,route,x):
 y=0
 for i in route:y=(y<<1)|((x>>(m-1-i))&1)
 return y
def canonical_count(m,rs):
 assigned=set();representatives=[];checks=0
 for x in range(1<<m):
  if x in assigned:continue
  reps=set(image(m,r,x) for r in rs);checks+=len(rs)
  if checks>1_000_000:raise RuntimeError('CAPPED action images')
  assert min(reps)==x and not (assigned&reps);assigned.update(reps);representatives.append(x)
 assert len(assigned)==1<<m
 return representatives,checks
def burnside_count(m,rs):
 histogram=collections.Counter()
 for r in rs:
  unseen=set(range(m));c=0
  while unseen:
   x=min(unseen);y=x
   while y in unseen:unseen.remove(y);y=r[y]
   assert y==x;c+=1
  histogram[c]+=1
 num=sum((1<<c)*multiplicity for c,multiplicity in histogram.items())
 q,rem=divmod(num,len(rs));assert rem==0
 return q,dict(sorted(histogram.items())),num
def adjacent_count(n):
 # Newly derive generators directly by relabelling edge endpoints; no route catalogue.
 edges=list(itertools.combinations(range(n),2));m=len(edges)
 pos={e:i for i,e in enumerate(edges)}
 swaps=[]
 for a in range(n-1):
  def swap(v):return a+1 if v==a else a if v==a+1 else v
  swaps.append(tuple(pos[tuple(sorted((swap(x),swap(y))))] for x,y in edges))
 seen=set();count=checks=0
 for x in range(1<<m):
  if x in seen:continue
  seen.add(x);queue=[x];count+=1
  while queue:
   z=queue.pop()
   for s in swaps:
    # deliberately different bit update: position -> image position
    y=sum(1<<(m-1-s[i]) for i in range(m) if z&(1<<(m-1-i)))
    checks+=1
    if checks>2_000_000:raise RuntimeError('CAPPED adjacent swaps')
    if y not in seen:seen.add(y);queue.append(y)
 assert len(seen)==1<<m
 return count,checks
results=[]
for n in range(7):
 m,ps,rs=catalog(n)
 reps,work=canonical_count(m,rs)
 bc,hist,num=burnside_count(m,rs)
 ac,swaps=adjacent_count(n)
 assert len(reps)==bc==ac==expected[n]
 data=dict(n=n,m=m,labelled=1<<m,permutations=len(rs),normal=len(reps),images=work,burnside=bc,cycles=hist,burnside_numerator=num,third=ac,swaps=swaps)
 print('CENSUS',json.dumps(data),flush=True)
 if n<=5:
  graph=tuple(bits(m,x) for x in range(1<<m));reps2=tuple(bits(m,x) for x in reps)
  for f,inp in [('canonical',(n,ps,rs,graph)),('burnside',(n,ps,rs)),('certify',(n,ps,rs,reps2))]:
   t=time.monotonic();v,price,misses=run(f,inp);assert v==expected[n]
   print('MODEL',n,f,v,price,'misses',misses,'seconds',round(time.monotonic()-t,3),flush=True)
   data[f]={'value':v,'W':price[0],'C':price[1],'paid':price[2],'cache_misses':misses}
   if n==4:
    doc=make_doc(f,inp,price,f+'-n4')
    (P/('START-'+f+'.json')).write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf-8')
  if n==4:
   (P/'CERTIFICATE.json').write_text(json.dumps({'n':4,'vertices':ps,'routes':rs,'representatives':reps2,'normal_integers':reps},indent=2)+'\n')
   # Change one aspect of certificate; fixed before running.
   badroutes=list(rs);p=list(badroutes[1]);p[0]=p[1];badroutes[1]=tuple(p)
   notcanon=next(bits(m,x) for x in range(1<<m) if x not in reps)
   tests={'omission':(n,ps,rs,reps2[1:]),'duplicate':(n,ps,rs,tuple(sorted(reps2+(reps2[0],)))),
     'noncanonical':(n,ps,rs,tuple(sorted(reps2+(notcanon,)))),
     'nonbinary':(n,ps,rs,((2,)*m,)+reps2[1:]),
     'bad-route':(n,ps,tuple(badroutes),reps2),
     'missing-permutation':(n,ps[1:],rs[1:],reps2),
     'unsorted':(n,ps,rs,tuple(reversed(reps2)))}
   results_controls=[]
   for name,a in tests.items():
    v,price,misses=run('certify',a);assert v==0,(name,v)
    print('REFUSE',name,price,flush=True);results_controls.append({'name':name,'result':v,'price':price})
   (P/'CONTROLS.json').write_text(json.dumps(results_controls,indent=2)+'\n')
 results.append(data)
 (P/'RESULTS.json').write_text(json.dumps(results,indent=2)+'\n')
(P/'PROGRAMS.txt').write_text(text_program()+'\n')
print('PASS',platform.python_version(),flush=True)
