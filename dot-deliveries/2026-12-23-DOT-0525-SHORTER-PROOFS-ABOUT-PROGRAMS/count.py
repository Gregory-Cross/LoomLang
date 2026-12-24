from pathlib import Path
import re, json
import sys
d=Path(sys.argv[1])/'dot-deliveries'
math={'Pell','Period','WalkMath','WalkInvariant'}
loc={'RejectSites','Shelf10','ShortestShelf','SiteSearch'}
general={'Inverse','InverseExample','LocalEval','RoadComparison','ShelfAudit'}
out={}
for k in ('0516','0512'):
 p=next(d.glob('*'+k+'*'))
 fs=sorted(p.glob('Pell10-integration.patch.part*.txt')) if k=='0516' else sorted(p.glob('PATCH-*.patch'))
 s=b''.join(f.read_bytes() for f in fs).decode()
 rows=[]; cur=None
 for l in s.splitlines():
  if l.startswith('+++ b/'):
   path=l[6:]
   cur=None
   if '/Programs/' in path and path.endswith('.lean'):
    name=Path(path).stem
    role='mathematics' if name in math else 'site/representation' if name in loc else 'generic/audit' if name in general else 'program computation/price'
    cur={'path':path,'role':role,'physical_added':0,'nonblank_added':0};rows.append(cur)
  elif l.startswith('diff --git '):cur=None
  elif cur is not None and l.startswith('+') and not l.startswith('+++'):
   cur['physical_added']+=1;cur['nonblank_added']+=bool(l[1:].strip())
 out[k]={'modules':rows,'totals':{r:{c:sum(a[c] for a in rows if a['role']==r) for c in ('physical_added','nonblank_added')} for r in sorted(set(a['role'] for a in rows))}}
print(json.dumps(out,indent=2))
