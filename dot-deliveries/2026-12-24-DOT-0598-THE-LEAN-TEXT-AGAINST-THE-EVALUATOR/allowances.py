import json,sys
from pathlib import Path
# frozen one-higher / one-lower grant rules, predicted full prices from page model, not Lean
src,prices,dst=(Path(s) for s in sys.argv[1:4])
ds=src.read_bytes().split(b'\n')[:-1]; ps=prices.read_bytes().split(b'\n')[:-1]
assert len(ds)==len(ps)==100
n=0
with dst.open('wb') as f:
 for i,(dd,pp) in enumerate(zip(ds,ps)):
  d=json.loads(dd);p=json.loads(pp)['ordinary']['projection']
  assert p['end'][0]=='return'
  w,c=p['paid']; assert w>0
  for what,a,b in [('exact',w,c),('w-minus',w-1,c),('c-minus',w,c-1),('both-minus',w-1,c-1),('larger',w+1,c+1)]:
   if b<0:continue
   d['grant']={'W':a,'C':b};d['start']=f'around{i:03d}-{what}'
   f.write(json.dumps(d,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()+b'\n');n+=1
print(n)
