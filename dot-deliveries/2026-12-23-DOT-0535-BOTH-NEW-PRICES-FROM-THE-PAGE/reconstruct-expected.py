"""After candidate freeze, reconstruct only bound expected files. No author script runs."""
from pathlib import Path
import subprocess,hashlib,shutil
root=Path('q0535/inputs/cloud-deliveries')
p1=root/'2026-12-23-edition-four-final'/'patches'
p2=root/'2026-12-23-division-price'/'patches'
work=Path('q0535/work').resolve()
stage=work/'expected-stage';stage.mkdir()
for i,p in enumerate([p1/'3-tests.patch',p1/'9-decisions-and-set.patch',p2/'1-division.patch',p2/'2-after-1.patch']):
 data=[]
 for part in p.read_bytes().split(b'diff --git ')[1:]:
  header=part.splitlines()[0]
  if header.endswith(b'/E4/tests/expected.tsv') or header.endswith(b'/E4/tests/records.jsonl.xz'):
   data.append(b'diff --git '+part)
 restricted=work/f'expected-{i}.patch';restricted.write_bytes(b''.join(data))
 subprocess.run(['git','apply','--check',str(restricted)],cwd=stage,check=True)
 subprocess.run(['git','apply',str(restricted)],cwd=stage,check=True)
 src=stage/'compiler/m2/editions/E4/tests'
 tag=['initial','old','sweep','new'][i]
 for f in ['expected.tsv','records.jsonl.xz']:
  b=(src/f).read_bytes(); (work/f'{tag}-{f}').write_bytes(b)
  print(tag,f,len(b),hashlib.sha256(b).hexdigest())
