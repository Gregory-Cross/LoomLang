"""Draw comparisons: complete ending/record SHA only; no per-event tariff parsing."""
import sys,json,hashlib,pathlib,time,subprocess,selectors,os,resource,collections
from measure import ROOT,start,cap,E4
n=sys.argv[2];first,last=map(int,sys.argv[3:5])
oldfolder=next((ROOT/'inputs/examples').glob(n+'*'));name=oldfolder.name
old=json.loads((oldfolder/'program.json').read_text());new=json.loads((ROOT/'delivery/programs'/(name+'.json')).read_text())
kind=next(r['kind'] for r in json.loads((ROOT/'inputs/examples/catalogue.json').read_text()) if r['name']==name)
def digest(x):return hashlib.sha256(x).hexdigest()
def one(t,x):
 doc,b,claim=start(t,kind,x)
 p=subprocess.Popen([str(E4),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap)
 tm=time.monotonic();n=0;err=0;tail=b'';prev=b'';h=hashlib.sha256();status=None
 try:
  # Use input temp file instead of deadlock on unexpectedly early stdout; evaluator reads full stated bytes first.
  try:p.stdin.write(b);p.stdin.close()
  except BrokenPipeError:pass
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,'o');sel.register(p.stderr,selectors.EVENT_READ,'e')
  try:
   while sel.get_map():
    delay=30+tm-time.monotonic()
    if delay<=0:status='timeout';break
    ev=sel.select(delay)
    if not ev:status='timeout';break
    for k,_ in ev:
     c=os.read(k.fd,65536)
     if not c:sel.unregister(k.fileobj);continue
     if k.data=='e':err+=len(c)
     else:
      h.update(c);n+=len(c);cs=(tail+c).split(b'\n');tail=cs.pop()
      if cs:prev=cs[-1]
      if len(tail)>1024**2 or any(len(z)>1024**2 for z in cs):status='line-cap';break
     if err>1024**2 or n>64*1024**2:status='stream-cap';break
    if status:break
   if status:p.kill()
   p.wait(timeout=3)
  finally:sel.close()
  end=None
  if status is None and p.returncode==0 and not tail and prev:
   a=json.loads(prev)
   if a.get('kind')=='public-projection':
    pr=a['projection'];end={k:pr[k]for k in ('result','failure','stop')if k in pr}
  if not status:status='complete' if end else 'exit'+str(p.returncode)
  return end,dict(status=status,bytes=n,sha256=h.hexdigest(),start_sha256=digest(b),wall_s=round(time.monotonic()-tm,6))
 finally:
  if p.poll() is None:p.kill();p.wait()
  p.stdout.close();p.stderr.close()
xs=pathlib.Path(f'/tmp/loom-q0603/data/{n}-draw.jsonl').read_text().splitlines()[first:last]
for l in xs:
 x=json.loads(l)
 ea,a=one(old,x['value']);eb,b=one(new,x['value'])
 ok=ea is not None and eb is not None and 'stop' not in ea and 'stop' not in eb
 print(json.dumps({'job':n,'i':x['id'],'kind':x['kind'],'input_sha256':digest(json.dumps(x['value'],sort_keys=True).encode()),'same':ok and ea==eb,'comparable':ok,'a':a,'b':b},separators=(',',':')),flush=True)
