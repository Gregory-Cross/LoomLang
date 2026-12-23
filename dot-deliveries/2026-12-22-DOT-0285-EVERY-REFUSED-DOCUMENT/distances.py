"""Byte edit distance between each supplied candidate and stated neighbor, not global minimization."""
from pathlib import Path
import json,collections
# Bit-vector edit distance; independent small DP checks supporting distances.
def edit(a,b):
 if not a:return len(b)
 pe={}
 for i,c in enumerate(a):pe[c]=pe.get(c,0)|(1<<i)
 mask=(1<<len(a))-1;pv=mask;mv=0;s=len(a);last=1<<(len(a)-1)
 for c in b:
  eq=pe.get(c,0);xv=eq|mv;xh=((((eq&pv)+pv)^pv)|eq)&mask
  ph=(mv|~(xh|pv))&mask;mh=pv&xh
  s+=bool(ph&last)-bool(mh&last)
  ph=((ph<<1)|1)&mask;mh=(mh<<1)&mask
  pv=(mh|~(xv|ph))&mask;mv=ph&xv
 return s
def dp(a,b):
 r=list(range(len(a)+1))
 for j,x in enumerate(b,1):
  z=[j]
  for i,y in enumerate(a,1):z.append(min(z[-1]+1,r[i]+1,r[i-1]+(x!=y)))
  r=z
 return r[-1]
from itertools import product
strings=[bytes(p) for n in range(5) for p in product((0,1),repeat=n)]
assert all(edit(a,b)==dp(a,b) for a in strings for b in strings)
out=[]
for f in sorted(Path('.').glob('DOCUMENTS-*.jsonl'))+[Path('SUPPLEMENT.jsonl')]:
 for line in f.read_text().splitlines():
  x=json.loads(line);a=bytes.fromhex(x['bad_hex']);b=bytes.fromhex(x['healthy_hex'])
  cost=edit(a,b);assert (cost==0)==(a==b)
  out.append(dict(name=x['name'],bad_bytes=len(a),healthy_bytes=len(b),edit_distance=cost,global_minimum=(cost==1 and x['expected'][0]!='admitted')))
Path('DISTANCES.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in out))
print('Tiny DP cross-check',len(strings)**2,'pairs. Distance: ',collections.Counter(r['edit_distance'] for r in out),'unit-edits',sum(r['global_minimum'] for r in out))
