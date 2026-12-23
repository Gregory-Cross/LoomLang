import json,hashlib,pathlib,subprocess,sys,time,collections
Q=pathlib.Path(sys.argv[1]);out=Q/'delivery';exe=pathlib.Path(sys.argv[2]).resolve()
S=json.loads((out/'minimum-set/expected.json').read_text());start=time.monotonic();logs=[]
def sha(b):return hashlib.sha256(b).hexdigest()
for row in S:
 raw=(out/'minimum-set/documents'/row['document']).read_bytes();d=json.loads(raw);stem=row['document'].removesuffix('.json')
 for obs in ('ordinary','linked-exact'):
  exp=next(x for x in row['records'] if x['policy']=='R+1' and x['observer']==obs)
  want=(out/'minimum-set/records'/exp['file']).read_bytes()
  status='NOT RUN';r=None
  try:
   if time.monotonic()-start>95:raise TimeoutError('aggregate cap')
   r=subprocess.run([str(exe),d['batch']+'/'+d['start'],obs,'program-stdin',str(len(raw))],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=4)
   status='MATCH' if r.returncode==exp['exit'] and r.stdout==want else 'DIFFER' if r.returncode in (0,2) else 'INCOMPLETE'
   path=f'{stem}-actual-{obs}.jsonl';(out/'minimum-set/records'/path).write_bytes(r.stdout)
   # stderr diagnostics can contain build path; retain digest and exit only
   logs.append(dict(document=row['document'],observer=obs,status=status,exit=r.returncode,bytes=len(r.stdout),sha256=sha(r.stdout),stderr_sha256=sha(r.stderr),file=path,first_diff=next((i for i,(a,b) in enumerate(zip(want,r.stdout))if a!=b),min(len(want),len(r.stdout))) if status=='DIFFER' else None))
  except subprocess.TimeoutExpired as e:logs.append(dict(document=row['document'],observer=obs,status='INCOMPLETE_TIMEOUT',prefix_bytes=len(e.stdout or b''),sha256=sha(e.stdout or b'')))
  except TimeoutError:logs.append(dict(document=row['document'],observer=obs,status='NOT RUN aggregate cap'))
(out/'MINIMUM-NATIVE.json').write_text(json.dumps(logs,indent=2)+'\n')
print('Linux executable',sha(exe.read_bytes()),dict(collections.Counter(x['status']for x in logs)))
