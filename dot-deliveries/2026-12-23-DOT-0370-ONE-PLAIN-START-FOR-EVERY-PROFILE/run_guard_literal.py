import json, pathlib, sys, subprocess, hashlib, time, resource, os
P=pathlib.Path(__file__).parent
exe=sys.argv[1]; raw=pathlib.Path(sys.argv[2]); raw.mkdir(exist_ok=True)
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def run(id,obs,args,b,expect):
 t=time.monotonic()
 try:
  r=subprocess.run([exe,*args],input=b,capture_output=True,timeout=5)
  rc=r.returncode; out=r.stdout; err=r.stderr; status='run' if rc>=0 else 'signal'
  if len(out)>8000000 or len(err)>8000000:status='stream-cap'
 except subprocess.TimeoutExpired as e:
  rc=None;out=e.stdout or b'';err=e.stderr or b'';status='timeout'
 stem=raw/(id+'--'+obs); stem.with_suffix('.out').write_bytes(out);stem.with_suffix('.err').write_bytes(err)
 try: rows=[json.loads(x) for x in out.split(b'\n') if x]
 except Exception:rows=[]
 last=rows[-1] if rows else {}
 kinds=[x.get('kind') for x in rows]; proj=[x for x in rows if x.get('kind')=='projection']
 result={'id':id,'observer':obs,'expected':expect,'status':status,'exit':rc,'seconds':round(time.monotonic()-t,6),'stdout_sha256':hashlib.sha256(out).hexdigest(),'stderr_sha256':hashlib.sha256(err).hexdigest(),'stdout_bytes':len(out),'stderr_bytes':len(err),'kinds':kinds,'final':last,'stderr':err.decode(errors='replace')[:2000]}
 if proj:result['projection']=proj[-1]
 return result
all_starts=[e for p in sorted(P.glob('GUARD-LITERAL-*.json')) for e in json.loads(p.read_text())]
for e in all_starts:
 d=e['start']; b=dump(d); key=d.get('fixture_key',d['batch']+'/'+d['start'])+('/'+d['reading'] if 'reading' in d else '')
 for obs in ('ordinary','linked-exact'):
  x=run(e['id'],obs,[key,obs,'program-stdin',str(len(b))],b,e['expect'])
  print(json.dumps(x,ensure_ascii=False),flush=True)
digests=['c329f863a3612d9bc09869ec47726c4fbe20101f70f190af75eb635b209a5608','ca2932e7f3c4b6ad6a17e9455b6a72bc7522de1cd964f7cc5b8ac04dd94ce7e6','unknown']
for ix,h in enumerate([]):
 for op,nodes in [('local',[['local',1]]),('literal',[['literal','1']]),('add',[['local',1],['literal','1'],['add',0,1]]),('sub',[['local',1],['literal','1'],['sub',0,1]])]:
  b=dump(['unary-natural',nodes,len(nodes)-1])+b'\n'; id=f'graph-{ix}-{op}'
  for obs in ('ordinary','trial-exact'):
   args=[id,obs,h,'scheduled','offered','graph','2','1000','1000','plain',b.hex(),b.hex(),'root','h','h']
   expect='refusal' if ix==2 or ix==0 and op=='sub' else 'return'
   print(json.dumps(run(id,obs,args,None,expect),ensure_ascii=False),flush=True)
