"""Recompute old-grant contrast from archived semantic endpoints and rerun digests."""
from pathlib import Path
import csv,json,lzma,hashlib,collections
p=Path('q0535/work');d=Path('q0535/delivery')
names=[r['name'] for r in csv.DictReader((p/'old-SET.tsv').open(),delimiter='\t')]
def semhash(l):
 if l is None:return 'none'
 if 'projection' in l:s={k:l['projection'][k] for k in ('result','stop','failure','public_actions','later_readable_state') if k in l['projection']}
 elif 'report' in l:s={'report':l['report']}
 else:return 'none'
 return hashlib.sha256(json.dumps(s,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def status(s):
 if s is None:return 'none'
 p=s.get('projection',{})
 if 'stop' in p:return 'stop:'+str(p['stop'].get('axis') or p['stop'].get('cause') or 'other')
 if 'result' in p:return 'return'
 if 'failure' in p:return 'failure'
 if 'report' in s:return 'pre-entry'
 return 'none'
def load(t):
 with lzma.open(p/f'{t}-records.jsonl.xz','rt') as f:return {(n,o):(semhash(l),status(l)) for n,o,s in map(json.loads,f) for l in [json.loads(s.splitlines()[-1]) if s else None]}
old,new=load('old'),load('new')
pred=[json.loads(x) for x in (p/'new-private.jsonl').read_text().splitlines()]
assert all(x['semantic_sha256']==new[names[x['index']],x['observer']][0] for x in pred)
orig={(r['index'],r['observer']):r for r in map(json.loads,(p/'counterfactual-private.jsonl').read_text().splitlines())}
changes=[]
for r in map(json.loads,(p/'counterfactual-diagnostics.jsonl').read_text().splitlines()):
 k=(names[r['index']],r['observer']);assert r['sha256']==orig[r['index'],r['observer']]['sha256']
 if r['semantic_sha256']!=old[k][0]:
  changes.append([*k,old[k][1],r['outcome_status'],'retuning W preserves original semantic outcome on revised start'])
with (d/'COUNTERFACTUAL-ENDINGS.tsv').open('w') as f:
 f.write('name\tobserver\told_status\tnew_price_old_grant_status\tintended\n')
 for r in changes:f.write('\t'.join(r)+'\n')
print(len(changes),len(set(x[0] for x in changes)))
