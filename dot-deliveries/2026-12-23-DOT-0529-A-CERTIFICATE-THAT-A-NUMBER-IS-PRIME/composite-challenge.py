"""Arithmetic inspection of frozen composite candidates; no evaluator runs."""
import json,collections,math
from pathlib import Path
p=Path(__file__).parent
rows=collections.Counter();carm=[]
for l in (p/'CORPUS.jsonl').open():
 x=json.loads(l)
 if x['kind'] not in ('composite','carmichael'):continue
 n,nodes=x['data'];root=nodes[-1];g=root[1]
 qs=[nodes[ix][0] for ix,k in root[2]]
 assert all(q>1 for q in qs) and math.prod(nodes[ix][0]**k for ix,k in root[2])==n-1
 full=pow(g,n-1,n)==1;partial=sum(pow(g,(n-1)//q,n)!=1 for q in qs)
 rows[(x['kind'],len(qs),partial,full,g!=1)]+=1
 if x['kind']=='carmichael':
  # Enumerate every reduced residue, a finite direct verification.
  count=sum(math.gcd(a,n)==1 for a in range(1,n))
  bad=sum(math.gcd(a,n)==1 and pow(a,n-1,n)!=1 for a in range(1,n))
  composite=any(n%d==0 for d in range(2,math.isqrt(n)+1))
  assert composite and bad==0
  carm.append((n,count,bad,g,len(qs),partial))
with (p/'COMPOSITE-CHALLENGE.tsv').open('w') as f:
 print('kind\tdistinct_q\tpartial_nonidentity\tfermat_pass\tnontrivial_g\tcases',file=f)
 for k,n in sorted(rows.items()):print(*k,n,sep='\t',file=f)
with (p/'CARMICHAEL.tsv').open('w') as f:
 print('n\tcoprime_residues_tested\tfermat_failures\tcandidate_g\tdistinct_q\tpartial_nonidentity',file=f)
 for x in carm:print(*x,sep='\t',file=f)
print('Best-wrong Fermat-pass candidates',sum(n for k,n in rows.items() if k[0]=='composite' and k[3]),'nontrivial',sum(n for k,n in rows.items() if k[0]=='composite' and k[4]))
