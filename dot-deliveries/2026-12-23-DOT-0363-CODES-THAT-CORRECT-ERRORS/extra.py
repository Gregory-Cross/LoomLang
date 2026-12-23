from model import *
from fixtures import hamming,info,bitsvec,independent
from itertools import permutations,islice
n,G,H=hamming(3);rows=[];seen=set()
with (P/'EXTRA-PREDICTIONS.jsonl').open('x') as f:
 for i,perm in enumerate(islice(permutations(range(n)),30)):
  A=tuple(tuple(g[j] for j in perm) for g in G);k,d,h,W,w,H=info(A,n);assert (k,d)==(4,3)
  j=next(j for j,w in enumerate(W) if sum(w)==4);x=n,A,4,0,(bitsvec(j,len(A)),W[j]),W
  assert independent(x) is None;raw=encode(pack(x));digest=sha(raw);assert digest not in seen;seen.add(digest)
  r=dict(key=f'extra-false-{i:02}',input=pack(x),expected=None,cohort='extra-false',code='Hamming7');q=model_one(r);assert q['status']=='MODEL_RETURN' and q['match'];f.write(compact(q)+'\n');f.flush();print(r['key'],q['W'],q['C'],flush=True)
