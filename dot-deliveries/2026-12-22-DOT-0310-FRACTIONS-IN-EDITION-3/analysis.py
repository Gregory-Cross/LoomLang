"""Reconcile frozen model price comparisons, exact harmonic tables."""
import json
from pathlib import Path
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
rows=[json.loads(l) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for l in p.read_text().splitlines()]
def key(v):return json.dumps(v,separators=(',',':'))
by={(r['op'],key(r['payload'])):r for r in rows if r['cohort']=='pair'}
checks=[];cc=defaultdict(Counter)
for r in rows:
 if r['cohort']!='valid-check':continue
 op='add' if r['op']=='checkadd' else 'mul'
 operands=['tuple',*r['payload'][1:3]];a=by[op,key(operands)]
 c=cc[op]
 for i in ('W','C'):c[i+('_less' if r[i]<a[i] else '_equal' if r[i]==a[i] else '_more')]+=1
 c['both_less' if r['W']<a['W'] and r['C']<a['C'] else 'not_both']+=1
 checks.append({'operation':op,'inputs':operands,'claim':r['payload'][3:],'computer':[a['W'],a['C'],a['E']],'checker':[r['W'],r['C'],r['E']]})
harmonic=defaultdict(dict);costs=defaultdict(list)
for r in rows:
 costs[r['op']].append((r['W'],r['C'],r['E']))
 if r['cohort']=='harmonic':
  harmonic[r['payload']][r['op']]={k:r[k] for k in ['key','W','C','E','expected']}
for n,v in harmonic.items():
 assert v['harmeach']['expected']==v['harmfinal']['expected']
 h,f=v['harmeach'],v['harmfinal']
 v['cheaper_W']='each' if h['W']<f['W'] else 'final' if h['W']>f['W'] else 'tie'
 v['cheaper_C']='each' if h['C']<f['C'] else 'final' if h['C']>f['C'] else 'tie'
out={'checker_comparison_counts':cc,'checker_pairs':checks,'harmonic':dict(sorted(harmonic.items())),'ops':{k:{'n':len(v),'sum':[sum(x[i] for x in v) for i in range(3)],'min':[min(x[i] for x in v) for i in range(3)],'max':[max(x[i] for x in v) for i in range(3)]} for k,v in costs.items()}}
(D/'PRICE-COMPARISON.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
print('checker vs computation',dict(cc))
print('harmonic W,C winners')
for k,v in sorted(harmonic.items()):print(k,v['cheaper_W'],v['cheaper_C'],[v['harmeach']['W'],v['harmeach']['C']],[v['harmfinal']['W'],v['harmfinal']['C']])
