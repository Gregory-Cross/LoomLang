"""Scheduling-only resume of the frozen baseline. Import original data/helpers."""
import native_run as base
from native_run import *
def run():
 start=time.monotonic();prev=[json.loads(l) for l in open('NATIVE-RUNS.jsonl')]
 jobs=[(r,o) for r in rows for o in ('ordinary','linked-exact')]
 assert [(x['name'],x['observer']) for x in prev]==[(r['name'],o) for r,o in jobs[:len(prev)]]
 done=list(prev)
 with open('NATIVE-RUNS.jsonl','a') as f,open(lock,'a+b') as lf:
  pos=len(prev)
  while pos<len(jobs):
   fcntl.flock(lf,fcntl.LOCK_EX);batch=time.monotonic();count=0
   try:
    while pos<len(jobs) and count<40 and (count==0 or time.monotonic()-batch<5):
     r,o=jobs[pos];n=r['name'];raw=(S/'set'/f'{n}.json').read_bytes();assert sha(raw)==r['document_sha256']
     want=r['today'][o];exp=records.get((n,o),b'')
     if want['exit']==0:assert exp and exp.endswith(b'\n') and sha(exp)==want['sha256']
     t=time.monotonic()
     try:
      p=subprocess.run([str(exe),key(raw),o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=20)
      out,err,code=p.stdout,p.stderr,p.returncode;timed=False
     except subprocess.TimeoutExpired as e:out=e.stdout or b'';err=e.stderr or b'';code='timeout';timed=True
     em=err.decode('utf-8','replace');m=re.search(r'has (\d+) pre-entry faults',em);grounds=int(m.group(1)) if m else None
     match=(code==want['exit'] and out==exp and grounds==want['grounds'] and not timed)
     if code==0 and out:
      try:term=json.loads(out.rstrip(b'\n').split(b'\n')[-1]).get('kind');valid=term in ('pre-entry','public-projection') and out.endswith(b'\n')
      except Exception:valid=False
      match=match and valid
     elif code!=0:match=match and not out
     if match:cls='exact-success' if code==0 else 'expected-refusal'
     elif timed:cls='timeout'
     elif code!=want['exit']:cls='exit-difference'
     elif code!=0 and out:cls='refusal-nonvoid'
     elif grounds!=want['grounds']:cls='ground-difference'
     else:cls='byte-difference'
     x={'name':n,'source':r['source'],'observer':o,'start_sha256':sha(raw),'actual_exit':code,'expected_exit':want['exit'],'actual_grounds':grounds,'expected_grounds':want['grounds'],'actual_bytes':len(out),'expected_bytes':len(exp),'actual_sha256':sha(out),'expected_sha256':sha(exp),'classification':cls,'elapsed_seconds':round(time.monotonic()-t,6)}
     if not match:x['first_difference']=first(exp,out);x['diagnostic']=em[:240] if '/workspace/' not in em and '/home/' not in em else '<computer-specific diagnostic withheld>'
     f.write(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n');f.flush();done.append(x);pos+=1;count+=1
   finally:fcntl.flock(lf,fcntl.LOCK_UN)
   print('batch complete',pos,flush=True)
 tot=collections.Counter(x['classification'] for x in done)
 by=collections.Counter(('new' if x['source']=='new' else 'reused',x['classification']) for x in done)
 print(json.dumps({'evaluator_sha256':sha(exe.read_bytes()),'documents':len(rows),'observations':len(done),'classes':dict(tot),'by_provenance':[[i,j,v] for (i,j),v in by.items()],'resume_elapsed_seconds':time.monotonic()-start,'peak_child_rss_kib':resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss},indent=2))
if __name__=='__main__':run()
