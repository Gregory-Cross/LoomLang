import run,os,selectors,subprocess,resource,hashlib,json,time,tempfile,fcntl,pathlib
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
d,b,w,v=run.make('parameters',1024)
old=next(z for z in map(json.loads,pathlib.Path('../coarse.jsonl').read_text().splitlines()) if z.get('family')=='parameters' and z.get('n')==1024)
assert old['status']=='stream-cap' and old['input_sha256']==hashlib.sha256(b).hexdigest()
cap=256*2**20;deadline=None;h={k:hashlib.sha256() for k in ('out','err')};counts={'out':0,'err':0};tail=b'';err_preview=b'';lines=0;paid=[0,0];projection=None;fault=None
def lim():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
with run.LOCK.open('rb') as lock,tempfile.TemporaryFile() as inp:
 inp.write(b);inp.seek(0);fcntl.flock(lock,fcntl.LOCK_EX);start=time.monotonic();deadline=start+60
 p=subprocess.Popen([str(run.EXE),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=lim)
 sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,'out');sel.register(p.stderr,selectors.EVENT_READ,'err')
 while sel.get_map() and not fault:
  remain=deadline-time.monotonic()
  if remain<=0:fault='timeout';break
  for key,_ in sel.select(remain):
   x=os.read(key.fd,65536);k=key.data
   if not x:sel.unregister(key.fileobj);continue
   remaining=cap-sum(counts.values())
   if len(x)>remaining:
    x=x[:remaining];fault='stream-cap'
   h[k].update(x);counts[k]+=len(x)
   if k=='err':err_preview=(err_preview+x)[:1000]
   else:
    chunks=(tail+x).split(b'\n');tail=chunks.pop()
    for raw in chunks:
     lines+=1
     a=json.loads(raw)
     if a.get('kind')=='private-event':
      q=a['event_debit'];paid=[paid[i]+q[i] for i in (0,1)]
     if a.get('kind')=='public-projection':projection=a['projection']
   if fault:break
 if fault:p.kill()
 r=p.wait(timeout=5);wall=time.monotonic()-start
z={'family':'parameters','n':1024,'input_sha256':old['input_sha256'],'main_status':old['status'],'exit':r,'fault':fault,'wall_s':wall,'bytes':counts,'sha256':{k:v.hexdigest() for k,v in h.items()},'lines':lines,'terminal_LF':not tail,'projection':projection,'paid':paid,'stderr':err_preview.decode(errors='replace'),'match':not fault and r==0 and not tail and counts['err']==0 and paid==w and projection is not None and projection.get('result')==v}
print(json.dumps(z,ensure_ascii=False))
