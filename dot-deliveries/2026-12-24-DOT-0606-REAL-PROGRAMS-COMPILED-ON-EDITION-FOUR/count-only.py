"""Independent pipe-counters for selected frozen starts; no paired blocking."""
import sys,pathlib,json
# Import runner with same argument shape, but not execute its main.
import runner
Q=runner.Q;T=runner.T;ids=sys.argv[4:]
p=json.loads((Q/'delivery/PLAN.json').read_bytes())
for r in p:
 id=r['id']
 if id not in ids:continue
 b=(T/'starts'/(id+'.json')).read_bytes();assert runner.H(b)==r['start_sha']
 exe=T/'native'/id/'program'
 if not exe.is_file():
  print(json.dumps(dict(id=id,mode='count',incomplete='no built executable')),flush=True);continue
 try:
  for name in ('reference','compiled'):
   with runner.slot():res=runner.run_pair(exe,b,'ordinary',name)
   print(json.dumps(dict(id=id,mode='count',observer='ordinary',result=res,exe_sha=runner.H(exe.read_bytes()))),flush=True)
 except TimeoutError as e:print(json.dumps(dict(id=id,mode='count',incomplete=str(e))),flush=True)
