"""Run native Linux child from exact compiler bundle. Separate readiness/live pipes."""
import pathlib,os,sys,subprocess,tempfile,json,hashlib,time,resource
def sha(b):return hashlib.sha256(b).hexdigest()
def run(cmd,**kw):return subprocess.run(cmd,timeout=40,check=True,**kw)
def modules(tree):
 sys.path.insert(0,str(tree/'compiler/m2/machine'))
 import a1_bundle,a1_emit
 return a1_bundle,a1_emit
def build_bundle(au,raw,folder,shim,edition,plant=None,changed=None):
 bundle,meta=au.bundle(raw,'production',plant,0)
 folder.mkdir(exist_ok=True,parents=True)
 # runtime compiled once per exact body bytes, never silently reuse with a changed header
 files={k:v for k,v in bundle.items() if k!='program.c'}
 if changed:
  k,a,b=changed;assert files[k].count(a)==1,(k,a);files[k]=files[k].replace(a,b)
 h=sha(b''.join(k.encode()+b'\0'+v for k,v in sorted(files.items()))+b''.join(p.read_bytes() for p in sorted(shim.glob('*.h'))))
 cache=folder/('runtime-'+h[:20]);cache.mkdir(exist_ok=True)
 manifest=cache/'hash.txt'
 if not manifest.exists():
  for k,v in files.items():(cache/k).write_bytes(v)
  for p in sorted(cache.glob('*.c')):
   run(['gcc','-std=gnu11','-O1','-I',str(shim),'-I',str(cache),'-c',str(p),'-o',str(p.with_suffix('.o'))],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
  manifest.write_text(h)
 else:assert manifest.read_text()==h
 text_sha=sha(bundle['program.c']);exe=folder/('image-'+h[:16]+'-'+text_sha[:16]);p=folder/'program.c';p.write_bytes(bundle['program.c'])
 if not exe.exists():run(['gcc','-std=gnu11','-O0','-I',str(shim),'-I',str(cache),str(p),*[str(x) for x in sorted(cache.glob('*.o'))],'-o',str(exe)],stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
 return exe,text_sha
def native(exe,offer):
 rr,rw=os.pipe();lr,lw=os.pipe()
 env=dict(LOOM_M1_READY=str(rw),LOOM_M2_LIVE=str(lw),LOOM_M2_CHALLENGE='0123456789abcdef0123456789abcdef')
 try:
  with tempfile.TemporaryFile() as of,tempfile.TemporaryFile() as er:
   p=subprocess.Popen([str(exe)],stdin=subprocess.PIPE,stdout=of,stderr=er,env=env,pass_fds=(rw,lw),preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)));os.close(rw);os.close(lw);rw=lw=-1
   try:p.communicate(offer if offer.endswith(b'\n') else offer+b'\n',timeout=15)
   except subprocess.TimeoutExpired:p.kill();p.communicate();raise
   of.seek(0);data=of.read(8_000_001);er.seek(0);err=er.read(1000);ready=os.read(rr,8);live=os.read(lr,65536)
  return p.returncode,data,err,ready,live
 finally:
  for fd in (rr,rw,lr,lw):
   if fd>=0:os.close(fd)
def reference(exe,raw,d,obs):
 k=d['batch']+'/'+d['start']
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as e:
  p=subprocess.run([str(exe),k,obs,'program-stdin',str(len(raw))],input=raw,stdout=f,stderr=e,timeout=15,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000)));f.seek(0);e.seek(0);return p.returncode,f.read(8_000_001),e.read(1000)
