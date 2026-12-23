"""PROPOSED runner, NOT RUN. Requires separately owner-approved source manifest,
actual current compiler/evaluator command audit, and separately frozen panel.
No implicit repo discovery. The same helper runs canonical, mutant and benign C.
Expected staging follows sealed 0302 compiler/replay.sh; do not rely on this
old recipe if base compiler flags/runtime protocol changed."""
import argparse,hashlib,json,os,pathlib,resource,subprocess,time,threading,signal
Q=pathlib.Path(__file__).resolve().parent.parent
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(root,manifest):
 m=json.loads(manifest.read_text());assert m['commit']=='93fdc265e41a1e910689d3c11165d84f41b45463'
 # Manifest produced only after owner approves, and exact dependency audit.
 assert m['authority']=='owner-approved-pinned-inputs'
 paths=set()
 for f in m['files']:
  p=pathlib.PurePosixPath(f['path']);assert not p.is_absolute() and '..' not in p.parts
  assert not any(x.lower() in ('withheld','answers') or x.lower().startswith('ebp2-') for x in p.parts)
  target=root/p; assert target.is_file() and not target.is_symlink()
  b=target.read_bytes();assert len(b)==f['bytes'] and sha(b)==f['sha256']
  paths.add(str(p))
 return paths
def invoke(argv,cwd,timeout=30,input_path=None,ready=False):
 t=time.monotonic()
 env={'LC_ALL':'C.UTF-8','PATH':'/usr/bin:/bin','PYTHONDONTWRITEBYTECODE':'1'}
 rf,wf=None,None
 if ready:
  rf,wf=os.pipe();os.set_blocking(rf,False);env['LOOM_M1_READY']=str(wf)
 inp=input_path.open('rb') if input_path else None
 result={}
 def drain(stream,name):
  h=hashlib.sha256();n=lines=0;last=b'';head=b''
  try:
   while b:=stream.read(1<<16):
    h.update(b);n+=len(b);lines+=b.count(b'\n');last=b[-1:];head=(head+b)[:240]
   result[name]={'sha256':h.hexdigest(),'bytes':n,'LFs':lines,'ends_LF':last==b'\n','head':head.decode('utf-8','replace'),'complete':True}
  except OSError as ex:
   result[name]={'complete':False,'error':str(ex)}
  finally:stream.close()
 try:
  p=subprocess.Popen(argv,cwd=cwd,env=env,stdin=inp or subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(wf,) if wf is not None else (),start_new_session=True)
  if wf is not None:os.close(wf);wf=None
  threads=[threading.Thread(target=drain,args=(p.stdout,'stdout'),daemon=True),threading.Thread(target=drain,args=(p.stderr,'stderr'),daemon=True)]
  for th in threads:th.start()
  status='completed'
  while True:
   got,st,usage=os.wait4(p.pid,os.WNOHANG)
   if got:break
   if time.monotonic()-t>=timeout:
    status='TIMEOUT'
    try:os.killpg(p.pid,signal.SIGKILL)
    except ProcessLookupError:pass
    got,st,usage=os.wait4(p.pid,0);break
   time.sleep(.005)
  p.returncode=rc=os.waitstatus_to_exitcode(st)
  for th in threads:th.join(timeout=1)
  if any(th.is_alive() for th in threads):status='INCOMPLETE_OUTPUT_PIPE'
  try:marker=os.read(rf,2) if rf is not None else None
  except BlockingIOError:marker=b''
  return {'status':status,'exit':rc,'seconds':time.monotonic()-t,'peak_rss_kib':usage.ru_maxrss,'cpu_user_s':usage.ru_utime,'cpu_sys_s':usage.ru_stime,**result,'ready':marker==b'R' if marker is not None else None}
 finally:
  if inp:inp.close()
  if rf is not None:os.close(rf)
  if wf is not None:os.close(wf)
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('--approved-source-dir',type=pathlib.Path,required=True)
 ap.add_argument('--approved-manifest',type=pathlib.Path,required=True)
 ap.add_argument('--separate-freeze',type=pathlib.Path,required=True)
 ap.add_argument('--command-plan',type=pathlib.Path,required=True,help='derived from current reviewed repository tools; argv only, no shell')
 ap.add_argument('--execute',action='store_true')
 a=ap.parse_args();assert a.execute,'this prospective runner is inert by default'
 root=a.approved_source_dir.resolve();verify(root,a.approved_manifest)
 plan=json.loads(a.command_plan.read_text());assert sha(a.command_plan.read_bytes())==a.separate_freeze.read_text().strip()
 resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30))
 # No implicit commands: native plan must be produced and reviewed after owner approval.
 # Lock is external via flock loom-workshop-r5/build.lock.
 start=time.monotonic()
 for row in plan:
  if time.monotonic()-start>=480:
   print(json.dumps({'id':row['id'],'status':'NOT RUN aggregate deadline'}),flush=True);continue
  argv=row['argv'];assert isinstance(argv,list) and all(isinstance(x,str) for x in argv)
  cwd=(Q/row['cwd']).resolve();assert Q in cwd.parents
  inp=(Q/row['stdin']).resolve() if row.get('stdin') else None
  assert inp is None or Q in inp.parents
  print(json.dumps({'id':row['id'],**invoke(argv,cwd,timeout=min(row.get('timeout',30),60),input_path=inp,ready=row.get('ready',False))}),flush=True)
if __name__=='__main__':main()
