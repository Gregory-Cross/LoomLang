"""No inferred passes; compare normal arm observations and sanitizer against normal."""
from pathlib import Path
import json,collections,sys
w,d=map(Path,sys.argv[1:])
results={}
for phase in ('E3','DRAW'):
 rr=[json.loads(l) for l in (w/(phase+'.jsonl')).read_text().splitlines()]
 comp=collections.Counter();dif=[]
 for r in rr:
  b=r['native']['baseline'];p=r['native']['combined']
  same=all(b.get(k)==p.get(k) for k in ('sha256','bytes','exit','match','emitter_or_build_refusal'))
  comp['same_observed_arm_state']+=same
  comp['rows']+=1
  if not same:dif.append([r['id'],r['observer']])
  if p.get('match') and r['reference'].get('exit')==0:comp['exact_reference_match']+=1;comp['exact_ref:'+r['reference']['terminal']]+=1
  elif p.get('emitter_or_build_refusal'):comp['both_emitter_refused']+=1;comp['ref_when_emitter_refused:'+r['reference']['terminal']]+=1
  elif p.get('exit')!=0:comp['nonzero_exit']+=1
  else:comp['reference_mismatch']+=1
  if r['reference'].get('cap') or b.get('cap') or p.get('cap'):comp['process_or_stream_cap']+=1
 results[phase]=dict(counts=dict(comp),different_arm_state=dif)
p=w/'UBSAN.jsonl'
if p.exists():
 base={(r['id'],r['observer']):r for r in map(json.loads,(w/'E3.jsonl').read_text().splitlines())}
 rows=[json.loads(l) for l in p.read_text().splitlines()]
 c=collections.Counter();diff=[];diagn=[]
 for r in rows:
  n=r['native']['ubsan-combined'];b=base[(r['id'],r['observer'])]['native']['combined']
  c['rows']+=1
  if all(n.get(k)==b.get(k) for k in ('sha256','bytes','exit','emitter_or_build_refusal')):c['same_as_normal_combined']+=1
  else:diff.append([r['id'],r['observer']])
  if n.get('match') and n.get('exit')==0 and not n.get('stderr') and not n.get('cap'):c['healthy_exact_no_stderr']+=1
  if n.get('emitter_or_build_refusal'):c['emitter_refusal']+=1
  if n.get('cap'):c['cap']+=1
  if n.get('stderr'):c['stderr_nonempty']+=1;diagn.append([r['id'],r['observer'],n['stderr']])
 results['UBSAN']=dict(counts=dict(c),different_normal_state=diff,diagnostics=diagn)
(d/'NORMAL-COMPARISON.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,sort_keys=True))
