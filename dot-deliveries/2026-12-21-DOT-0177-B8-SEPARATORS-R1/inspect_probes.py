#!/usr/bin/env python3
"""Print a small source-anchored set of post-freeze diagnostics. No private input."""
from pathlib import Path
import csv,json,sys
from b8_model import parse,run

def d(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
src=Path(sys.argv[1])/'docs/spec/evaluator/CASES-DIVMOD-COMPARE.md'
M=parse(src)

def at(g,gr,variant):
 r={**M[3][g],'grant':gr}
 out=run(M,r,'linked-exact',variant,focus=('event','n0',1) if variant else None)
 n=next(t for t in out['attempts'] if t['site']=='n0')
 return {'source_row':g,'altered_rule':variant,'start_grant':gr,'site':n['site'],'visit':n['visit'],
         'available_before_quote':n['before'],'phases':n['phases'],'debit':n['debit'],
         'cheap':n['cheap_size_evidence'],'deficits':n['deficits'],'binding':n.get('symbolic_deficit'),
         'projection':out['projection']}
cases=[at('G23',{'W':3,'C':3},None)]
cases.extend(at('G24',{'W':3,'C':c},None) for c in [0,5,6,7])
assert [x['cheap']['demand'] for x in cases]==[[7,7]]+[[5,7]]*4
assert [x['deficits']['construction_enclosure'] for x in cases]==[[4,4],[5,7],[0,2],[0,1],[0,0]]
assert [x['deficits']['sign'] for x in cases]==['short','short','undetermined','undetermined','sufficient']
assert all(x['phases']==['Quote','WorkCheck'] and x['debit']==[0,0] and x['binding'] for x in cases)
for m in ['UNCLIPPED_IMAGE','SWAP_SYM_ROLES','DROP_SYM_SITE','DROP_SYM_VISIT','DROP_SYM_BALANCE','DROP_SYM_EQUATION',
          'DROP_SYM_DESCRIPTOR','DROP_SYM_ROW','NO_INTERVAL','COERCE_INTERVAL','DROP_EXACT_BIND']:
 cases.append(at('G24',{'W':3,'C':7 if m=='DROP_EXACT_BIND' else 6},m))
 assert cases[-1]['projection']==cases[4 if m=='DROP_EXACT_BIND' else 3]['projection']
for x in cases:print(d(x))
