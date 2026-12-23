"""Actual compiled-only supplement, no claimed reference comparisons."""
import os
os.environ['LOOM_CASES']='__no_case__'
from run import *
names=set('matrix8,matrix8-wrong,matrix32,matrix32-wrong,matrix64,matrix64-wrong,poly63,poly63-wrong,prime50,prime50-wrong,prime100,prime100-wrong,prime200,prime200-wrong,factor150,sqrt250,phi50,log2200,pi200,sqrt2100,phi100,sqrt2200,phi200'.split(','))
cases=[]
for m in model_rows(a,['RESULTS.jsonl','SUPPLEMENT.jsonl']):
 if m.get('profile')=='a4-pair' and m['name'] in names:
  p=a/'starts'/(m['name']+'-a4-pair.json');cases.append((m['name'],p,m))
for m in model_rows(b,['RESULTS.jsonl']):
 name=m['kind']+str(m['digits'])
 if name in names:
  p=b/'starts'/(name+'.json');cases.append((name,p,m))
cases.sort(key=lambda c:(c[2].get('events',10**12),c[0]))
started=time.monotonic()
for name,p,m in cases:
 remaining=85-(time.monotonic()-started)
 if remaining<=0: print(json.dumps(dict(name=name,status='NOT RUN aggregate budget')),flush=True);continue
 raw=p.read_bytes();assert sha(raw)==m['start_sha256'];doc=json.loads(raw)
 t=time.monotonic()
 try: image=both.image(doc,'production')
 except Exception as exc:
  print(json.dumps(dict(name=name,status='BUILD_ERROR',words=str(exc)[:400])),flush=True);continue
 build=time.monotonic()-t
 got=compiled(image,doc,min(15,max(.1,85-(time.monotonic()-started))),'ordinary')
 print(json.dumps(dict(name=name,input_sha256=sha(raw),image_sha256=sha(image.read_bytes()),build_seconds=build,compiled=got,complete=got['exit']==0 and not got['timed_out'] and got['terminal'] and got['live_closed'])),flush=True)
