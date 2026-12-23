from harness import *
from cases import *
for d in prepanel():
 if 'analysis-dup' not in d['start']:continue
 d['start']+='-r2';ds=d['program']['definitions']['d']['sites'];ds['other']=ds.pop('x')
 a=ds['r'];a[3]=[[i,'other' if t=='x' else t] for i,t in a[3]];a[4]='other' if a[4]=='x' else a[4]
  ds['fallback']=['literal','one'];a[4]='fallback'
 print(json.dumps(trial(d,'ordinary',ref=d['context']['descriptors']['profile']!='a4-pair')),flush=True)
