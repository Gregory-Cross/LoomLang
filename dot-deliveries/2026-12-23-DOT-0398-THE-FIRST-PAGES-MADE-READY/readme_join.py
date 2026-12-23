from pathlib import Path
import re,hashlib,subprocess
P=Path(__file__).parent;Q=P.parent;D=Q/'inputs';A=next((D/'cloud-deliveries').glob('*pages-for-newcomers'));B=next((D/'cloud-deliveries').glob('*pages-and-proofs-review'))/'part-one'
def blob(b):return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def section(f):return next(s for s in re.split(r'(?=^diff --git )',f.read_text(),flags=re.M) if s.startswith('diff --git a/README.md b/README.md\n'))
f=P/'peer-stage/README.md';f.write_bytes((D/'README.md').read_bytes())
for patch in (A/'newcomers.patch',B/'corrections.patch'):
 s=section(patch);m=re.search(r'^index ([0-9a-f]+)\.\.([0-9a-f]+)',s,re.M);assert blob(f.read_bytes()).startswith(m[1])
 r=subprocess.run(['patch','-p1','--fuzz=0','--batch','--forward'],cwd=f.parent,input=s.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert r.returncode==0,r.stderr
 assert blob(f.read_bytes()).startswith(m[2]);print('README exact pre/post',m[1],m[2],blob(f.read_bytes()),hashlib.sha256(f.read_bytes()).hexdigest())
