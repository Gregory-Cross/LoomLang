from native import *
old={r['key']:r for r in map(json.loads,(P/'PREDICTIONS-R2.jsonl').open())};new={r['key']:r for r in map(json.loads,(P/'PREDICTIONS.jsonl').open())};draw={r['key']:r['doc'] for r in map(json.loads,(P/'DRAW.jsonl').open())};assert set(old)==set(new)==set(draw);n=0
rows=list(map(json.loads,(P/'NATIVE-R0.jsonl').open()))
for r in rows:
 if r['status']=='MATCH':
  key,p=r['key'],r['policy'];m=Model(draw[key],p,'none').run();assert old[key][p]['base']['calls_sha']==new[key][p]['base']['calls_sha'];assert r['calls_sha']==sha(enc([normcall(c) for c in m['calls']]))
for key in old:
 for p in ('scope','last'):
  for arm in ('base','all','scc'):
   n+=old[key][p][arm].pop('calls_sha')!=new[key][p][arm].pop('calls_sha')
 assert old[key]==new[key]
assert (P/'MODEL-SUMMARY-R2.json').read_bytes()==(P/'MODEL-SUMMARY.json').read_bytes()
(P/'ZERO-NAME-COMPARE.json').write_bytes(enc(dict(comparison='all other fields and summary byte-identical',programs=len(old),model_runs=6*len(old),changed_call_name_hashes=n,earlier_matching_pairs=sum(r['status']=='MATCH' for r in rows),initial_disagreement=rows[-1]['key']+' '+rows[-1]['policy'],prior_native_hash_normalization='actual digest drops whole-result bit; model full digest retains it. A first metadata assertion compared these unlike digests, corrected by normalizing before comparison; no result altered.')))
