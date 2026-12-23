from positive import *
import copy
def make(k,g,hook):
 d=json.loads(doc('A-'+k,'tuple',(),g))
 root=d['program']['definitions']['main']
 root['sites']={'r':['case_of','s','q',[[0,'x0'],[1,'x1']],None],'s':['case','q',1,'p'],'p':['literal','one'],'x0':['literal','two'],'x1':['literal','one']}
 d['selection']=['main','s',1]
 if hook:d['context']['schedule']={'selection':['main','s',1],'after':hook,'cause':'timer'}
 return enc(d)
cases=[('normal',(30,10),None),('short',(2,0),None),('host-before',(30,10),'before-quote'),('host-hold',(30,10),'hold'),('host-commit',(30,10),'commit')]
inputs=[('A-'+k,make(k,g,h)) for k,g,h in cases]
(D/'ANALYSIS-SUPPLEMENT-FREEZE.jsonl').write_bytes(b''.join(enc(dict(id=i,doc_b64=b64(b),sha256=S(b))) for i,b in inputs))
(D/'ANALYSIS-SUPPLEMENT-FREEZE.sha256').write_text(S((D/'ANALYSIS-SUPPLEMENT-FREEZE.jsonl').read_bytes())+'  ANALYSIS-SUPPLEMENT-FREEZE.jsonl\n')
# Existing capture schedule used unchanged with independently fixed input set.
exe=Q.parent/'workshop-base3332/build/evaluator';assert S(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
pos=[];logs=[];lock=(Q.parent/'loom-workshop-r5/build.lock').open('a')
for id,b in inputs:
 for obs in ['ordinary','linked-exact']:
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:
   with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
    p=subprocess.run([str(exe),'DOT0336/'+id,obs,'program-stdin',str(len(b))],input=b,stdout=o,stderr=e,timeout=4,preexec_fn=limit);assert o.tell()<=2000000 and e.tell()<=2000000;o.seek(0);e.seek(0);r=o.read();err=e.read()
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  logs.append({'id':id,'observer':obs,'exit':p.returncode,'old_record_b64':b64(r),'stderr_b64':b64(err),'doc_b64':b64(b)})
  if p.returncode!=0:continue
  fresh,stats=forward(r,json.loads(b));pos.append(dict(id=id+'-'+obs,source='new Linux old-record capture analysis supplement',doc_b64=b64(b),record_b64=b64(fresh),observer=obs,doc_sha256=S(b),record_sha256=S(fresh),old_sha256=S(r),formation_count=stats['formation_count']))
(W/'analysis-native.jsonl').write_bytes(b''.join(enc(x) for x in logs))
(W/'positive-analysis.jsonl').write_bytes(b''.join(enc(x) for x in pos))
print('analysis positive',len(pos),'of',len(logs))
