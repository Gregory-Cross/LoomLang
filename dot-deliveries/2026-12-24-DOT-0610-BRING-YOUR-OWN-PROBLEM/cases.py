from pathlib import Path
import json
P=Path(__file__).resolve().parent/'cases'
def put(name,k,lines,s,expect):
 (P/f'{name}.txt').write_text('\n'.join(lines)+'\n');(P/f'{name}.json').write_text(json.dumps(s)+'\n')
 return [name,k,expect]
rows=[]
for n in (2,8):
 a=[f'p bipartite {n} {n} {n}']+[f'e {i} {i}' for i in range(1,n+1)]
 for bad in (False,True):
  m=list(range(1,n+1))
  if bad:m[-1]=1
  rows.append(put(f'match-{n}-{bad}','matching',a,dict(mates=m,left=list(range(1,n+1)),right=[]),0 if bad else 1))
for n in (3,12):
 a=[f'p max {n} {n-1}','n 1 s',f'n {n} t']+[f'a {i} {i+1} 2' for i in range(1,n)]
 for bad in (False,True):
  fs=[2]*(n-1)
  if bad:fs[-1]=3
  rows.append(put(f'flow-{n}-{bad}','flow',a,dict(flows=fs,cut=[1],value=2),0 if bad else 1))
for n in (3,7):
 a=[[j,j+1] for i in range(1,n) for j in range(i,0,-1)]
 for bad in (False,True):
  b=a[:-1] if bad else a
  rows.append(put(f'sort-{n}-{bad}','sorting',[f'p comparators {n} {len(b)}']+[f'c {i} {j}' for i,j in b],{},'sorting.1' if bad else 'sorting.0'))
(P/'panel.json').write_text(json.dumps(rows,indent=2)+'\n')
