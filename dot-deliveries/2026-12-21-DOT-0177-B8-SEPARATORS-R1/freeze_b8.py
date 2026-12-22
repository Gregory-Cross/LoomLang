#!/usr/bin/env python3
"""Preflight rule-map census and seal. Does not evaluate any start."""
from datetime import datetime,timezone
from pathlib import Path
import ast,hashlib,json,re,sys
from score_b8 import PACK,CAP,PREF,rule_data
src=Path(sys.argv[1]); old=Path(sys.argv[2])
sealed=PACK/'FREEZE.json'
assert not sealed.exists()
for n in ['b8_model.py','score_b8.py','freeze_b8.py']:
 ast.parse((PACK/n).read_text(),filename=n)
fixed=json.loads((old/'FIXED.json').read_text())
matrix=json.loads((old/'MATRIX.json').read_text())
prior={r['id']:r for r in __import__('score_b8').tsv(PACK/'R0-CLAUSES.tsv')}
from score_b8 import OLD_BAD
# This is captured from the earlier study, not from any new scored run.
controls={}
for key in OLD_BAD:
 r,g=key.split('/')
 a=matrix['clauses'][r];i=a['row_order'].index(g)
 controls[key]={'code':a['codes'][i],'selector':prior[r]['tag'],'tags':fixed['cases'][g][0]['tags']}
(PACK/'R0-CONTROLS.json').write_text(json.dumps(controls,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
rules,alts=rule_data(src/PREF)
names=['b8_model.py','score_b8.py','freeze_b8.py','R0-CLAUSES.tsv','R0-ALTERNATIVES.tsv',
       'R0-CONTROLS.json','R1-RULES.txt','NEW-COMPETITORS.tsv','PREDICTIONS.md']
s=(PACK/'b8_model.py').read_text()
expected=set(re.findall(r"(?:f|sam|pre|evmut)\('([A-Z_]+)'",s))
expected.remove('FREE_');expected.update(['FREE_LITERAL','FREE_LOCAL'])
expected.update(re.findall(r"\('((?:DROP_SYM_)[A-Z_]+)',",s))
assert expected==alts.keys(),(expected-alts.keys(),alts.keys()-expected)
hash_path=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
specs=['CASES-DIVMOD-COMPARE','B8-RECORDS','DIVMOD','DIVMOD-ZERO','COMPARE','WRONG-KIND-B8','LINKED-EXACT']
v={'time_utc':datetime.now(timezone.utc).isoformat(),'limits':list(CAP),'rules':len(rules),'competitors':len(alts),
   'files':{n:hash_path(PACK/n) for n in names},
   'public_pin':'c951da7fc4994818d94298b0dccbdc467b598026',
   'public_specs':[{'path':PREF+n+'.md','sha256':hash_path(src/(PREF+n+'.md'))} for n in specs]}
sealed.write_text(json.dumps(v,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
print('Preflight only:',len(rules),'rules;',len(alts),'distinct changes. Freeze SHA-256',hash_path(sealed))
