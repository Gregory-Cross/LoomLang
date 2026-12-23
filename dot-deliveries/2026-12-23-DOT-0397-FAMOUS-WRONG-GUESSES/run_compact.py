"""Serial E3 model/native author checks. All runtime limits explicit."""
import sys,json,time,resource,subprocess,tempfile,hashlib,pathlib,base64
from checkers_compact import *
from panel import *
P=pathlib.Path(sys.argv[1]);mode=sys.argv[2];rs=json.loads((P/'PANEL.json').read_text())
resource.setrlimit(resource.RLIMIT_AS,(1073741824,)*2);resource.setrlimit(resource.RLIMIT_FSIZE,(8000001,)*2);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
sys.setrecursionlimit(100000)
def wire(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def save(o):print(json.dumps(o,separators=(',',':')),flush=True)
if mode=='oracle':
 for x in rs:
    if x['name']=='historic':
     t=time.monotonic();r=oracle(x['kind'],x['input']);save({'kind':x['kind'],'oracle':r,'expected':x['expected'],'seconds':time.monotonic()-t,'match':r==x['expected']})
elif mode=='model':
 for x in rs:
    for e in (False,True):
      d=start(x['kind'],x['input'],x['name'],e)
      meter=Meter(d,cap=200000);t=time.monotonic()
      try:v=meter.run();out=v if type(v)is int else repr(v);state='complete'
      except (Cut,RecursionError) as exc:state='incomplete:'+str(exc);out=None
      save({'kind':x['kind'],'name':x['name'],'builtin':e,'out':out,'expected':x['expected'],'state':state,'match':out==x['expected'],'W':meter.W,'C':meter.C,'events':meter.E,'rows':dict(meter.rows),'seconds':time.monotonic()-t})
elif mode=='native':
 exe=pathlib.Path(sys.argv[3]).resolve()
 assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 lo,hi=map(int,sys.argv[4:6])
 for x in rs[lo:hi]:
    d=start(x['kind'],x['input'],x['name']);b=wire(d);t=time.monotonic();rc=None;err=None;stdout=b'';stderr=b''
    with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as g:
      try:
       p=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=f,stderr=g,timeout=5,close_fds=False);rc=p.returncode
      except subprocess.TimeoutExpired:err='timeout'
      f.seek(0);g.seek(0);stdout=f.read(8000001);stderr=g.read(8000001)
      if len(stdout)>8000000 or len(stderr)>8000000:err='stream-cap'
      elif rc is not None and rc<0:err='signal:'+str(rc)
    paid=None;result=None;count=0
    if rc==0 and err is None:
      try:
       records=[json.loads(s)for s in stdout.splitlines()]
       if records and records[-1]['kind']=='public-projection':
        result=records[-1]['projection'].get('result');paid=[0,0]
        for r in records:
         if r['kind']=='private-event':
          count+=1
          for j,v in enumerate(r['event_debit']):paid[j]+=v
       else:err='pre-entry/no projection'
      except Exception as exc:err='parse:'+repr(exc)
    elif err is None:err='tool-error'
    save({'kind':x['kind'],'name':x['name'],'rc':rc,'error':err,'result':result,'expected':x['expected'],'match':err is None and result==x['expected'],'paid':paid,'event_records':count,'seconds':time.monotonic()-t,'doc_sha256':hashlib.sha256(b).hexdigest(),'stdout_sha256':hashlib.sha256(stdout).hexdigest(),'stdout_bytes':len(stdout),'stderr':stderr.decode(errors='replace')[:500]})
    if x['name']=='historic' and err is None:
      # Save compact exact genuine return raw stream for gallery (<cap); gzip in own scratch later.
      import gzip
      with gzip.open(P/(x['kind']+'-native.jsonl.gz'),'wb',compresslevel=6) as f:f.write(stdout)
elif mode=='graphs':
 for x in rs:
    if x['name']=='historic':
     (P/(x['kind']+'-E3.json')).write_text(json.dumps(program(x['kind']),separators=(',',':'))+'\n')
     (P/(x['kind']+'-START.json')).write_bytes(wire(start(x['kind'],x['input'],'historic'))+b'\n')
else:raise ValueError(mode)
