"""43xx local bounded stream measure; no installation, no network."""
import json,hashlib,time,resource,fcntl,subprocess,os,sys,select,signal,tempfile
from pathlib import Path
sys.set_int_max_str_digits(0)
BIN,LOCK,STARTS,OUT=map(Path,sys.argv[1:5])
BIN=BIN.resolve();LOCK=LOCK.resolve();STARTS=STARTS.resolve()
assert hashlib.sha256(BIN.read_bytes()).hexdigest()=='d5311621ce357ab00906952e09e0c74a45af2f622b37c701302774ba687881f9'
rows=json.loads((STARTS/'index.json').read_text())
previous={json.loads(x)['name'] for x in OUT.read_text().splitlines() if x} if OUT.exists() else set()
limit=32*1024**2; t0=time.monotonic()
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def run(row,raw):
 name=row['name']; key='DOT0439/'+name
 with LOCK.open('ab') as lock,tempfile.TemporaryFile() as err:
  # Lock waiting is not measured; bounded panel has at most 180s waiting+running.
  while True:
   try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
   except BlockingIOError:
    if time.monotonic()-t0>180:return None
    time.sleep(.03)
  st=time.monotonic(); pc=time.process_time()
  p=subprocess.Popen([str(BIN),key,'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=err,preexec_fn=cap)
  try:p.stdin.write(raw);p.stdin.close()
  except BrokenPipeError:pass
  h=hashlib.sha256();total=0;buf=b'';lines=0;events=0;first=None;firstbyte=None;W=C=0;paid=0;reason='';rsummary={}; proj=None;last=None;shapes={};bad=0
  while True:
   remaining=8-(time.monotonic()-st)
   if remaining<=0:reason='TIMEOUT';break
   if not select.select([p.stdout],[],[],min(remaining,.5))[0]:continue
   chunk=os.read(p.stdout.fileno(),65536)
   if not chunk:break
   if firstbyte is None:firstbyte=time.monotonic()-st
   total+=len(chunk);h.update(chunk)
   if total>limit:reason='OUTPUT_CAP';break
   buf+=chunk
   while b'\n' in buf:
    line,buf=buf.split(b'\n',1)
    if first is None:first=time.monotonic()-st
    lines+=1
    try:
     obj=json.loads(line)
     k=obj['kind'];shapes[k]=shapes.get(k,0)+1
     if k=='private-event':
      events+=1;last=obj
      w,c=obj['event_debit'];W+=w;C+=c;paid+=int(w>0 or c>0)
      rowname=obj['event']
      # fragment-level price row identity, if present
      prim=obj.get('primitive',{})
      if isinstance(prim,dict):rowname+=':'+str(prim.get('route',''))+':'+str(prim.get('result_source',''))[:100]
      a=rsummary.setdefault(rowname,[0,0,0]);a[0]+=1;a[1]+=w;a[2]+=c
     elif k=='public-projection':
      pr=obj['projection'];proj={'members':sorted(pr),'result_chars':len(str(pr.get('result',''))),'result':str(pr.get('result',''))[:96],'stop':pr.get('stop'),'failure':bool(pr.get('failure')),'accesses':len(obj.get('private_projection_accesses',[]))}
    except (ValueError,KeyError,TypeError):bad+=1
  if reason:
   try:p.kill()
   except ProcessLookupError:pass
  p.stdout.close()
  _,status,ru=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(status)
  wall=time.monotonic()-st;err.seek(0);es=err.read(2048).decode('utf8','replace')
  if not reason:
   reason='COMPLETE' if p.returncode==0 and proj is not None and not bad and not buf else 'TOOL_ERROR' if p.returncode==2 else 'INCOMPLETE'
  return {**row,'status':reason,'exit':p.returncode,'seconds':wall,'first_byte_s':firstbyte,'first_line_s':first,'consumer_cpu_s':time.process_time()-pc,'child_user_s':ru.ru_utime,'child_sys_s':ru.ru_stime,'rss_kib':ru.ru_maxrss,'W':W,'C':C,'paid_events':paid,'attempted_events':events,'lines':lines,'bytes_out':total,'sha_out':h.hexdigest(),'projection':proj,'bad_lines':bad,'last_request':last.get('requested') if last else None,'rows':rsummary,'kinds':shapes,'stderr_head':es,'partial_tail_bytes':len(buf)}
with OUT.open('a') as out:
 for row in rows:
  if row['name'] in previous:continue
  if time.monotonic()-t0>180:break
  raw=(STARTS/(row['name']+'.json')).read_bytes();assert hashlib.sha256(raw).hexdigest()==row['sha256']
  r=run(row,raw)
  if r is None:break
  print(json.dumps(r,separators=(',',':')),file=out,flush=True)
  print(r['name'],r['status'],r['exit'],r['W'],r['C'],r['seconds'],r['bytes_out'],flush=True)
