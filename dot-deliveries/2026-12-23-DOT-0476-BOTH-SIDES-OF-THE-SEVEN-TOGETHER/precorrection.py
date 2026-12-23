from harness import *
from cases import *
for d in prepanel():
 if d['context']['descriptors']['profile']!='a4-pair':continue
 if not any(k in d['start'] for k in ('analysis-choice','analysis-alt','analysis-dup')):continue
 dup='analysis-dup' in d['start'];d['start']+='-r2' if dup else '-r1'
 ds=d['program']['definitions']['d']['sites'];ds['other']=ds.pop('x')
 a=ds['r'];a[3]=[[i,'other' if t=='x' else t] for i,t in a[3]];a[4]='other' if a[4]=='x' else a[4]
 if dup:ds['fallback']=['literal','one'];a[4]='fallback'
 for o in ('ordinary','linked-exact'):print(json.dumps(trial(d,o)),flush=True)
