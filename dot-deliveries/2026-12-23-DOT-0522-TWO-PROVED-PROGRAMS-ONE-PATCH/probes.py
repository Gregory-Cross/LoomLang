from pathlib import Path
import os,subprocess,json,hashlib,sys
root=Path.cwd();q=root/'q0522';src=q/'work/refactored/reference/lean/E3';tool=root/'q0327/toolchain/lean-4.34.0-linux/bin';env={**os.environ,'LEAN_PATH':str(q/'work/olean'),'LEAN_NUM_THREADS':'1','PATH':str(tool)+':'+os.environ['PATH']}
def run():
 return subprocess.run(['flock',str(root/'loom-workshop-r5/build.lock'),'bash','-c','ulimit -v 8388608; exec timeout 120 "$@"','--',str(tool/'lean'),'-j1','-s131072','checks/Audit.lean'],cwd=src,env=env,capture_output=True,text=True)
for d,definition,site,i,oldv,newv,want in [
 ('09-shortest-walk','walk','s035',1,'add','sub','full shelf program mismatch'),
 ('10-pell-least-solution','loop','s11',1,'one','two',"shelf's program 10 is another resolved program")]:
 p=src.parents[2]/'examples'/d/'program.json';raw=p.read_bytes();j=json.loads(raw)
 actual=j['program']['definitions'][definition]['sites'][site]
 assert actual[i]==oldv,actual
 actual[i]=newv
 try:
  p.write_text(json.dumps(j,separators=(',',':')))
  z=run();msg=z.stdout+z.stderr; print(d,'plant exit',z.returncode,'expected specific fault',want in msg,flush=True); assert z.returncode==1 and want in msg
 finally:p.write_bytes(raw)
 assert p.read_bytes()==raw
 print('restored',hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
