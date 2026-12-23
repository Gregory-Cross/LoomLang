import json,sys,pathlib,subprocess,resource,fcntl,time,hashlib,tempfile,re
q=pathlib.Path(sys.argv[1]); d=q/'delivery'; exe=pathlib.Path(sys.argv[2]); lock=pathlib.Path(sys.argv[3])
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
def cap():
 resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3));resource.setrlimit(resource.RLIMIT_FSIZE,(8_000_000,8_000_000))
items=json.loads((d/'starts.json').read_text())
for group in range(10):
 with open(lock,'r') as lf:
  fcntl.flock(lf,fcntl.LOCK_EX)
  for meta in [x for x in items if x['group']==group and x['mutation'] in ('healthy','visit-zero','selection-typo','visit-two')]:
   data=(d/'starts'/meta['file']).read_bytes()
   with tempfile.TemporaryFile() as stdout,tempfile.TemporaryFile() as stderr:
    t=time.monotonic()
    try:
     r=subprocess.run([str(exe),f'E3/newcomer-{group:02d}','linked-exact','program-stdin',str(len(data))],input=data,stdout=stdout,stderr=stderr,preexec_fn=cap,timeout=5)
     rc=r.returncode
    except subprocess.TimeoutExpired:rc='TIMEOUT'
    t=time.monotonic()-t;stdout.seek(0);stderr.seek(0);out=stdout.read();err=stderr.read()
   last=None
   if out:
    try:last=json.loads(out.splitlines()[-1])
    except ValueError:pass
   p=(last or {}).get('projection',{})
   # Retain exact stderr; full success bytes hash, line count and last line.
   row=dict(meta,exit=rc,wall_s=round(t,6),stdout_sha256=hashlib.sha256(out).hexdigest(),stdout_bytes=len(out),stdout_lines=len(out.splitlines()),stderr=err.decode('utf-8','backslashreplace'),last=last,classification='return' if rc==0 and 'result' in p else 'semantic-stop' if rc==0 and 'stop' in p else 'pre-entry-report' if rc==0 and last else 'tool-error' if rc==2 else 'timeout' if rc=='TIMEOUT' else 'other')
   print(json.dumps(row,ensure_ascii=False),flush=True)
  fcntl.flock(lf,fcntl.LOCK_UN)
