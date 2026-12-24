import pathlib,json,hashlib,subprocess,threading,time,io,re,fcntl,resource
q=pathlib.Path(__file__).resolve().parents[1]
lock=open(q.parent/'loom-workshop-r5/build.lock','a')
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(exe,raw):
 d=json.loads(raw); h=hashlib.sha256(); size=rows=err=mx=0; timed=bad=False; last=False; started=time.monotonic()
 x=subprocess.Popen([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0)
 def feed():
  try:
   v=memoryview(raw)
   while v:
    n=x.stdin.write(v)
    if not n:break
    v=v[n:]
  except OSError:pass
  finally:x.stdin.close()
 def errors():
  nonlocal err
  while True:
   a=x.stderr.read(65536)
   if not a:break
   err+=len(a)
 def stop():
  nonlocal timed
  if x.poll() is None:timed=True;x.kill()
 a=threading.Thread(target=feed,daemon=True); b=threading.Thread(target=errors,daemon=True);a.start();b.start();timer=threading.Timer(30,stop);timer.start()
 try:
  f=io.BufferedReader(x.stdout)
  while True:
   line=f.readline((16<<20)+1)
   if not line:break
   size+=len(line);rows+=1;h.update(line)
   if not line.endswith(b'\n') or len(line)>16<<20:
    bad=True;x.kill();break
   for m in re.finditer(rb'\["formed",\s*(\d+)\]',line):mx=max(mx,int(m[1]))
   if b'"kind":"public-projection"' in line:last=True
  code=x.wait()
 finally:timer.cancel();a.join(1);b.join(1)
 return dict(exit=code,timeout=timed,cut_or_size=bad,bytes=size,rows=rows,sha256=h.hexdigest(),stderr_bytes=err,max_formed_name=mx,public_projection_seen=last,seconds=round(time.monotonic()-started,3))
out=q/'delivery/THRESHOLD-RESULTS.jsonl'
done={(x['name'],x['arm']):x for x in map(json.loads,out.read_text().splitlines())} if out.exists() else {}
for row in json.loads((q/'delivery/THRESHOLD-FREEZE.json').read_text()):
 name=row['name'];raw=(q/'work/threshold'/f'{name}.json').read_bytes(); assert hashlib.sha256(raw).hexdigest()==row['sha256']
 for arm in ('clean','f6'):
  if (name,arm) in done:continue
  if arm=='f6' and 'control' not in name and done[name,'clean']['max_formed_name']<100000:continue
  fcntl.flock(lock,fcntl.LOCK_EX)
  try:r=run(q/f'build-{arm}/evaluator',raw[:-1])
  finally:fcntl.flock(lock,fcntl.LOCK_UN)
  r.update(name=name,arm=arm);done[name,arm]=r
  with out.open('a') as f:f.write(json.dumps(r,sort_keys=True)+'\n')
  print(name,arm,r,flush=True)
