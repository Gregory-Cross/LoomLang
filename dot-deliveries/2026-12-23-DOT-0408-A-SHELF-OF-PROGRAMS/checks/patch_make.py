import pathlib,hashlib,json,sys
p=pathlib.Path(__file__).resolve().parents[1]
d=p/'delivery';x=d/'examples'
out=[]
files=sorted(f for f in x.rglob('*') if f.is_file())
assert not any('__pycache__' in f.parts for f in files)
for f in files:
 a=f.relative_to(d).as_posix()
 b=f.read_bytes();s=b.decode('utf-8')
 assert b.endswith(b'\n') and '\r' not in s
 lines=s.splitlines(keepends=True)
 # No line-splitting at Unicode separators; the physical line terminators are LF.
 lines=s.split('\n')[:-1]
 n=len(lines)
 assert n==b.count(b'\n')
 out.extend((f'diff --git a/{a} b/{a}\n','new file mode 100644\n','--- /dev/null\n',f'+++ b/{a}\n',f'@@ -0,0 +1,{n} @@\n'))
 out.extend('+'+line+'\n' for line in lines)
patch=''.join(out).encode('utf-8')
(d/'examples.patch').write_bytes(patch)
total=sum(f.stat().st_size for f in files)
assert total<1_000_000
print('PATCH',len(files),'files',total,'shelf bytes',len(patch),'patch bytes',hashlib.sha256(patch).hexdigest())
