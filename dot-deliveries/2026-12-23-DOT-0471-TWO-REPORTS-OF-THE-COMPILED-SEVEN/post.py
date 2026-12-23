from harness import *
from cases import *
for d in prepanel():
 r=trial(d,'ordinary',ref=d['context']['descriptors']['profile']!='a4-pair')
 try:
  import calls
  r['grounds']=[x.cause for x in calls.program_grounds(d)]
 except Exception as e:r['grounds_category']=type(e).__name__
 print(json.dumps(r),flush=True)
for d in [limit('far-shift'),limit('width-guard',2000001),limit('record-bound',1536006),account(),second_visit(),limit('funded',1)]:
 print(json.dumps(trial(d,'ordinary',ref=False)),flush=True)
