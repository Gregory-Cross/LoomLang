import sys,pathlib,json,copy,fcntl,tempfile,subprocess,time,resource,os
import gallery
from bind_gallery import verify_receipt
P=pathlib.Path(__file__).resolve().parent;ev=pathlib.Path(sys.argv[1]).resolve(); lock=pathlib.Path(sys.argv[2]).resolve()
d=gallery.load((P/'examples/01-prime.json').read_bytes())
fail=0
for w,c in [(i,15) for i in range(189)]+[(189,i) for i in range(15)]:
 r=gallery.run('prime',d,ev,lock,w=w,c=c)
 ok=r['status']=='UNKNOWN' and r.get('message')=='run stopped or failed' and 'price' in r
 fail+=not ok
 print(json.dumps(dict(w=w,c=c,match=ok,**r)),flush=True)
# Local-only stale receipt, protected destination and benign replacement tests.
with tempfile.TemporaryDirectory() as t:
 T=pathlib.Path(t);orig=T/'original';orig.write_bytes(ev.read_bytes());orig.chmod(0o700)
 target=T/'exists';target.write_bytes(b'preserve')
 r=gallery.run('prime',d,orig,lock,start=target)
 ok=r['status']=='UNKNOWN' and target.read_bytes()==b'preserve';fail+=not ok;print(json.dumps(dict(control='existing destination',match=ok,**r)))
 # Candidate replacement while gallery waits: private binary only, append byte, no executable forgery.
 # Wait for an exclusive marker by precreating a start file, which only follows pre-hash.
 gate=T/'gate.lock';start=T/'start.json'
 with gate.open('a') as l:
  fcntl.flock(l,fcntl.LOCK_EX)
  p=subprocess.Popen([sys.executable,'-B',str(P/'gallery.py'),'prime',str(P/'examples/01-prime.json'),'--evaluator',str(orig),'--lock',str(gate),'--start',str(start)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  deadline=time.monotonic()+3
  while not start.exists() and time.monotonic()<deadline:time.sleep(.005)
  seen=start.exists()
  if seen:
   with orig.open('ab') as f:f.write(b'\x00')
  fcntl.flock(l,fcntl.LOCK_UN)
  out,err=p.communicate(timeout=8)
  r=json.loads(out.splitlines()[0]);ok=seen and p.returncode==1 and r['status']=='UNKNOWN' and 'changed while waiting' in r['message'];fail+=not ok;print(json.dumps(dict(control='replacement under waiting',match=ok,**r)))
 # Malformed/stale local receipt rejected. Do not construct fabricated valid receipts.
 b=gallery.load((P/'HISTORICAL-BINDING.json').read_bytes());b['matched']=52;bad=T/'bad.json';bad.write_bytes(gallery.raw(b))
 try:verify_receipt(bad,ev)
 except ValueError:ok=True
 else:ok=False
 fail+=not ok;print(json.dumps(dict(control='partial binding',match=ok)))
 try:verify_receipt(P/'HISTORICAL-BINDING.json',orig)
 except ValueError:ok=True
 else:ok=False
 fail+=not ok;print(json.dumps(dict(control='changed binary',match=ok)))
sys.exit(bool(fail))
