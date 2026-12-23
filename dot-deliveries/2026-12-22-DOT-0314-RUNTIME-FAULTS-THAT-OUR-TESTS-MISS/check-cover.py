"""Independent finite infeasibility check for a 16-document key+generated cover; no native work."""
import json,time,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent;cols=json.loads((p/'MATRIX-COLUMNS.json').read_bytes());panel={x['id']:x for x in json.loads((p/'PANEL-INDEX.json').read_bytes())};digest_by={k:v['sha256'] for k,v in panel.items()};matrix={}
for f in sorted(p.glob('MATRIX-*.tsv')):
 for line in f.read_text().splitlines()[1:]:
  mut,codes=line.split('\t');assert len(codes)==len(cols);matrix[mut]=codes
full={mut for mut,codes in matrix.items() if any(c in 'MVA' for c in codes)};assert len(full)==162
subset={mut for mut in full if mut.startswith(('K','G'))};assert len(subset)==148
by={}
for j,col in enumerate(cols):
 k=digest_by[col['id']];by.setdefault(k,set()).update(m for m,codes in matrix.items() if codes[j] in 'MVA')
chosen=json.loads((p/'CHOSEN.json').read_bytes());selected=chosen['selected'];ids=[digest_by[k] for k in selected];assert len(ids)==len(set(ids))==17
assert set().union(*(by[k] for k in ids))==full
for row in chosen['selected_documents']:
 f=p/'selected-starts'/(row['id']+'.json');assert hashlib.sha256(f.read_bytes()).hexdigest()==row['sha256']
# Failure of every cover of size <=16 for fully observed key+generated subset.
# Independent decision procedure: retain every distinct nonempty set (no reliance on prior solver's dominance pruning),
# branch over all choices covering least-supported remaining fault, memoize failed (remaining, budget).
C=sorted({frozenset(v&subset) for v in by.values() if v&subset},key=lambda x:(-len(x),tuple(sorted(x))))
opts={m:[i for i,c in enumerate(C) if m in c] for m in subset};seen=set();nodes=0;start=time.monotonic();cap=200000
# Valid packing lower bound from pairwise disjoint detector-document sets.
def lower(rem):
 used=set();n=0
 for m in sorted(rem,key=lambda m:(len(opts[m]),m)):
  if not used&set(opts[m]):used.update(opts[m]);n+=1
 return n

def feasible(rem,k):
 global nodes
 nodes+=1
 if nodes>cap or time.monotonic()-start>20:raise RuntimeError('decision-cap (UNKNOWN)')
 if not rem:return True
 if k<=0 or lower(rem)>k:return False
 key=(rem,k)
 if key in seen:return False
 pivot=min(rem,key=lambda m:(len(opts[m]),m))
 for i in opts[pivot]:
  if feasible(rem-C[i],k-1):return True
 seen.add(key);return False
n=feasible(frozenset(subset),16);assert n is False
print(json.dumps({'chosen_unique':len(ids),'chosen_covered':len(full),'independent_lower_subset':len(subset),'distinct_nonempty_sets':len(C),'exists_subset_cover_le_16':n,'decision_nodes':nodes,'memo_failed':len(seen),'decision_seconds':round(time.monotonic()-start,6),'lower_bound':17,'proved_full_minimum':True},indent=2))
