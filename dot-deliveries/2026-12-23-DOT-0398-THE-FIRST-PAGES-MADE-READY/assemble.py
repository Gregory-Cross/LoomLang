from pathlib import Path
import re,hashlib,subprocess,shutil,json
P=Path(__file__).parent;Q=P.parent;D=Q/'inputs';C=D/'cloud-deliveries';A=next(C.glob('*pages-for-newcomers'));B=next(C.glob('*pages-and-proofs-review'))/'part-one';R=next((D/'dot-deliveries').glob('*0388*'))
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def sections(p):return {m[1]:s for s in re.split(r'(?=^diff --git )',p.read_text(),flags=re.M) if (m:=re.match(r'diff --git a/(\S+) b/\S+',s))}
def patch(path,s,root,expect=None):
 r=subprocess.run(['patch','-p1','--fuzz=0','--batch','--forward'],cwd=root,input=s.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 assert r.returncode==0,(path,r.stdout,r.stderr)
 b=(root/path).read_bytes()
 if expect:assert blob(b).startswith(expect),(path,expect,blob(b))
 print('PATCH',path,sha(b),blob(b),r.stdout.decode().strip())
old=sections(A/'newcomers.patch');fix=sections(B/'corrections.patch');tree=set((P/'base-tree-paths.txt').read_text().splitlines())
I=P/'peer-stage';I.mkdir(exist_ok=True)
for path,s in old.items():
 m=re.search(r'^index ([0-9a-f]+)\.\.([0-9a-f]+)',s,re.M);assert m
 if 'new file mode' not in s:
  if path=='README.md':
   b=(D/path).read_bytes();print('NOT APPLY README current base',blob(b),'expected',m[1],'will rework')
  else:print('NOT APPLY unbound existing file preimage',path,m[1],'present at base',path in tree)
  continue
 assert path not in tree,(path,'unexpected base file')
 raw=''.join(l[1:] for l in s.splitlines(keepends=True) if l.startswith('+') and not l.startswith('+++')).encode()
 assert blob(raw).startswith(m[2]),(path,m[2],blob(raw))
 page=A/'pages'/path
 if page.exists():assert raw==page.read_bytes(),path
 f=I/path;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(raw)
 print('NEW',path,sha(raw),blob(raw),'absent at base')
for path,s in fix.items():
 f=I/path
 if not f.exists():print('NOT APPLY correction preimage unavailable',path);continue
 m=re.search(r'^index ([0-9a-f]+)\.\.([0-9a-f]+)',s,re.M);assert blob(f.read_bytes()).startswith(m[1])
 patch(path,s,I,m[2])
patch('docs/start/RECORD.md',(A/'after-names.patch').read_text(),I)
# 0388 amendments were generated against corrected peers, RECORD hunk context still exact after after-names.
s=(R/'page-amendments.patch').read_text()
for h in re.split(r'(?=^--- a/)',s,flags=re.M):
 m=re.match(r'--- a/(\S+)\n',h)
 if not m:continue
 path=m[1]
 # For page other than RECORD preimage must be bound 0388 corrected exact; RECORD expected one identity hunk already applied.
 if path!='docs/start/RECORD.md':assert (I/path).read_bytes()==(R/'corrected'/path).read_bytes(),path
 patch(path,h,I)
# Carry forward ending page and two exact referenced sample starts; validate absent names.
for p,q in [(R/'ENDINGS.md','docs/start/ENDINGS.md'),(R/'starts/021-unmatched.json','docs/start/unmatched.json'),(R/'starts/037-host-sum-commit.json','docs/start/interrupted.json')]:
 assert q not in tree;f=I/q;shutil.copyfile(p,f);print('0388 ADD',q,sha(f.read_bytes()))
