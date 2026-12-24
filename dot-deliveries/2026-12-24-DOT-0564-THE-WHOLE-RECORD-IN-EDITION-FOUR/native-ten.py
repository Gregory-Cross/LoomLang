"""Native replay independent ten-source panel and actual cross-tail program."""
import sys,pathlib,json,tempfile,subprocess,hashlib
q=pathlib.Path(sys.argv[1]);sys.path[:0]=[str(q/'delivery/code'),str(q/'tree/compiler/m2/machine')]
from panel import pred,compare,h
from fresh import child
import a1_bundle,a1_emit
name=sys.argv[2];p=q/'panel'/name;raw=p.with_suffix('.json').read_bytes();d,c,records,n=pred(raw)
src,meta=a1_bundle.bundle(raw,'production',None,0)
assert a1_emit.emit(raw,'production')[0]==c==p.with_suffix('.c').read_bytes()
with tempfile.TemporaryDirectory(dir=q) as z:
 t=pathlib.Path(z)
 for p,b in src.items():(t/p).write_bytes(b)
 cc=subprocess.run(['gcc','-std=c11','-O0','-fno-inline','-fno-lto','-Wall','-Wextra','-Werror','-isystem',str(q/'tree/compiler/m2/editions/E3/tests/linux'),*map(str,t.glob('*.c')),'-o',str(t/'image')],capture_output=True,timeout=45)
 if cc.returncode:print(json.dumps(dict(name=name,status='compile-failed',error=cc.stderr.decode()[-300:].replace(str(q),'q0564'))));sys.exit(0)
 for obs,r in records.items():
  wire=a1_emit.prepare(raw,obs)[1];code,got,closed,err=child(t/'image',wire);why,line=compare(r,got)
  print(json.dumps(dict(name=name,observer=obs,start=h(raw),text=h(c),binary=h((t/'image').read_bytes()),pred=h(r),native=h(got),bytes=len(got),status=why,first=line,exit=code,closed=closed,stderr_bytes=err)))
