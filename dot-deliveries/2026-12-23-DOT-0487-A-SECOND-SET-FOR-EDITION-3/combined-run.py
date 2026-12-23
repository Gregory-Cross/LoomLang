import pathlib,sys,json,hashlib,subprocess,os,fcntl,time
q=pathlib.Path(sys.argv[1]).resolve();d=q/'delivery';b=q/'build';pref=q.parent/'loom-workshop-r5/prefix';opt=pref/'bin/ocamlopt';sha=lambda b:hashlib.sha256(b).hexdigest()
lock=open(q.parent/'loom-workshop-r5/build.lock','a');env={**os.environ,'PATH':str(opt.parent)+':'+os.environ['PATH']}
raw=(d/'combined/all-edges.json').read_bytes()[:-1];doc=json.loads(raw);want=json.loads((d/'combined/BASELINE.json').read_text())
mods=['compat','nat','json','json_in','probe_switch','core','resolved_graph','arithmetic','fault','program','admission','driver']
results=[json.loads(l) for l in (d/'TESTS.jsonl').read_text().splitlines()]
started=time.monotonic()
for x in results:
 if not x['id'] or x['docs']!=434 or x['counts']!={'EQUAL':868}:continue
 if time.monotonic()-started>420:break
 n=x['id'];fault='let which = '+str(n)+'\n';fcntl.flock(lock,fcntl.LOCK_EX)
 try:
  (b/'fault.ml').write_text(fault)
  for cmd in [[str(opt),'-opaque','-c','fault.ml'],[str(opt),'-o','mutant',*[m+'.cmx' for m in mods]]]:
   subprocess.run(cmd,cwd=b,env=env,capture_output=True,check=True,timeout=60)
  image=sha((b/'mutant').read_bytes())
 finally:fcntl.flock(lock,fcntl.LOCK_UN)
 row={'id':n,'image_sha256':image,'same_image':image==x['image_sha256'],'answers':{}}
 for o in want:
  try:
   r=subprocess.run([str(b/'mutant'),doc['batch']+'/'+doc['start'],o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
   h=sha(r.stdout);row['answers'][o]=dict(exit=r.returncode,bytes=len(r.stdout),sha256=h,stderr_sha256=sha(r.stderr),differs=h!=want[o]['sha256'] or r.returncode!=want[o]['exit'])
  except subprocess.TimeoutExpired:row['answers'][o]={'status':'TIMEOUT'}
 with (d/'COMBINED-RESULTS.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(n,row['same_image'],[z.get('differs') for z in row['answers'].values()],flush=True)
