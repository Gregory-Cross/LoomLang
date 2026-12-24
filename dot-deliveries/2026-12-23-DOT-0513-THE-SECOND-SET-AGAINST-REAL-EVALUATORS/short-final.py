import pathlib,json,hashlib,subprocess,os
from stream import capture
q=pathlib.Path(__file__).resolve().parent.parent;d=q/'delivery';b=q/'build';opt=q.parent/'loom-workshop-r5/prefix/bin/ocamlopt';env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']}
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','fault','program','admission','driver']
baseline={(x['name'],x['observer']):x for x in map(json.loads,(d/'EXTRA-BASELINE.jsonl').read_text().splitlines())}
done={(x['fault'],x['observer']) for x in map(json.loads,(d/'TARGET-RESULTS.jsonl').read_text().splitlines())}
for n,name in {106:'wide-case',107:'wide-length',110:'wide-sub',111:'wide-compare',115:'wide-add-work'}.items():
 raw=(d/'contrib/documents'/f'{name}.json').read_bytes()[:-1]
 for o in ('ordinary','linked-exact'):
  if (name,o) in baseline:continue
  r=dict(name=name,observer=o,**capture(b/'evaluator',raw,o,10));baseline[name,o]=r
  with (d/'EXTRA-BASELINE.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 if all((n,o) in done for o in ('ordinary','linked-exact')):continue
 (b/'fault.ml').write_text('let which = '+str(n)+'\n')
 subprocess.run([str(opt),'-opaque','-c','fault.ml'],cwd=b,env=env,check=True,capture_output=True,timeout=30)
 subprocess.run([str(opt),'-o','target-mutant',*[m+'.cmx' for m in mods]],cwd=b,env=env,check=True,capture_output=True,timeout=30)
 im=hashlib.sha256((b/'target-mutant').read_bytes()).hexdigest()
 for o in ('ordinary','linked-exact'):
  if (n,o) in done:continue
  a=baseline[name,o];r=capture(b/'target-mutant',raw,o,10)
  state=('different' if r['sha256']!=a['sha256'] or r['exit']!=a['exit'] else 'same') if a['complete'] and not r['timeout'] else 'NOT RUN complete comparison'
  with (d/'TARGET-RESULTS.jsonl').open('a') as f:f.write(json.dumps(dict(fault=n,name=name,observer=o,image_sha256=im,state=state,**r))+'\n')
  print(n,name,o,state,flush=True)
