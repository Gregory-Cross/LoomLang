"""One ordinary reference purchase per frozen mathematical fixture. Retain only public summary plus aggregate charges and digest."""
import hashlib,json,sys,subprocess,resource,time,threading,os
from pathlib import Path
H=Path(__file__).parent
exe=Path(sys.argv[1]);D=Path(sys.argv[2]); out=Path(sys.argv[3]); names=sys.argv[4:]
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='72af4fbb6f2ed4f521e5a60a287808e2afaed76c025f78dae0e595f4613c1bd8'
STREAM_MIB=int(os.environ.get('STREAM_MIB','256')); TIME_S=int(os.environ.get('TIME_S','30'))
fixtures=json.loads(Path(os.environ.get('FORECAST_PATH',str(H/'FORECAST.json'))).read_text())
def cap():resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def run(r):
 b=(D/(r['name']+'.json')).read_bytes();key='sos662/'+r['name'];start=time.monotonic()
 p=subprocess.Popen([str(exe),key,'ordinary','program-stdin',str(len(b))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,preexec_fn=cap)
 def write():
  try:p.stdin.write(b);p.stdin.close()
  except BrokenPipeError:pass
 th=threading.Thread(target=write);th.start()
 flags=[]; total=0; h=hashlib.sha256();paid=[0,0];projection=None;rows=0;done=False
 def kill(msg):
  if not done:
   flags.append(msg)
   try:p.kill()
   except ProcessLookupError:pass
 timer=threading.Timer(TIME_S,kill,args=(f'time{TIME_S}s',));timer.start()
 try:
  for line in p.stdout:
   total+=len(line);h.update(line);rows+=1
   if total>STREAM_MIB*1024*1024:kill(f'stream{STREAM_MIB}MiB');break
   x=json.loads(line);k=x['kind']
   if k=='private-event':
    d=x['event_debit'];paid[0]+=d[0];paid[1]+=d[1]
   if k=='public-projection':projection=x['projection']
 finally:
  if flags:p.kill()
  err=p.stderr.read(1024*1024);exit=p.wait();done=True;timer.cancel();th.join()
 result=projection.get('result') if projection else None
 return {'name':r['name'],'expected':r['expect'],'result':result,'stop':projection and projection.get('stop'),'exit':exit,'caps':flags,'stream_cap_mib':STREAM_MIB,'time_cap_s':TIME_S,'paid':paid,'rows':rows,'bytes':total,'stream_sha256':h.hexdigest(),'start_sha256':hashlib.sha256(b).hexdigest(),'seconds':round(time.monotonic()-start,3),'stderr_bytes':len(err),'stderr_sha256':hashlib.sha256(err).hexdigest()}
with out.open('a') as f:
 for r in fixtures:
  if names and r['name'] not in names:continue
  a=run(r);line=json.dumps(a,separators=(',',':'));print(line,flush=True);f.write(line+'\n');f.flush()
