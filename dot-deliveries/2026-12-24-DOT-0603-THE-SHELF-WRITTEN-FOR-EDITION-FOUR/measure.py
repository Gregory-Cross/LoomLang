import json,sys,hashlib,resource,subprocess,selectors,os,time,collections
from pathlib import Path
ROOT=Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
sys.path.insert(0,str(ROOT/'inputs/examples'))
import run as shelf
E4=Path('/tmp/loom-q0603/eval4'); E3=Path('/tmp/loom-q0603/eval3')
def sha(x):return hashlib.sha256(x).hexdigest()
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
def start(t,kind,data,ed=4):
 doc,_,claim=shelf.make_start(t,kind,data)
 if ed==4:doc['context']['descriptors']['profile']='a4-pair'
 return doc,shelf.raw(doc),claim
def measure(t,kind,data,ed=4):
 doc,b,claim=start(t,kind,data,ed)
 cmd=[str(E4 if ed==4 else E3),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(b))]
 tm=time.monotonic();p=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap)
 try:
  try:p.stdin.write(b);p.stdin.close()
  except BrokenPipeError:pass
  sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ,'o');sel.register(p.stderr,selectors.EVENT_READ,'e')
  h=hashlib.sha256();n=0;err=0;pending=b'';last=None;st=None;paid=[0,0];commits=0;group=collections.Counter();bill=collections.defaultdict(lambda:[0,0]);deadline=tm+30
  try:
   while sel.get_map():
    delay=deadline-time.monotonic()
    if delay<=0:st='timeout';break
    events=sel.select(delay)
    if not events:st='timeout';break
    for k,_ in events:
     c=os.read(k.fd,65536)
     if not c:sel.unregister(k.fileobj);continue
     if k.data=='e':err+=len(c)
     else:
      n+=len(c);h.update(c);pending+=c
      ls=pending.split(b'\n');pending=ls.pop()
      for l in ls:
       if len(l)>1024**2:st='line-cap';break
       a=json.loads(l);last=a
       if a.get('kind')=='private-event' and a.get('committed_prefix_after',0)>a.get('committed_prefix_before',0):
        w,cc=a['event_debit'];paid[0]+=w;paid[1]+=cc;commits+=1
        key=(str(a.get('event')),str(a.get('definition')))
        group[key]+=1;bill[key][0]+=w;bill[key][1]+=cc
        if a['committed_pair']!=paid:st='account-mismatch';break
     if n>64*1024**2 or err>1024**2 or len(pending)>1024**2:st='stream-cap';break
     if st:break
    if st:break
   if st:p.kill()
   pid,rc,ru=os.wait4(p.pid,0);p.returncode=os.waitstatus_to_exitcode(rc)
  finally:sel.close()
  complete=not st and p.returncode==0 and not pending and last and last.get('kind')=='public-projection'
  ending=None
  if complete:
   pr=last['projection'];ending={k:pr[k] for k in ('result','failure','stop') if k in pr}
  return dict(status='complete' if complete else st or 'exit'+str(p.returncode),ending=ending,paid=paid,commits=commits,bytes=n,sha256=h.hexdigest(),start_sha256=sha(b),wall_s=time.monotonic()-tm,rss_kib=ru.ru_maxrss,
              group=[dict(event=k[0],definition=k[1],count=group[k],paid=bill[k]) for k in sorted(group)])
 finally:
  if p.poll() is None:p.kill();p.wait()
  p.stdout.close();p.stderr.close()
def baseline(a,b):
 rows=json.loads((ROOT/'inputs/examples/catalogue.json').read_text())[a:b]
 path=ROOT/'inputs/examples'
 for row in rows:
  job=row['name'];folder=path/job;t=json.loads((folder/'program.json').read_text()); exp=json.loads((folder/'answers.json').read_text())
  grouped=collections.defaultdict(lambda:[0,0,0])
  rs=[]
  for answer in exp:
   d=json.loads((folder/answer['input']).read_text());r=measure(t,row['kind'],d)
   rs.append({k:v for k,v in r.items() if k!='group' and k!='ending'}|{'input':answer['input'],'matches':r['status']=='complete' and r['ending']==answer['ending'] and r['paid']==answer['paid']})
   for e in r['group']:
    key=(e['event'],e['definition']);g=grouped[key];g[0]+=e['count'];g[1]+=e['paid'][0];g[2]+=e['paid'][1]
  print(json.dumps({'job':job,'runs':rs,'aggregate':[{'event':k[0],'definition':k[1],'count':v[0],'W':v[1],'C':v[2]} for k,v in sorted(grouped.items())]},separators=(',',':')),flush=True)
if __name__=='__main__':
 baseline(int(sys.argv[2]),int(sys.argv[3]))
