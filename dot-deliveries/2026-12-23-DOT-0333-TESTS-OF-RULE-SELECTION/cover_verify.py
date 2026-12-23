"""Independently check finite minimum by exhaustive masks of nondominated cover sets."""
from pathlib import Path
import json,itertools,sys
p=Path(sys.argv[1]);d=json.load(p.open());cover={k:sum(1<<(int(f[1:])-1) for f in v) for k,v in d['cover'].items()};U=(1<<25)-1
for field in ('minimum','minimum_normal_protected'):
 opt=d[field];mandatory=opt['mandatory'];initial=0
 for k in mandatory:initial|=cover[k]
 rem=U&~initial;opts=set(v&rem for v in cover.values())-{0};opts=[v for v in opts if not any(v!=w and v|w==w for w in opts)];assert len(opts)<=16
 best=len(opts)+1;tested=0
 for b in range(1<<len(opts)):
  tested+=1;v=0
  for j,x in enumerate(opts):
   if b>>j&1:v|=x
  if v==rem:best=min(best,b.bit_count())
 got=0
 for k in opt['selected']:got|=cover[k]
 assert got==U and len(mandatory)+best==opt['size']==len(opt['selected']);print(field,'mandatory',len(mandatory),'nondominated',len(opts),'exhaustive subsets',tested,'min size',opt['size'],'PASS')
