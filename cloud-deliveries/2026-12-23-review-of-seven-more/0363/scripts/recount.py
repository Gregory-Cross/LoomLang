import json
from collections import Counter
from lib import *
from spec import *
N=[json.loads(l) for l in open(B+'/arch/native-main.jsonl')];P={r['key']:r for r in map(json.loads,open(B+'/arch/PREDICTIONS.jsonl'))}
print('main status',Counter(r['status'] for r in N),'refused and complete',sum(r['status']=='MATCH' and r['expected'] is None for r in N),'panel',Counter((r['cohort'],r['expected'] is None) for r in P.values()))
print('mismatch W/C/E/out',sum(r['status']=='MATCH' and (r['paid']!=[P[r['key']]['W'],P[r['key']]['C']] or r['commits']!=P[r['key']]['E']) for r in N))
for f in('native-extension.jsonl','native-extra.jsonl','native-scale.jsonl'):
    R=[json.loads(l) for l in open(A+'/'+f)];print(f,Counter((r['status'],r['expected'] is None) for r in R),[r['key'] for r in R if r['status']!='MATCH'],[(r['key'],r['paid']) for r in R if r['key']=='hamming-4-2'])
for f,w in ((B+'/arch/PREDICTIONS.jsonl','p'),(A+'/EXTENSION-PREDICTIONS.jsonl','x'),(A+'/EXTRA-PREDICTIONS.jsonl','p')):
    c=Counter()
    for r in map(json.loads,open(f)):
        o=frz(r['input']);s=spec(o,w);t=truth(o,o[3] if type(o)==tuple and len(o)==6 and type(o[3])==int else 0)
        c['spec agrees with expected' if s==r['expected'] else 'SPEC DIFFERS '+r['key']]+=1
        if r['expected'] is None:c['refused inputs whose claim is '+{True:'TRUE',False:'false',None:'not about a code'}[t]]+=1
    print(f.split('/')[-1],dict(c))
