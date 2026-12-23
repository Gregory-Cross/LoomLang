import pathlib,sys,json,time,copy
from panel import q,run,translate
# Five bounded long(er) actual E3 controls predetermined by original order.
# 24 A3b fixture starts, both observers: baseline vs patched off.
src=q/'inputs/reference/ocaml/a3b-program-starts.json'
a=json.loads(src.read_text())
assert (q/'build-before/evaluator').read_bytes()!=(q/'build/evaluator').read_bytes(), 'baseline executable not independently linked'
for x in a:
 for obs in ('ordinary','linked-exact'):
  b=run(x,False,obs=obs,exe=q/'build-before/evaluator');r=run(x,False,obs=obs)
  print(json.dumps({'mode':'regression','id':x['start'],'observer':obs,'oldrc':b.get('rc'),'newrc':r.get('rc'),'equiv':(b.get('rc'),b.get('sha'),b.get('stderr_other'))==(r.get('rc'),r.get('sha'),r.get('stderr_other')),'oldsha':b.get('sha'),'newsha':r.get('sha'),'olderr':b.get('stderr_other'),'newerr':r.get('stderr_other')}),flush=True)
for t in json.loads((q/'delivery/HAND-CASES.json').read_text()):
 for profile in ('a3a-pair','a3b-pair'):
  d=translate(t);d['context']['descriptors']['profile']=profile
  for obs in ('ordinary','linked-exact'):
   b=run(d,False,obs=obs,exe=q/'build-before/evaluator');r=run(d,False,obs=obs)
   print(json.dumps({'mode':'regression-hand','id':d['start'],'profile':profile,'observer':obs,'oldrc':b.get('rc'),'newrc':r.get('rc'),'equiv':(b.get('rc'),b.get('sha'),b.get('stderr_other'))==(r.get('rc'),r.get('sha'),r.get('stderr_other')),'oldsha':b.get('sha'),'newsha':r.get('sha'),'olderr':b.get('stderr_other'),'newerr':r.get('stderr_other')}),flush=True)
