from pathlib import Path
import json,difflib,hashlib,shutil,subprocess
q=Path('q0522'); W=q/'work'; out=q/'delivery'; b=W/'base'; a=W/'refactored'; r=W/'replay'; r.mkdir(exist_ok=True)
# 0504's five paths only, plus all source paths changed by final proposal; no extra input.
prefix='reference/lean/E3/'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
paths=[]
for f in (a/prefix).rglob('*'):
 if not f.is_file() or f.suffix not in ('.lean','.md','.py'):continue
 rel=f.relative_to(a);old=b/rel
 if not old.exists() or old.read_bytes()!=f.read_bytes():paths.append(rel)
# 0504 patch adds new Pell.lean and changes four paths, all present in list
for rel in paths:
 p=b/rel
 if p.exists():
  t=r/rel;t.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,t)
first=next((q/'inputs/dot-deliveries').glob('*0504*/PELL.patch'))
raw=first.read_bytes()
subprocess.run(['patch','--batch','--quiet','-p1'],cwd=r,input=raw,check=True)
for e in json.loads(next((q/'inputs/dot-deliveries').glob('*0504*/PATCH-FILES.json')).read_text()): assert sha(r/e['path'])==e['after_sha256'],e['path']
delta=[];manifest=[]
for rel in sorted(paths):
 p=r/rel; f=a/rel
 old=p.read_text() if p.exists() else ''; new=f.read_text()
 if old==new:continue
 delta += list(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='a/'+str(rel) if p.exists() else '/dev/null',tofile='b/'+str(rel)))
 manifest.append({'path':str(rel),'base_sha256':sha(b/rel) if (b/rel).exists() else None,'pre_sha256':sha(p) if p.exists() else None,'post_sha256':sha(f),'bytes':f.stat().st_size,'lines':len(new.splitlines())})
 # no excessive line count
 if f.suffix=='.lean':assert len(new.splitlines())<=1200,rel
data=''.join(delta).encode();(out/'0504-PELL.patch').write_bytes(raw)
parts=[];chunk=b''
for ln in data.splitlines(True):
 if len(chunk)+len(ln)>90000:
  assert chunk
  path=f'JOINED.patch.part{len(parts)+1:03}.txt';(out/path).write_bytes(chunk);parts.append({'path':path,'bytes':len(chunk),'sha256':hashlib.sha256(chunk).hexdigest()});chunk=b''
 chunk+=ln
if chunk:
 path=f'JOINED.patch.part{len(parts)+1:03}.txt';(out/path).write_bytes(chunk);parts.append({'path':path,'bytes':len(chunk),'sha256':hashlib.sha256(chunk).hexdigest()})
assert b''.join((out/e['path']).read_bytes() for e in parts)==data
subprocess.run(['patch','--batch','--quiet','-p1','--dry-run'],cwd=r,input=data,check=True)
subprocess.run(['patch','--batch','--quiet','-p1'],cwd=r,input=data,check=True)
for rel in paths:assert (r/rel).read_bytes()==(a/rel).read_bytes(),rel
(out/'PATCH-MANIFEST.json').write_text(json.dumps({'first':{'path':'0504-PELL.patch','sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)},'second':{'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'parts':parts},'files':manifest},indent=2)+'\n')
print('exact postimages',len(paths),'delta bytes',len(data),'parts',len(parts))
