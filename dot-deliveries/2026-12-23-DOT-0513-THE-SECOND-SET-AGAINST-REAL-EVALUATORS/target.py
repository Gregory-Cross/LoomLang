import pathlib,json,hashlib,subprocess,os,fcntl,time,sys
from stream import capture
q=pathlib.Path(__file__).resolve().parent.parent;d=q/'delivery';b=q/'build';opt=q.parent/'loom-workshop-r5/prefix/bin/ocamlopt';env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']};lock=open(q.parent/'loom-workshop-r5/build.lock','a')
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','fault','program','admission','driver']
targets={2:'counter-index-257',3:'counter-index-65537',5:'counter-500',6:'counter-50000',9:'carry-67',12:'counter-1001',106:'wide-case',107:'wide-length',110:'wide-sub',111:'wide-compare',115:'wide-add-work'}
done={(x['fault'],x['observer']) for x in map(json.loads,(d/'TARGET-RESULTS.jsonl').read_text().splitlines())} if (d/'TARGET-RESULTS.jsonl').exists() else set()
actual=[]
for n,name in targets.items():
 baseline={(x['name'],x['observer']):x for x in map(json.loads,(d/'EXTRA-BASELINE.jsonl').read_text().splitlines())}
 if not (name,'ordinary') in baseline or all((n,o) in done for o in ('ordinary','linked-exact')):continue
 fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  (b/'fault.ml').write_text('let which = '+str(n)+'\n')
  subprocess.run([str(opt),'-opaque','-c','fault.ml'],cwd=b,env=env,check=True,capture_output=True,timeout=60)
  subprocess.run([str(opt),'-o','target-mutant',*[m+'.cmx' for m in mods]],cwd=b,env=env,check=True,capture_output=True,timeout=60)
  im=hashlib.sha256((b/'target-mutant').read_bytes()).hexdigest()
  raw=(d/'contrib/documents'/f'{name}.json').read_bytes()[:-1]
  for o in ('ordinary','linked-exact'):
   if (name,o) not in baseline or (n,o) in done:continue
   a=baseline[name,o];r=capture(b/'target-mutant',raw,o,35 if name=='counter-50000' else 20)
   if a['complete'] and not r['timeout']:state='different' if r['sha256']!=a['sha256'] or r['exit']!=a['exit'] else 'same'
   else:state='NOT RUN complete comparison'
   actual.append(dict(fault=n,name=name,observer=o,image_sha256=im,state=state,**r))
   with (d/'TARGET-RESULTS.jsonl').open('a') as f:f.write(json.dumps(actual[-1])+'\n')
   print(n,name,o,state,r['formations'],flush=True)
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
