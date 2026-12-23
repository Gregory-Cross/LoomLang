import pathlib,importlib.util,json,hashlib,subprocess,resource,sys
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';shelf=next((q/'inputs/dot-deliveries').glob('*0408*/examples'))
s=importlib.util.spec_from_file_location('adapter',shelf/'run.py');a=importlib.util.module_from_spec(s);s.loader.exec_module(a)
img=q.parent/'workshop-base/build/evaluator'
assert hashlib.sha256(img.read_bytes()).hexdigest()==a.OLD_SHA
def lim():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
with (d/'REFERENCE.jsonl').open('w') as f:
 for i,raw in enumerate((d/'STARTS.jsonl').read_bytes().splitlines()+(d/'PLANT.jsonl').read_bytes().splitlines()):
  doc=json.loads(raw)
  try:
   p=subprocess.run([str(img),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20,preexec_fn=lim)
   r=a.observe(p.stdout,doc)
   row=dict(i=i,exit=p.returncode,observed=r,bytes=len(p.stdout),sha256=hashlib.sha256(p.stdout).hexdigest(),stderr_bytes=len(p.stderr))
  except Exception as e:row=dict(i=i,error=type(e).__name__,reason=str(e))
  f.write(json.dumps(row,ensure_ascii=False)+'\n');f.flush()
