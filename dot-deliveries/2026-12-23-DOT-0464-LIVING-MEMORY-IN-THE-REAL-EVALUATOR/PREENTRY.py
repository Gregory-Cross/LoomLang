import panel,json,subprocess,os
for t in panel.read_archive('draws.jsonl'):
 if int(t['id'])%10:continue
 d=panel.translate(t);b=json.dumps(d,separators=(',',':')).encode()
 r=subprocess.run([str(panel.q/'build/evaluator'),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=.5,env=dict(os.environ,LOOM_LIVE_PROFILE='live-room-trial'),preexec_fn=panel.cap)
 rows=[json.loads(x) for x in r.stdout.splitlines()]
 print(json.dumps({'id':t['id'],'rc':r.returncode,'reports':[x.get('report') for x in rows if x.get('kind')=='pre-entry']}),flush=True)
