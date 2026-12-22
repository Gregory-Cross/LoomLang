"""Freeze the authored model, repaired map and disagreement predictions. No interpreter call."""
import argparse,ast,hashlib,json
from datetime import datetime,timezone
from pathlib import Path
from score_r2 import PACK,CAP,PREF,rule_data,PUBLIC
P=argparse.ArgumentParser()
P.add_argument('inputs',type=Path);P.add_argument('prior',type=Path)
A=P.parse_args()
p=A.prior/'evidence'
fixed=p/'FIXED.json'
mi=json.loads((p/'MINIMAL.json').read_text(encoding='utf-8'))
mat=json.loads((p/'MATRIX.json').read_text(encoding='utf-8'))['clauses']
old_count=json.loads((p/'COUNTS.json').read_text(encoding='utf-8'))
affected={k.split('/')[0] for k,v in mi['focal_certificates'].items() if v['result']=='separator'}
was_public={r for r,q in mat.items() if any(set(cs)&PUBLIC for cs in q['codes'])}
pairs=[k for k,v in mi['focal_certificates'].items() if v['result']=='separator']
assert len(pairs)==7 and len(affected-was_public)==6 and affected&was_public=={'R45.a'}
prior_R45=mat['R45.a']
assert prior_R45['row_order'][3]=='G04' if 'row_order' in prior_R45 else json.loads((p/'MATRIX.json').read_text())['row_order'][3]=='G04'
assert set(prior_R45['codes'][3])&PUBLIC
blobs=['build_model.py','build_scorer.py','build_map.py','freeze_r2.py','repair_controls.py','b8_r2_model.py','score_r2.py',
       'R2-CLAUSE-MAP.tsv','R2-MUTANTS.tsv','R1-TO-R2.tsv','PROTOCOL.md','CAPPED.tsv','BOUNDARIES.tsv','INHERITED-NEGATIVE-CONTROLS.json']
h=lambda fp:hashlib.sha256(fp.read_bytes()).hexdigest()
for n in blobs:
 if n.endswith('.py'):ast.parse((PACK/n).read_text(encoding='utf-8'),filename=n)
rules,alts=rule_data(A.inputs/PREF)
sp=['CASES-DIVMOD-COMPARE','B8-RECORDS','DIVMOD','DIVMOD-ZERO','COMPARE','WRONG-KIND-B8','LINKED-EXACT']
v={'time_utc':datetime.now(timezone.utc).isoformat(),'limits':list(CAP),
   'rules':len(rules),'competitors':len(alts),'caps':{'mutants':'CAPPED'},
   'files':{n:h(PACK/n) for n in blobs},
   'public_pin':'929d03843e474c054c64b6aab7fed126f0fcbaae',
   'public_specs':[{'path':PREF+k+'.md','sha256':h(A.inputs/(PREF+k+'.md'))} for k in sp],
   'baseline':{'r1_fixed_sha256':h(fixed),'r1_matrix_sha256':h(p/'MATRIX.json'),
               'r1_minimal_sha256':h(p/'MINIMAL.json'),'r1_counts_sha256':h(p/'COUNTS.json'),
               'old_counts':old_count,'threshold_clause_competitor_pairs':len(pairs),'pairs':sorted(pairs),
               'new_public_rows':len(affected-was_public),'already_public_rows':sorted(affected&was_public)}}
out=PACK/'FREEZE.json'
with out.open('x',encoding='utf-8',newline='\n') as f:f.write(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
print('Frozen',len(rules),'clauses;',len(alts),'variants CAPPED; SHA-256',h(out))
