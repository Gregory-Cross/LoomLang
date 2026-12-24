"""Run two hand-written JSON docs through our frozen bounded capture function."""
from pathlib import Path
import hashlib,json,sys,fcntl,signal,runpy
w,trial,tool,folder,lock,out=map(Path,sys.argv[1:])
# Our exact already-frozen script is loaded with empty text directory: no translator is invoked.
old=sys.argv[:]
sys.argv=[str(trial),str(w),str(tool),str(w/'empty'),str(w/'empty-ledger.jsonl'),str(lock),str(w/'empty')]
m=runpy.run_path(str(trial));sys.argv=old
with out.open('w') as f:
 for p in sorted(folder.glob('*.json')):
  b=p.read_bytes()
  with lock.open('rb') as l:
   try:signal.alarm(180);fcntl.flock(l,fcntl.LOCK_EX)
   finally:signal.alarm(0)
   try:r=m['evaldoc'](b)
   finally:fcntl.flock(l,fcntl.LOCK_UN)
  print(p.name,r['kind'],r['result'],r['paid'])
  f.write(json.dumps(dict(name=p.name,doc_sha=hashlib.sha256(b).hexdigest(),doc_bytes=len(b),doc_lines=len(b.splitlines()),evaluation=r),ensure_ascii=False,separators=(',',':'))+'\n')
