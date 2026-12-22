"""Independent ledger arithmetic replay of this new paper model (not compiler evidence)."""
from pathlib import Path
import json
from collections import Counter
from model import run, sha

def read(pattern):
 for p in sorted(Path('.').glob(pattern)):
  for l in p.read_text().splitlines():yield json.loads(l)

def main():
 starts={x['start']:x for x in read('STARTS-*.jsonl')};counts=Counter();unreached=Counter()
 for idx in read('REPLAY-*.jsonl'):
  g=idx['grant'];o=starts[idx['id']];r=run(o,g)
  assert sha(r)==idx['record_sha256']
  paid=[0,0];selected=None;commits=0;used=set();opened=[];seen=set()
  for e in r['rows']:
   if e['kind']=='private-structure':
    typ=e['structure'];loc=tuple(e['locus'])
    if typ=='analysis-enter':opened.append(loc)
    if typ in ('analysis-select','analysis-subject-cut'):assert opened.pop()==loc
    counts['structural']+=1
    if typ=='rule-selection':counts[e['selection']]+=1
    continue
   counts['events']+=1;loc=e['locus'];assert tuple(loc) not in seen;seen.add(tuple(loc))
   pre=[g[i]-paid[i] for i in range(2)]
   assert e['pre']==pre and e['prior_prefix']==commits
   for j in e['assignments']:assert 0<j<=commits and j not in used;used.add(j)
   if e['ordinal'] is None:
    counts['unpaid']+=1
    assert e['debit']==[0,0] and e['post']==pre and e['committed_prefix']==commits and e['cumulative']==paid
    assert e['terminal']['stop']['axis']=='work' if e['deficits'][0] else e['terminal']['stop']['axis']=='construction'
    if e['operation'] in ('sub','add') and e['deficits'][0]:assert 'Size' not in e['fragments'] and 'measured_width' not in e
   else:
    counts['paid']+=1;commits+=1
    assert e['ordinal']==commits and e['committed_prefix']==commits and e['deficits']==[0,0]
    assert e['debit']==e['requested'] and 0<e['debit'][0]<=pre[0] and 0<=e['debit'][1]<=pre[1]
    paid=[paid[i]+e['debit'][i] for i in range(2)]
    assert e['post']==[g[i]-paid[i] for i in range(2)] and e['cumulative']==paid
    if loc[:3]==o['selection']:selected=[e['debit'],e['post']]
  # Failure deliberately leaves no subject-cut; otherwise pairing must be exact.
  assert r['ordinary']['projection'].get('failure') is not None or not opened
  assert r['paid']==paid and r['commits']==commits==idx['commits'] and r['end_available']==[g[i]-paid[i] for i in range(2)]
  a=r['ordinary']['projection'];b=r['linked']['projection'];assert a=={k:v for k,v in b.items() if k not in ('selected_debit','available')}
  assert [b['selected_debit'],b['available']]==(selected or [[0,0],r['end_available']])
  counts['sampled' if selected else 'unsampled']+=1
  counts['exact-'+idx['ending'] if idx['arm']=='exact' else 'short-'+idx['ending']]+=1
  if idx['arm']!='exact':counts['cut-'+a['stop']['axis']]+=1
  counts['replays']+=1
 print(json.dumps(counts,sort_keys=True));Path('AUDIT.json').write_text(json.dumps(counts,sort_keys=True)+'\n')

if __name__=='__main__':main()
