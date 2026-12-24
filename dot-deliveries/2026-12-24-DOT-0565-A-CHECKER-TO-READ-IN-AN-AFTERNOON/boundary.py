"""R1 controls: foreign texts, independent reader counterexample, prior nonbody scope."""
import json,pathlib,sys,subprocess,tempfile,time,hashlib
q=pathlib.Path(sys.argv[1]);out=q/'delivery';sys.path.insert(0,str(out));import checker
d=json.loads((q/'reader1/start.json').read_bytes());b=(q/'reader1/control.c').read_bytes();w=(q/'reader1/wrong.c').read_bytes()
for name,t in [('control',b),('wrong binder',w),('include split',b.replace(b'#include',b'#\ninclude',1)),('define split',b'#define\nLOOM_A1 1\n'+b),('define good',b'#define LOOM_A1 1\n'+b),('comment',b'/* comment */\n'+b)]:
 for o in ['ordinary','linked-exact']:
  ok,r=checker.examine(t,d,o);print(name,o,ok,hashlib.sha256(r).hexdigest() if ok else r.decode())
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);s=p/'start.json';s.write_text(json.dumps(d));c=p/'test.c'
 for name,z in [('empty',b''),('truncated',b[:len(b)//2]),('foreign letters',b'\xc3\xa9'),('unknown form',b'int main(void){return 0;}'),('50MB',None)]:
  if z is None:
   with open(c,'wb') as f:f.seek(49_999_999);f.write(b'X')
  else:c.write_bytes(z)
  t=time.monotonic();r=subprocess.run([sys.executable,'-B',str(out/'checker.py'),str(c),str(s)],capture_output=True,timeout=20)
  print(name,c.stat().st_size,'exit',r.returncode,'stderr bytes',len(r.stderr),'seconds',round(time.monotonic()-t,6),r.stdout.decode().strip())
