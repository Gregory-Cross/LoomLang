from pathlib import Path
import json,hashlib,gzip,base64,shutil,fcntl,subprocess,resource,time
P=Path(__file__).parent;Q=P.parent;lock=Q.parent/'loom-workshop-r5/build.lock';repo=Q/'helper-repo';out=Q/'helper-build'
def sha(b):return hashlib.sha256(b).hexdigest()
(repo/'reference/ocaml').mkdir(parents=True,exist_ok=True);out.mkdir(exist_ok=True)
helper=repo/'reference/ocaml/linux-quickstart.py';shutil.copyfile(P/'corrected/reference/ocaml/linux-quickstart.py',helper)
shutil.copyfile(Q/'helper-source/run.py',repo/'reference/ocaml/run.py')
assert sha(helper.read_bytes())=='230cc3142f5cef1245ac0269b38122ba4edc58cbe53079f7203dc9fb79d4b48a'
assert sha((repo/'reference/ocaml/run.py').read_bytes())=='00c306f126b3f2db51947529ed576235b5b7d498953662cd319832951ed96b31'
shutil.copyfile(Q.parent/'workshop-base356/build/evaluator',out/'evaluator');(out/'evaluator').chmod(0o755);assert sha((out/'evaluator').read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
record=out/'record.jsonl'
reader=P/'corrected/docs/start/read_record.py';assert sha(reader.read_bytes())=='e037ee4f1ddaf19182d19f83313a37a9a0d62059153aba5c31d034d7a04defe3'
def printable(b):return b.decode(errors='replace').replace(str(Q)+'/','')
def read_record(b):
 path=Q/'reader-input.jsonl';path.write_bytes(b)
 p=subprocess.run(['python','-B',str(reader),str(path)],capture_output=True,timeout=12)
 return {'status':p.returncode,'stdout':printable(p.stdout),'stderr':printable(p.stderr)}
def raw(r):
 z=b''.join(base64.b64decode((P/'captures'/x).read_bytes()) for x in r['record']['parts']);b=gzip.decompress(z);assert sha(b)==r['record']['sha256'];return b
def snapshot():
 return sha(record.read_bytes()) if record.exists() else None
preds=list(map(json.loads,(P/'PREDICTIONS.jsonl').read_text().splitlines()))
with open(P/'HELPERS.jsonl','w') as f:
 for r in map(json.loads,(P/'RESULTS.jsonl').read_text().splitlines()):
  key=r['key'];pred=preds[r['index']];b=raw(r);old=snapshot()
  with open(lock,'a') as l:
   fcntl.flock(l,fcntl.LOCK_EX)
   t=time.monotonic()
   p=subprocess.run(['python','-B',str(helper),str(out),'run',str(P/pred['path']),r['observer']],capture_output=True,timeout=65)
   sec=time.monotonic()-t;fcn=fcntl.flock(l,fcntl.LOCK_UN)
  new=snapshot();k=r['kind'];expect={'return':'Result:','stop':'Stopped:','failure':'No rule fits:','host':'Ended:','pre':'Refused before the run:','tool':'Refused:'}[k]
  # helper uses exact key as native, records must byte-match including observer
  checks={'status':p.returncode==(2 if k=='tool' else 0),'label':(p.stderr if k=='tool' else p.stdout).startswith(expect.encode()),'record':new==(old if k=='tool' else sha(b))}
  rr=read_record(b);rc=1 if k in ('pre','tool') else 0
  checks['reader']=rr['status']==rc and ('The sums agree.' in rr['stdout'] if rc==0 else 'nothing to check' in rr['stderr'])
  # Full table output retained compressed via separately written payload if long.
  row=dict(key=key,index=r['index'],observer=r['observer'],kind=k,helper_status=p.returncode,helper_stdout=printable(p.stdout),helper_stderr=printable(p.stderr),previous_record=old,new_record=new,reader=rr,checks=checks,seconds=round(sec,6))
  print(json.dumps(row,ensure_ascii=False,separators=(',',':')),file=f,flush=True)
  print(key,r['observer'],k,all(checks.values()),[x for x,y in checks.items() if not y],flush=True)
 # benign record-only corruptions, never spoof native.
 r=next(x for x in map(json.loads,(P/'RESULTS.jsonl').read_text().splitlines()) if x['key']=='fund-exact' and x['observer']=='ordinary');b=raw(r);lines=b.splitlines(keepends=True);last=json.loads(lines[-1]);last['projection']['result']=999
 for key,data,expected in [('missing-ending',b''.join(lines[:-1]),1),('changed-result',b''.join(lines[:-1])+(json.dumps(last)+'\n').encode(),0)]:
  rr=read_record(data);print(json.dumps({'synthetic_record_only':key,'reader':rr,'expected_exit':expected,'checks':{'reader':rr['status']==expected}}),file=f,flush=True)
