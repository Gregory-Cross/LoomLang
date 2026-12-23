"""Bounded serial actual pinned reference capture, no mutants."""
from pathlib import Path
import json,hashlib,sys,fcntl,tempfile,resource,subprocess,time,collections
Q=Path(sys.argv[1]).resolve();W=Q/'work';P=W/'panel';EXE=Q.parent/'workshop-base3332/build/evaluator';LOCK=Q.parent/'loom-workshop-r5/build.lock';CAP=2_000_000;OBS=['ordinary','linked-exact'];SHA=lambda b:hashlib.sha256(b).hexdigest();assert SHA(EXE.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad';expected=list(map(json.loads,(P/'EXPECTED.jsonl').open()));assert len(expected)==145

def limit():resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def run():
 lock=LOCK.open('a');active=0.;i=0;rawdir=W/'raw';rawdir.mkdir();log=(W/'raw-index.jsonl').open('w')
 while i<len(expected) and active<90:
  fcntl.flock(lock,fcntl.LOCK_EX);tic=time.monotonic()
  try:
   while i<len(expected) and time.monotonic()-tic<4.5 and active+time.monotonic()-tic<90:
    r=expected[i];b=(P/(r['id']+'.json')).read_bytes();assert SHA(b)==r['sha256'];doc=json.loads(b);key=doc['batch']+'/'+doc['start'];assert doc['start']==r['id']
    for o in OBS:
     q={'id':r['id'],'observer':o,'doc_sha':SHA(b),'exit':None,'incomplete':None};began=time.monotonic()
     with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
      try:p=subprocess.run([str(EXE),key,o,'program-stdin',str(len(b))],input=b,stdout=out,stderr=err,timeout=4,preexec_fn=limit);q['exit']=p.returncode
      except subprocess.TimeoutExpired:q['incomplete']='timeout'
      if out.tell()>CAP or err.tell()>CAP:q['incomplete']='stream-cap'
      if q['exit'] is not None and q['exit']<0:q['incomplete']=q['incomplete'] or 'signal'
      out.seek(0);err.seek(0);a=out.read();e=err.read()
     name=r['id']+'-'+o;(rawdir/(name+'.jsonl')).write_bytes(a);(rawdir/(name+'.err')).write_bytes(e);q.update(stdout_sha=SHA(a),stdout_bytes=len(a),stderr_sha=SHA(e),stderr_bytes=len(e),wall_s=round(time.monotonic()-began,6));log.write(json.dumps(q,separators=(',',':'))+'\n');log.flush()
    i+=1
  finally:active+=time.monotonic()-tic;fcntl.flock(lock,fcntl.LOCK_UN)
 print('capture docs',i,'offers',i*2,'active',round(active,6))
if __name__=='__main__':run()
