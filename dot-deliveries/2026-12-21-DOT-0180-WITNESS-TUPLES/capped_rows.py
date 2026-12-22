"""Names of model-only cap hits from the fixed final mutation pass."""
from pathlib import Path
from copy import deepcopy
import json,sys
from score import collect
from mutants import module

panel,_=collect(Path(sys.argv[1]))
result=[]
for check in ('T_SLOT_LEFT_DUPLICATED',):
    m=module([check])
    for (suite,p,obs),d,_,_ in panel:
        x=m.evaluate(deepcopy(d),obs)
        if x['class']=='CAPPED':
            result.append({'mutant':check,'suite':suite,'file':p,'observer':obs,
                           'reason':x['cause'],'status':'CAPPED'})
assert len(result)==4
print(json.dumps(result,indent=2,sort_keys=True,ensure_ascii=False))
