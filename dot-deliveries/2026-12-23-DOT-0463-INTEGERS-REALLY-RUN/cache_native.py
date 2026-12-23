import os,sys,pathlib,subprocess,fcntl,resource,time,json,hashlib
from programs import start,panel
from checker import expected,tup
from run import run,wire,sha
Q=pathlib.Path(__file__).resolve().parent.parent
D=Q/'delivery';work=Q/'native-objects'
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
os.environ.update(LOOM_TREE=str(Q/'source'),LOOM_WORK=str(work),LOOM_EVALUATOR=str(Q/'native-build/evaluator'))
sys.path.insert(0,str(Q/'tools'))
import both
from a1_emit import a2_subject
import calls
def key(doc):
 # Literal closure and admission names are part of the subject. Exact additional structural wire equality narrows reuse.
 return a2_subject.record(doc),wire({x:doc[x]for x in ('program','context','declarations','admissions','offered','builtin_pool')})
def compile_locked(doc):
 # Non-blocking attempts with a wall bound.
 with (Q.parent/'loom-workshop-r5/build.lock').open('a') as f:
  lim=time.monotonic()+90
  while True:
   try:fcntl.flock(f.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB);break
   except BlockingIOError:
    if time.monotonic()>lim:raise TimeoutError('heavy build lock 90s')
    time.sleep(.1)
  try:return both.image(doc,'production')
  finally:fcntl.flock(f.fileno(),fcntl.LOCK_UN)
def native_pair(d,ref,cache):
 now=time.monotonic();calls.check_profile(d);k=key(d);subhash=sha(k[0]);keyhash=sha(k[0]+b'\x00'+k[1]);grounds=calls.program_grounds(d)
 if grounds:return dict(equal=False,why='compiler pre-entry grounds',grounds=grounds,subject_sha256=subhash)
 hit=k in cache
 if hit:im,ih,ph=cache[k];assert sha(im.read_bytes())==ih and sha((im.parent/'program.c').read_bytes())==ph
 else:
  im=compile_locked(d);ih=sha(im.read_bytes());ph=sha((im.parent/'program.c').read_bytes());cache[k]=(im,ih,ph)
 elapsed=time.monotonic()-now
 rc,out,err,live=both.compiled(im,d,'ordinary',timeout=15)
 closed=bool(live and live['evidence']=='ok' and live['blocks_allocated']==live['blocks_freed'] and live['final_acquired']==live['final_released'])
 return dict(native_exit=rc,native_stderr=err[:500],native_bytes=len(out),native_sha256=sha(out),native_lines=out.count(b'\n'),reuse=hit,subject_sha256=subhash,cache_key_sha256=keyhash,grounds=0,bind_seconds=elapsed,native_seconds=time.monotonic()-now-elapsed,live_closed=closed,equal=(rc==0 and closed and out==ref),image_sha256=ih,program_sha256=ph)
def main():
 cases=list(panel());cache={};finished=set()
 mode=sys.argv[1] if len(sys.argv)>1 else 'all'
 paths=[D/'NATIVE.jsonl']
 if mode in ('hits','misses'):paths.append(D/'CACHED.jsonl')
 if mode=='misses':paths.append(D/'HITS.jsonl')
 prior=[json.loads(line)for p in paths if p.exists()for line in p.read_text().splitlines()]
 for row in prior:
  finished.add(row['index'])
  if not row.get('equal'):continue
  i=row['index'];label,a,b=cases[i];d=start('rows',a,b,label=label)
  calls.check_profile(d)
  if calls.program_grounds(d):raise ValueError('prior ground change')
  assert row['input_sha256']==sha(wire(d))
  imgs=[x/'image' for x in (work/'images').iterdir()if (x/'image').exists() and sha((x/'image').read_bytes())==row['image_sha256']and sha((x/'program.c').read_bytes())==row['program_sha256']]
  if imgs:cache[key(d)]=(imgs[0],row['image_sha256'],row['program_sha256'])
 order=list(range(20))+list(range(2000,2016))+list(range(20,2000))+list(range(2016,2289))
 for i in order:
  if i in finished:continue
  label,a,b=cases[i];d=start('rows',a,b,label=label)
  if mode=='hits' and key(d) not in cache:
   with (D/'DEFERRED.jsonl').open('a') as f:
    k=key(d);f.write(json.dumps(dict(index=i,label=label,subject_sha256=sha(k[0]),cache_key_sha256=sha(k[0]+b'\x00'+k[1]),status='DEFERRED_BUILD'))+'\n')
   continue
  s,out=run(d,tup(*expected(a,b,'rows')))
  if s.get('ok'):
   try:s.update(native_pair(d,out,cache))
   except Exception as ex:s.update(equal=False,native_error=repr(ex))
  print(json.dumps(dict(index=i,label=label,a=a,b=b,arm='subject-cache',**s),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
