from pathlib import Path
import hashlib,json,difflib,subprocess,tempfile,shutil
q=Path('q0585');src=q/'stage/reference/lean/E4-shelf';d=q/'delivery';parts=d/'patch';parts.mkdir(exist_ok=True)
for prior in parts.glob('01-new-E4-shelf.part-*.txt'):prior.unlink()
prefix='reference/lean/E4-shelf/'
files=[f for f in sorted(src.rglob('*')) if f.is_file() and '__pycache__' not in f.parts]
chunks=[]
for f in files:
 path=prefix+f.relative_to(src).as_posix()
 txt=f.read_bytes()
 assert not txt or txt.endswith(b'\n'),path
 assert b'\r' not in txt,path
 patch=b''.join(difflib.diff_bytes(difflib.unified_diff,[],txt.splitlines(keepends=True),fromfile=b'/dev/null',tofile=('b/'+path).encode(),lineterm=b'\n',n=3))
 chunks.append(patch)
allpatch=b''.join(chunks)
manifest={'name':'01-new-E4-shelf.patch','bytes':len(allpatch),'sha256':hashlib.sha256(allpatch).hexdigest(),'parts':[]}
# Split only on line boundaries; concatenate before patch application.
start=0;num=0
while start<len(allpatch):
 end=min(start+85000,len(allpatch))
 if end<len(allpatch):end=allpatch.rfind(b'\n',start,end)+1
 assert end>start
 fn=parts/f'01-new-E4-shelf.part-{num:02d}.txt';fn.write_bytes(allpatch[start:end])
 b=fn.read_bytes();manifest['parts'].append(dict(path=fn.name,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()));start=end;num+=1
(parts/'REASSEMBLE.json').write_text(json.dumps(manifest,indent=2)+'\n')
with tempfile.TemporaryDirectory(prefix='loom-patch-test-') as t:
 test=Path(t)
 subprocess.run(['patch','-d',t,'-p1','--batch','--forward'],input=allpatch,check=True)
 expected={f.relative_to(src).as_posix():f.read_bytes() for f in files}
 actual={f.relative_to(test/prefix).as_posix():f.read_bytes() for f in (test/prefix).rglob('*') if f.is_file()}
 assert expected==actual,(expected.keys()-actual.keys(),actual.keys()-expected.keys())
 print('patch reconstruction exact',len(expected),'files',len(allpatch),'bytes',manifest['sha256'])
# Copy ready-to-inspect folder; same bytes as patch, source only.
out=d/'folder'
if out.exists():shutil.rmtree(out)
shutil.copytree(src,out,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
