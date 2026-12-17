"""Independent CLI tests for row cap, archive validation, and no-annotation boundary."""
from pathlib import Path
import argparse, json, resource, shutil, subprocess, sys, tempfile
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('tools',type=Path);p.add_argument('fresh',type=Path);a=p.parse_args()
r=a.fresh.resolve()/'check'; gate=a.tools.resolve()
resource.setrlimit(resource.RLIMIT_AS,(1024<<20,1024<<20))
out={}
with tempfile.TemporaryDirectory(prefix='review-r1-') as t:
 d=Path(t)
 for pr in ('regular','probe'):
  to=d/'typed'/pr;to.mkdir(parents=True)
  for f in (r/'typed'/pr).iterdir():
   if f.suffix in ('.ml','.mli'):shutil.copyfile(f,to/f.name)
 assert not any(f.suffix in ('.cmt','.cmti') for f in (d/'typed').rglob('*'))
 def test(name,g,s):
  q=subprocess.run([sys.executable,'-B',str(g/'stage5.py'),'check',str(r/'root'),str(d/'typed'),str(s)],capture_output=True,timeout=30,check=False)
  x={'exit':q.returncode,'stdout':q.stdout.decode(),'stderr':q.stderr.decode()}
  if q.stderr:x['diagnostic']=json.loads(q.stderr)
  out[name]=x;return x
 x=test('exact_without_annotations',gate,r/'scans')
 assert x['exit']==0 and x['stderr']==''
 clean=(r/'scans/regular.tsv').read_bytes()
 scans=d/'scans';scans.mkdir()
 shutil.copyfile(r/'scans/probe.tsv',scans/'probe.tsv')
 for count,reason in ((250000,'inventory drift'),(250001,'invalid inventory: CAPPED tree inventory')):
  (scans/'regular.tsv').write_bytes(clean+b'M\n'*(count-clean.count(b'\n')))
  x=test(f'rows_{count}',gate,scans)
  assert x['exit']==1 and not x['stdout'] and len(x['stderr'].splitlines())==1
  diag=x['diagnostic'];assert diag['reason']==reason
  assert (diag['profile'],diag['file'],diag['line'],diag['column'],diag['expected'],diag['found'])==('regular','regular.tsv',clean.count(b'\n')+1,1,None,'M\n')
 g=d/'gate';g.mkdir()
 for name in ('stage5.py','scan2.ml','controls2.ml','edition5.json','baseline5.txt'):
  shutil.copyfile(gate/name,g/name)
 f=g/'baseline5.txt'
 b=f.read_bytes(); i=b.index(b'\n')+1
 f.write_bytes(b[:i]+b'!'+b[i+1:])
 x=test('corrupt_archive_record_before_decode',g,r/'scans'); diag=x['diagnostic']
 assert x['exit']==1 and not x['stdout'] and diag['file']=='baseline5.txt'
 assert (diag['line'],diag['column'],diag['reason'])==(2,1,'baseline row SHA-256')
print(json.dumps(out,indent=2))
