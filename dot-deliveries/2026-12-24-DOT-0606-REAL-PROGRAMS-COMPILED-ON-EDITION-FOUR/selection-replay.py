import runner,sys,json
T=runner.T;Q=runner.Q
p=json.loads((Q/'delivery/SELECTION-STARTS.json').read_text())
for id,key in [('binary-4-sat','original_sha'),('binary-4-sat-entry','corrected_sha')]:
 b=(T/'starts'/(id+'.json')).read_bytes();assert runner.H(b)==p[key]
 with runner.slot():exe,info=runner.build(id,b)
 print(json.dumps(dict(id=id,build=info)),flush=True)
 if exe:
  with runner.slot():r=runner.run_pair(exe,b,'linked-exact')
  print(json.dumps(dict(id=id,observer='linked-exact',mode='selection-replay',result=r)),flush=True)
