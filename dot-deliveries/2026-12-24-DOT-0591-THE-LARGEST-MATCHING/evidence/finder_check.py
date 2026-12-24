"""Independent exhaustive small finite graph control, not the installed checker."""
import itertools,json,sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent/'delivery/shelf'))
from finder import find
def brute(L,R,E):
 best=0
 for choose in itertools.product(range(-1,R),repeat=L):
  selected=[(u,v) for u,v in enumerate(choose) if v>=0]
  if len({v for _,v in selected})==len(selected) and all(e in E for e in selected):best=max(best,len(selected))
 return best
count=0
for L in range(4):
 for R in range(4):
  allE=list(itertools.product(range(L),range(R)))
  for mask in range(1<<len(allE)):
   E={e for i,e in enumerate(allE) if mask>>i&1}
   d={'left':L,'right':R,'edges':[list(e) for e in sorted(E)]}
   c=find(d);m=[tuple(e) for e in c['matching']];lc=c['left_cover'];rc=c['right_cover']
   assert all(e in E for e in m)
   assert len({u for u,v in m})==len(m)==len({v for u,v in m})
   assert all(0<=u<L for u in lc) and all(0<=v<R for v in rc)
   assert all(u in lc or v in rc for u,v in E)
   assert len(m)==len(lc)+len(rc)==brute(L,R,E)
   count+=1
print(json.dumps({'domain':'all labelled bipartite simple graphs, each side 0..3','graphs':count,'matches':count,'method':'independent Cartesian enumeration of partial injections and direct cover checks'}))
