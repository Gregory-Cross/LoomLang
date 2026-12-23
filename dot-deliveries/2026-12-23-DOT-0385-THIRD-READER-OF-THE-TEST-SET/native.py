from pathlib import Path
import resource,fcntl,subprocess,tempfile,hashlib,json,time,sys,glob
P=Path(__file__).resolve().parent;R=P.parent.parent;BASE='49c09ddd647938657351d35596f18ebc79bb8036';BIN=R/'workshop-base356/build/evaluator';EH='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad';sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(BIN.read_bytes())==EH
M=next((P.parent/'inputs/dot-deliveries').glob('*0302*/evaluator/DEPENDENCIES.json'));D=json.loads(M.read_text());locks=[x for x in D['files'] if x['path']=='reference/ocaml/run.py' or x['path'].startswith('reference/ocaml/src/')];assert len(locks)==19
rec=[]
for x in locks:
 b=subprocess.check_output(['git','--git-dir='+str(R/'public-queue-r4/repo.git'),'show',BASE+':'+x['path']]);assert len(b)==x['bytes'] and sha(b)==x['sha256'];rec.append({**x,'verified_at_base':BASE})
(P/'NATIVE-BINDINGS.json').write_text(json.dumps(dict(binary_sha256=EH,paths=rec,authority='0302 bound regular dependency subset 19; exact base bytes match'),indent=2)+'\n')
CAP=8*1024*1024;MEM=1<<30;TIME=12
def limits():resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
expected=json.loads((P/'EXPECTED-22.json').read_text());banks={rule:{(a,b):c.encode() for a,b,c in map(json.loads,(P.parent/'reconstructed'/('records-'+rule+'.jsonl')).open())} for rule in ('today','decided')};data=P.parent/'native';data.mkdir(exist_ok=False);rows=[]
for name,x in sorted(expected.items()):
 b=(P/'documents'/(name+'.json')).read_bytes();assert sha(b)==x['document'] and b.endswith(b'\n');raw=b[:-1]
 try:d=json.loads(raw);key=d['batch']+'/'+d['start'];key.encode()
 except (ValueError,KeyError,TypeError):key='x/x'
 for o in ('ordinary','linked-exact'):
  with (R/'loom-workshop-r5/build.lock').open('ab') as lock,tempfile.TemporaryFile() as of,tempfile.TemporaryFile() as ef:
   fcntl.flock(lock,fcntl.LOCK_EX);t=time.monotonic();fault=None;rc=None
   try:rc=subprocess.run([str(BIN),key,o,'program-stdin',str(len(raw))],input=raw,stdout=of,stderr=ef,timeout=TIME,preexec_fn=limits).returncode
   except subprocess.TimeoutExpired:fault='timeout'
   if of.tell()>=CAP or ef.tell()>=CAP:fault='stream-cap'
   of.seek(0);ef.seek(0);out,err=of.read(),ef.read();elapsed=time.monotonic()-t;fcntl.flock(lock,fcntl.LOCK_UN)
  res=dict(name=name,observer=o,exit=rc,cap=fault,stdout_sha256=sha(out),stdout_bytes=len(out),stderr_sha256=sha(err),stderr_bytes=len(err),elapsed_s=round(elapsed,6),input_sha256=sha(raw));(data/(name+'-'+o+'.stdout')).write_bytes(out);(data/(name+'-'+o+'.stderr')).write_bytes(err)
  for rule in ('today','decided'):
   want=x[rule][o]
   if want['exit']==0:
    e=banks[rule][name,o];assert sha(e)==want['sha256'];ok=rc==0 and not err and out==e
   else:ok=rc==2 and not out and err.decode('utf8','replace').rstrip('\r\n')==want['words']
   res[rule]='INCOMPLETE' if fault else 'MATCH' if ok else 'DIFF'
  if rc==0 and out and not fault:
   lines=list(map(json.loads,out.splitlines()));proj=next((a['projection'] for a in lines if a['kind']=='public-projection'),None);events=[a for a in lines if a['kind']=='private-event'];res.update(projection=proj,paid=events[-1]['committed_pair'] if events else None,report=next((a['report'] for a in lines if a['kind']=='pre-entry'),None))
  else:res['stderr_words']=err.decode('utf8','replace').rstrip('\r\n')
  rows.append(res);print(name,o,res['today'],res['decided'],flush=True)
(P/'NATIVE-22.json').write_text(json.dumps(rows,indent=1,ensure_ascii=False)+'\n');print('today',sum(x['today']=='MATCH' for x in rows), 'decided',sum(x['decided']=='MATCH' for x in rows), 'caps',sum(x['cap'] is not None for x in rows))
