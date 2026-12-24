"""Apply only reference/ocaml sections of explicitly sealed patches to sealed preimages.
Verify full old/new Git blob identity of each modified path before/after application."""
from pathlib import Path
import hashlib,json,re,shutil,subprocess
root=Path('q0535/inputs/cloud-deliveries')
work=Path('q0535/work').resolve();stage=work/'ref-stage-2'
stage.mkdir()
files=json.load(open('q0535/public-inputs.json'))['files']
for e in files:
 if e['commit']=='875e89adacfd5bb1d9f25c46ac66f5e5d81348d2' and e['path'].startswith('reference/ocaml/'):
  src=Path('q0535/inputs')/e['path']; p=stage/e['path'];p.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,p)
p1=root/'2026-12-23-edition-four-final'/'patches';p2=root/'2026-12-23-division-price'/'patches'
patches=sorted(p1.glob('*.patch'),key=lambda x:int(x.name.split('-')[0]))+[p2/'1-division.patch',p2/'2-after-1.patch']
def blob(p):
 b=p.read_bytes();return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
for i,p in enumerate(patches):
 data=[]; binds=[]
 for part in p.read_bytes().split(b'diff --git ')[1:]:
  header=part.splitlines()[0].decode()
  if not header.startswith('a/reference/ocaml/'):continue
  path=header.split(' b/')[1]; lines=part.splitlines(); index=next(x for x in lines if x.startswith(b'index ')).decode().split()[1].split('..')
  assert len(index[0])==len(index[1])==40 or path.endswith('PROGRAM-INPUT.md')
  f=stage/path
  if index[0]!='0'*40:assert f.exists() and blob(f).startswith(index[0]),('preimage mismatch',p.name,path,index[0],blob(f) if f.exists() else 'missing')
  else: assert not f.exists()
  data.append(b'diff --git '+part);binds.append((f,path,index))
 if not data: continue
 restricted=work/f'ref-{i}.patch';restricted.write_bytes(b''.join(data))
 subprocess.run(['git','apply','--check',str(restricted)],cwd=stage,check=True)
 subprocess.run(['git','apply',str(restricted)],cwd=stage,check=True)
 for f,path,index in binds:
  assert f.exists() and blob(f).startswith(index[1]),('postimage mismatch',p.name,path,index[1],blob(f) if f.exists() else 'missing')
  print(p.name,path,index[0],index[1],hashlib.sha256(f.read_bytes()).hexdigest())
 if p.name=='9-decisions-and-set.patch':
  print('prior 0521 pre-retariff source program SHA',hashlib.sha256((stage/'reference/ocaml/src/program.ml').read_bytes()).hexdigest())
