"""Requested large native frontier without paired stream backpressure."""
import runner,json,sys
Q=runner.Q;T=runner.T
plan={r['id']:r for r in json.loads((Q/'delivery/PLAN.json').read_bytes())}
for id in sys.argv[4:]:
 r=plan[id];b=(T/'starts'/(id+'.json')).read_bytes();assert runner.H(b)==r['start_sha']
 with runner.slot():exe,info=runner.build(id,b)
 print(json.dumps(dict(id=id,build=info,mode='large-count-build')),flush=True)
 if exe:
  with runner.slot():res=runner.run_pair(exe,b,'ordinary','compiled')
  print(json.dumps(dict(id=id,mode='compiled-only-large',observer='ordinary',result=res,exe_sha=runner.H(exe.read_bytes()))),flush=True)
