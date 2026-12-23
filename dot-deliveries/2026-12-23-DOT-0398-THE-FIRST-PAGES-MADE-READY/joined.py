from pathlib import Path
import difflib,hashlib,subprocess,shutil,json
P=Path(__file__).parent;Q=P.parent;S=P/'pages';paths=set((P/'base-tree-paths.txt').read_text().splitlines())
def sha(b):return hashlib.sha256(b).hexdigest()
out=''
for p in sorted(S.rglob('*')):
 if not p.is_file():continue
 name=str(p.relative_to(S));b=p.read_bytes()
 if name=='README.md':
  a=(Q/'inputs/README.md').read_bytes();assert sha(a)=='7faa7669fb762871df50e1fb1e6893ce9e42e55a8a439cd590c136568424b67e'
  out+=''.join(difflib.unified_diff(a.decode().splitlines(True),b.decode().splitlines(True),'a/'+name,'b/'+name))
 else:
  assert name not in paths,name
  out+=''.join(difflib.unified_diff([],b.decode().splitlines(True),'/dev/null','b/'+name))
(P/'JOINED.patch').write_text(out)
# Exact partial-tree application test. Verified base name existence/absence, only bound old README needed.
t=Q/'joined-check';t.mkdir(exist_ok=False);shutil.copyfile(Q/'inputs/README.md',t/'README.md')
r=subprocess.run(['patch','-p1','--fuzz=0','--batch','--forward'],cwd=t,input=out.encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE);assert r.returncode==0,r.stderr
expected={str(f.relative_to(S)):sha(f.read_bytes()) for f in S.rglob('*') if f.is_file()};actual={str(f.relative_to(t)):sha(f.read_bytes()) for f in t.rglob('*') if f.is_file()};assert expected==actual
(P/'PAGE-HASHES.json').write_text(json.dumps(expected,indent=2)+'\n')
print('exact patch applied in fresh partial tree',len(actual),'all postimage hashes match');print(r.stdout.decode())
