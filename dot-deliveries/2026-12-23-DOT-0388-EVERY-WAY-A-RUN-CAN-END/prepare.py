from pathlib import Path
import re,hashlib,shutil,subprocess
P=Path(__file__).parent;Q=P.parent;C=Q/'inputs/cloud-deliveries';A=next(C.glob('*pages-for-newcomers'));B=next(C.glob('*pages-and-proofs-review'))
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
def sections(p):
 raw=p.read_text();return {m.group(1):s for s in re.split(r'(?=^diff --git )',raw,flags=re.M) if (m:=re.match(r'diff --git a/(\S+) b/\S+',s))}
orig=sections(A/'newcomers.patch');corr=sections(B/'part-one/corrections.patch')
before=P/'before';after=P/'corrected'
for path in ['README.md',*[f'docs/start/{x}' for x in ('MESSAGES.md','RECORD.md','RUN.md','SHEET.md','WRITE.md','first.json','no-solution.json','read_record.py','times.json')]]:
 raw=(A/'pages'/path).read_bytes(); f=before/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
 # match blob after original patch, if available
 want=re.search(r'^index [0-9a-f]+\.\.([0-9a-f]+)',orig[path],re.M)[1]
 if not blob(raw).startswith(want):print('MISMATCH do not apply',path,want,blob(raw));continue
 print('bound original',path,sha(raw),blob(raw))
helper='reference/ocaml/linux-quickstart.py';s=orig[helper]
assert '@@ -0,0 +1,81 @@' in s
body=''.join(l[1:] for l in s.splitlines(keepends=True) if l.startswith('+') and not l.startswith('+++'))
f=before/helper;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(body)
assert len(body.splitlines())==81 and blob(f.read_bytes()).startswith('2f6bb8d');print('reconstructed complete new-file hunk',helper,sha(f.read_bytes()),blob(f.read_bytes()))
shutil.copytree(before,after)
for path,s in corr.items():
 f=after/path
 if not f.is_file():print('NOT RUN unbound preimage',path);continue
 b=f.read_bytes();m=re.search(r'^index ([0-9a-f]+)\.\.([0-9a-f]+)',s,re.M)
 if not blob(b).startswith(m[1]):print('NOT RUN preimage mismatch',path,m[1],blob(b));continue
 r=subprocess.run(['patch','-p1','--fuzz=0','--batch','--forward'],cwd=after,input=s.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert r.returncode==0,r.stderr
 assert blob(f.read_bytes()).startswith(m[2]);print('corrected',path,sha(f.read_bytes()),blob(f.read_bytes()),r.stdout.decode().strip())
