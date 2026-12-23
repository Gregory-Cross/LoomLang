import panel,json,os,subprocess
for t in json.loads((panel.q/'delivery/HAND-CASES.json').read_text()):
 d=panel.translate(t);b=json.dumps(d,separators=(',',':')).encode()
 for l in (None,9):
  env=dict(os.environ,LOOM_LIVE_PROFILE='live-room-trial')
  if l is not None:env['LOOM_LIVE_LIMIT']=str(l)
  else:env.pop('LOOM_LIVE_LIMIT',None)
  r=subprocess.run([str(panel.q/'build/evaluator'),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=.5,env=env,preexec_fn=panel.cap)
  a=[json.loads(z) for z in r.stdout.splitlines()];e=[z for z in a if z['kind']=='private-event']
  print(json.dumps({'id':t['id'],'L':l,'rc':r.returncode,'committed_pair':e[-1]['committed_pair'],'phase':e[-1]['phase'],'terminal':e[-1]['terminal']}),flush=True)
