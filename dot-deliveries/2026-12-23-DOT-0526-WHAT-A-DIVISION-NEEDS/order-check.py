"""Reorder one zero load to last; exactly B load actions with descending dividend access."""
import json
cases=0
for a in range(1,401):
 for b in range(1,a+1):
  B=b+1;K=a-b+1
  load=[(B-1,None)]+[(i,i+K) for i in reversed(range(b-1))]+[(b-1,K-1)]
  assert len(load)==B and len({i for i,_ in load})==B
  reads=[j for _,j in load if j is not None]
  reads.extend(range(K-2,-1,-1))
  assert reads==list(range(a-1,-1,-1))
  cases+=1
print(json.dumps({'width_pairs':cases,'all_descending_no_repeat':True}))
