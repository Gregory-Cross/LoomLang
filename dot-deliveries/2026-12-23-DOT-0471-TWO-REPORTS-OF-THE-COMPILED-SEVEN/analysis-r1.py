from harness import *
from cases import *
for d in prepanel():
 if not any(k in d['start'] for k in ('analysis-row','analysis-choice','analysis-alt','analysis-dup')):continue
 d['start']+='-r1';ds=d['program']['definitions']['d']['sites'];ds['other']=ds.pop('x')
 a=ds['r'];a[3]=[[i,'other' if t=='x' else t] for i,t in a[3]];a[4]='other' if a[4]=='x' else a[4]
 print(json.dumps(trial(d,'ordinary',ref=d['context']['descriptors']['profile']!='a4-pair')),flush=True)
