from pathlib import Path
import sys,json,hashlib,subprocess,resource,time,signal,os,selectors,tempfile,fcntl,re
sys.set_int_max_str_digits(0)
w=Path(sys.argv[1]);tool=Path(sys.argv[2]).resolve();folder=Path(sys.argv[3]);dest=Path(sys.argv[4]);lock=Path(sys.argv[5]);docs=Path(sys.argv[6]);docs.mkdir(exist_ok=True)
H=lambda b:hashlib.sha256(b).hexdigest()
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def expire(*_):raise TimeoutError
signal.signal(signal.SIGALRM,expire)
def evaldoc(b):
 d=json.loads(b);key=d.get('fixture_key') or d['batch']+'/'+d['start'];h=hashlib.sha256();eh=hashlib.sha256();size=lines=events=es=0;paid=[0,0];buf=bytearray();last=None;why=None;err=bytearray();t=time.monotonic();deadline=t+60
 with tempfile.TemporaryFile() as inp:
  inp.write(b);inp.seek(0);p=subprocess.Popen([str(w/'ref-build/evaluator'),key,'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap,start_new_session=True)
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,0);sel.register(p.stderr,selectors.EVENT_READ,1)
  while sel.get_map():
   rem=deadline-time.monotonic()
   if rem<=0:why='timeout';break
   for k,_ in sel.select(rem):
    z=os.read(k.fileobj.fileno(),min(65536,((1<<20)+1-es) if k.data else ((128<<20)+1-size)))
    if not z:sel.unregister(k.fileobj);continue
    if k.data:
     err.extend(z);eh.update(z);es+=len(z)
     if es>1<<20:why='stderr cap';break
    else:
     buf.extend(z);h.update(z);size+=len(z)
     while (i:=buf.find(b'\n'))>=0:
      piece=bytes(buf[:i]);del buf[:i+1];lines+=1
      try:r=json.loads(piece)
      except ValueError:why='bad record';break
      if r.get('kind')=='private-event':
       events+=1;paid=[a+b for a,b in zip(paid,r['event_debit'])]
       if paid!=r.get('committed_pair'):why='aggregate paid mismatch';break
      last=r
     if why:break
     if size>128<<20:why='stream cap';break
     if len(buf)>8<<20:why='line cap';break
   if why:break
  sel.close();p.stdout.close();p.stderr.close()
  if why:
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
  try:p.wait(timeout=max(.01,deadline-time.monotonic()))
  except subprocess.TimeoutExpired:
   why=why or 'timeout'
   try:os.killpg(p.pid,signal.SIGKILL)
   except ProcessLookupError:pass
   p.wait()
 cls='incomplete';res=None;axis=None
 if not why and not buf:
  if p.returncode==2 and size==0 and err.startswith((b'program:',b'reader:',b'document:',b'refused:')):cls='document-refused'
  elif p.returncode==0 and last:
   if last.get('kind')=='pre-entry':cls='pre-entry'
   elif last.get('kind')=='public-projection':
    pr=last['projection']
    if 'result'in pr:cls='result';res=pr['result']
    elif 'stop'in pr:cls='stop';axis=pr['stop'].get('axis')
    elif 'failure'in pr:cls='failure'
 return dict(kind=cls,result=res,axis=axis,exit=p.returncode,reason=why,paid=paid,events=events,lines=lines,bytes=size,sha256=h.hexdigest(),stderr_bytes=es,stderr_sha=eh.hexdigest(),seconds=round(time.monotonic()-t,6))
with dest.open('w') as f:
 for p in sorted(folder.glob('*.loom')):
  b=p.read_bytes();r=dict(name=p.name,text_sha=H(b),text_bytes=len(b),text_lines=len(b.splitlines()))
  with lock.open('rb') as l:
   try:signal.alarm(180);fcntl.flock(l,fcntl.LOCK_EX)
   except TimeoutError:print('deferred',p.name);continue
   finally:signal.alarm(0)
   try:
    t=time.monotonic()
    try:x=subprocess.run([sys.executable,'-B',str(tool),'doc',str(p.resolve())],capture_output=True,timeout=30,preexec_fn=cap)
    except subprocess.TimeoutExpired:r.update(translator='timeout',translator_seconds=round(time.monotonic()-t,6));x=None
    if x is not None:
     errmsg=x.stderr.decode(errors='replace').replace(str(p.resolve()),p.name)
     m=re.search(r'line (\d+):',errmsg);linen=int(m[1]) if m else None;source=b.decode().splitlines()
     r.update(translator='doc' if x.returncode==0 else 'refused',translator_exit=x.returncode,translator_seconds=round(time.monotonic()-t,6),message=errmsg.strip(),offending_line=source[linen-1] if linen and linen<=len(source) else None)
     if x.returncode==0:
      doc=x.stdout;json.loads(doc);(docs/(p.stem+'.json')).write_bytes(doc);r.update(doc_sha=H(doc),doc_bytes=len(doc),evaluation=evaldoc(doc))
   finally:fcntl.flock(l,fcntl.LOCK_UN)
  f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
  print(p.name,r['translator'],r.get('message'),r.get('evaluation',{}).get('kind'),r.get('evaluation',{}).get('result'),flush=True)
