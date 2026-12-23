import os,time,sys,subprocess,hashlib,json,pathlib,resource
from programs import start,panel,OPS
from checker import *
Q=pathlib.Path(__file__).resolve().parent.parent
D=Q/'delivery';src=Q/'source';ev=Q/'native-build/evaluator'
# Shared lock deliberately acquired per bounded batch by shell.
resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
def wire(d):return json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def run(d,e,mode='ref'):
 raw=wire(d);now=time.monotonic()
 try:
  p=subprocess.run([str(ev),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=15)
  out=p.stdout;st={'exit':p.returncode,'stderr':p.stderr.decode(errors='replace')[:500],'seconds':time.monotonic()-now,'bytes':len(out),'lines':out.count(b'\n'),'sha256':sha(out),'input_sha256':sha(raw)}
  if p.returncode==0:
   try:st.update(check_records(d,out,e))
   except Exception as ex:st.update(ok=False,error=repr(ex))
  return st,out
 except subprocess.TimeoutExpired as ex:return dict(ok=False,why='timeout',seconds=time.monotonic()-now,input_sha256=sha(raw)),b''
def native(doc,out):
 # Path setup happens only for the native panel.
 os.environ.update(LOOM_TREE=str(src),LOOM_WORK=str(Q/'native-objects'),LOOM_EVALUATOR=str(ev))
 sys.path.insert(0,str(Q/'tools'));import both
 (Q/'native-objects').mkdir(exist_ok=True)
 now=time.monotonic()
 try:
  image=both.image(doc,'production');built=time.monotonic()-now
  code,nout,err,live=both.compiled(image,doc,'ordinary',timeout=15)
  closed=bool(live and live['evidence']=='ok' and live['blocks_allocated']==live['blocks_freed'] and live['final_acquired']==live['final_released'])
  st=dict(native_exit=code,native_stderr=err[:500],native_bytes=len(nout),native_sha256=sha(nout),native_lines=nout.count(b'\n'),build_seconds=built,native_seconds=time.monotonic()-now-built,live_closed=closed,equal=(code==0 and closed and nout==out))
  # Image compiled by peer helper; delete only own ephemeral image directory once measured.
  # Keep generated source hash, image digest.
  st['image_sha256']=sha(image.read_bytes());p=image.parent/'program.c';st['program_sha256']=sha(p.read_bytes())
  # retain up to sixteen exact image keys for repeat program/offer shapes
  copies=sorted((Q/'native-objects/images').iterdir(),key=lambda x:x.stat().st_mtime)
  for old in copies[:-16]:
   if old!=image.parent and (old/'program.c').exists() and (old/'image').exists():
    (old/'program.c').unlink();(old/'image').unlink();old.rmdir()
  return st
 except Exception as ex:return dict(native_error=repr(ex),equal=False)
def main():
 cases=list(panel());arm=sys.argv[1];lo=int(sys.argv[2]);hi=int(sys.argv[3])
 for i,(label,a,b) in enumerate(cases[lo:hi],lo):
  d=start('rows',a,b,label=label);e=tup(*expected(a,b,'rows'));st,out=run(d,e)
  if arm=='native' and st.get('ok'):st.update(native(d,out))
  print(json.dumps(dict(index=i,label=label,a=a,b=b,arm=arm,**st),ensure_ascii=False),flush=True)
if __name__=='__main__':main()
