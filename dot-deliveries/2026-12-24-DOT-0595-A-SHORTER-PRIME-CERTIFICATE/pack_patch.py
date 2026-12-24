"""Reconstruct one cohesive E4-shelf patch against exact bound 0585 folder."""
from pathlib import Path
import sys,difflib,json,hashlib,tempfile,shutil,subprocess
old=Path(sys.argv[1]);new=Path(sys.argv[2]);out=Path(sys.argv[3]);out.mkdir(exist_ok=True)
def files(x):return {f.relative_to(x).as_posix():f.read_bytes() for f in x.rglob('*') if f.is_file() and '__pycache__' not in f.parts}
a,b=files(old),files(new);parts=[];changed=[]
for name in sorted(a.keys()|b.keys()):
 x=a.get(name,b'');y=b.get(name,b'')
 if x==y:continue
 assert not x or x.endswith(b'\n'),name
 assert not y or y.endswith(b'\n'),name
 src=('/dev/null' if name not in a else 'a/reference/lean/E4-shelf/'+name).encode()
 dst=('/dev/null' if name not in b else 'b/reference/lean/E4-shelf/'+name).encode()
 parts.append(b''.join(difflib.diff_bytes(difflib.unified_diff,x.splitlines(keepends=True),y.splitlines(keepends=True),fromfile=src,tofile=dst,lineterm=b'\n',n=3)))
 changed.append(name)
raw=b''.join(parts);m=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),changed=changed,parts=[])
i=0;j=0
while i<len(raw):
 end=min(i+85000,len(raw));end=raw.rfind(b'\n',i,end)+1 if end<len(raw) else end
 p=out/f'01-proth.part-{j:02d}.txt';p.write_bytes(raw[i:end]);m['parts'].append(dict(path=p.name,bytes=end-i,sha256=hashlib.sha256(raw[i:end]).hexdigest()));i=end;j+=1
(out/'REASSEMBLE.json').write_text(json.dumps(m,indent=2)+'\n')
with tempfile.TemporaryDirectory(dir='/tmp') as t:
 folder=Path(t)/'reference/lean/E4-shelf';shutil.copytree(old,folder)
 subprocess.run(['patch','-d',t,'-p1','--batch','--forward'],input=raw,check=True)
 assert files(folder)==b
 print('exact patch reconstruction',len(changed),'changed files',len(raw),'bytes',m['sha256'])
