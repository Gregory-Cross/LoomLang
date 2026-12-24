from pathlib import Path
import hashlib,json,subprocess,os,difflib
q=Path(__file__).resolve().parents[1];d=q/'delivery';folder=d/'contrib/second-set';paths=sorted(p for p in folder.rglob('*') if p.is_file())
patch=b''
for p in paths:
 rel=p.relative_to(d).as_posix();raw=p.read_bytes()
 # git-compatible new-file patch, including EOF without LF
 patch+=f'diff --git a/{rel} b/{rel}\nnew file mode 100644\n--- /dev/null\n+++ b/{rel}\n'.encode()
 lines=raw.splitlines(keepends=True)
 if lines:
  patch+=f'@@ -0,0 +1,{len(lines)} @@\n'.encode()
  for line in lines:
   patch+=b'+'+line
   if not line.endswith(b'\n'):patch+=b'\n\\ No newline at end of file\n'
parts=[]
for i in range(0,len(patch),80000):
 p=d/f'SECOND-SET-{i//80000:02}.patch';p.write_bytes(patch[i:i+80000]);parts.append(dict(path=p.name,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
scratch=q/'patch-replay';scratch.mkdir(exist_ok=True)
r=subprocess.run(['git','apply','--check','-'],cwd=scratch,input=patch,capture_output=True);assert r.returncode==0,r.stderr
r=subprocess.run(['git','apply','-'],cwd=scratch,input=patch,capture_output=True);assert r.returncode==0,r.stderr
actual={p.relative_to(scratch).as_posix():p.read_bytes() for p in scratch.rglob('*') if p.is_file()}
expected={p.relative_to(d).as_posix():p.read_bytes() for p in paths};assert actual==expected
(d/'PATCH-MANIFEST.json').write_text(json.dumps(dict(bytes=len(patch),sha256=hashlib.sha256(patch).hexdigest(),parts=parts,postimages=[dict(path=p,bytes=len(b),sha256=hashlib.sha256(b).hexdigest()) for p,b in expected.items()]),indent=2)+'\n')
print('dry-run and apply verified',len(paths),'new paths only;',len(patch),'bytes')
