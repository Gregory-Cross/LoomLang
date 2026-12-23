"""DO NOT EXECUTE unless owner explicitly authorizes pinned-tree public inputs."""
import pathlib,hashlib,subprocess,json,sys
assert sys.argv[1:]==['--owner-approved'], 'explicit owner approval required'
q=pathlib.Path(__file__).resolve().parent.parent
dest=q/'source';dest.mkdir(exist_ok=False)
base='93fdc265e41a1e910689d3c11165d84f41b45463'
git=['git','--git-dir='+str(q.parent/'public-queue-r4/repo.git')]
def sha(x):return hashlib.sha256(x).hexdigest()
def run(a):return subprocess.check_output(git+a)
tree=run(['ls-tree','-rz',base])
# Strictly regular tracked files only, skip owner-prohibited names even if public.
manifest=[]
skip=[]
reader=subprocess.Popen(git+['cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def blob(oid):
 reader.stdin.write(oid.encode()+b'\n');reader.stdin.flush()
 ident,kind,size=reader.stdout.readline().split();assert ident.decode()==oid and kind==b'blob'
 data=reader.stdout.read(int(size));assert reader.stdout.read(1)==b'\n'
 return data
for line in tree.split(b'\0'):
 if not line:continue
 header,p=line.split(b'\t',1);mode,kind,oid=header.decode().split();path=p.decode()
 parts=pathlib.PurePosixPath(path).parts
 if mode not in ('100644','100755') or kind!='blob' or any(z in ('withheld','ANSWERS','.codex','.claude','.claude-org','.sandbox-secrets','auth.json','.credentials.json') or z.startswith('ebp2-') for z in parts):
  skip.append(path);continue
 raw=blob(oid); got=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
 assert got==oid,path
 f=dest/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
 if mode=='100755':f.chmod(0o755)
 manifest.append(dict(path=path,bytes=len(raw),sha256=sha(raw),git_blob=oid,base=base))
reader.stdin.close();assert reader.wait()==0
(q/'delivery/BASE-TREE-BINDINGS.json').write_text(json.dumps(manifest,indent=2)+'\n')
# no paths of excluded files published
print('staged',len(manifest),'regular tracked files; skipped',len(skip))
p=q/'inputs/cloud-deliveries/2026-12-23-seven-in-todays-evaluator'
c=q/'inputs/cloud-deliveries/2026-12-23-seven-in-compiled-programs'
r=q/'inputs/cloud-deliveries/2026-12-23-review-of-compiled-seven'
patches=[p/'patches'/n for n in ('1-bitwise.patch','1-pins.patch','2-mul-and-divmod.patch','2-pins.patch')]+[r/'patches/1-bitwise.patch',c/'patches/2-mul-and-divmod.patch',c/'patches/3-development-tests.patch',r/'patches/4-kept-test.patch']
for patch in patches:
 for flag in (['--check'],[]):
  subprocess.run(['git','apply',*flag,str(patch)],cwd=dest,check=True)
 print('applied',patch.parent.parent.name+'/'+patch.name,sha(patch.read_bytes()),flush=True)
post=[]
for f in sorted(dest.rglob('*')):
 if f.is_file():
  post.append(dict(path=f.relative_to(dest).as_posix(),bytes=f.stat().st_size,sha256=sha(f.read_bytes())))
(q/'delivery/POSTIMAGE-BINDINGS.json').write_text(json.dumps(post,indent=2)+'\n')
