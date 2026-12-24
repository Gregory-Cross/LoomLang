"""Generate only the candidate folder additions/edits; preserve preimage bytes by hash."""
from pathlib import Path
import hashlib,json,difflib
root=Path('q0516');src=root/'work/repo/reference/lean/E3';orig=root/'inputs/reference/lean/E3';d=root/'delivery'
H=lambda b:hashlib.sha256(b).hexdigest()
paths=[]
for p in sorted(src.rglob('*')):
 if not p.is_file():continue
 rel=p.relative_to(src)
 if rel.parts[0] not in ('LoomE3','checks') and rel.as_posix() not in ('LoomE3.lean','README.md','THEOREMS.md'):continue
 old=orig/rel
 if not old.is_file() or old.read_bytes()!=p.read_bytes():paths.append(rel)
manifest=[];lines=[]
for rel in paths:
 a=(orig/rel).read_bytes() if (orig/rel).is_file() else None
 b=(src/rel).read_bytes()
 name='reference/lean/E3/'+rel.as_posix()
 if rel.suffix=='.lean':assert len(b.splitlines())<=1200
 manifest.append({'path':name,'pre_sha256':None if a is None else H(a),'post_sha256':H(b),'bytes':len(b),'lines':len(b.splitlines())})
 lines.append('diff --git a/'+name+' b/'+name+'\n')
 if a is None:lines.append('new file mode 100644\n')
 lines.extend(difflib.unified_diff([] if a is None else a.decode().splitlines(keepends=True),b.decode().splitlines(keepends=True),fromfile='/dev/null' if a is None else 'a/'+name,tofile='b/'+name))
b=''.join(lines).encode();shards=[];block=b''
for line in b.splitlines(keepends=True):
 assert len(line)<=90000
 if len(block)+len(line)>90000:
  shards.append(block);block=b''
 block+=line
if block:shards.append(block)
for p in d.glob('Pell10-integration.patch.part*.txt'): p.unlink()
for i,part in enumerate(shards,1):
 p=d/f'Pell10-integration.patch.part{i:03}.txt'
 p.write_bytes(part)
assert b==b''.join(shards)
(d/'PATCH-MANIFEST.json').write_text(json.dumps({'base':'4f07c55f64c65d85cfdf6802b48e21183f93eb77','files':manifest,'patch_sha256':H(b),'patch_bytes':len(b),'parts':[{'path':f'Pell10-integration.patch.part{i:03}.txt','sha256':H(x),'bytes':len(x)} for i,x in enumerate(shards,1)]},indent=2)+'\n')
(root/'work/final.patch').write_bytes(b)
print('patch',len(manifest),'paths',len(b),'bytes',len(shards),'parts', H(b))
