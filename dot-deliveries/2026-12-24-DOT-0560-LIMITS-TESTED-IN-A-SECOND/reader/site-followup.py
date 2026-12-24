import json,hashlib,pathlib,subprocess
P=pathlib.Path;root=P('q0560')
# freeze hypothesis: root not counted; 25 accepted, next site26 refused.
for ed in ('e3','e4'):
 d=json.loads((root/'reader'/f'{ed}-sites-25.json').read_bytes())
 for n in (25,26,30,50):
  name=f'follow-sites-{n+1}';d['start']=name
  s={f'x{i}':['local','d.p'] for i in range(n)};s['r']=['tuple',list(s)]
  d['program']['definitions']['d']['sites']=s
  raw=json.dumps(d,separators=(',',':')).encode()
  (root/'reader'/f'{ed}-{name}.json').write_bytes(raw)
  z=subprocess.run([str(root/('twin-'+ed)/'evaluator'),d['batch']+'/'+name,'ordinary','program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=5)
  print(ed,name,'expected=2','actual='+str(z.returncode),'lines='+str(len(z.stdout.splitlines())),'sha='+hashlib.sha256(z.stdout).hexdigest(),'stderr='+z.stderr.decode(errors='replace').strip()[:140],flush=True)
