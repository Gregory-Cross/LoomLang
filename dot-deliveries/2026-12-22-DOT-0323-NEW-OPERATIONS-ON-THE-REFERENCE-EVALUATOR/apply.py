import pathlib,hashlib,subprocess,re,json,sys
D=pathlib.Path(__file__).resolve().parent
src=next((D.parent/'inputs/cloud-deliveries').glob('*bitwise*/patches'));root=D.parent/'patched'
sha=lambda b:hashlib.sha256(b).hexdigest()
for name in ['1-bitwise','1-bitwise-pins','2-mul-and-divmod','2-mul-and-divmod-pins']:
 b=(src/(name+'.patch')).read_bytes()
 chunks=re.split(rb'(?m)(?=^--- a/)',b)
 kept=[];skipped=[]
 for c in chunks:
  if not c:continue
  start=c.splitlines()[0];assert start.startswith(b'--- a/')
  p=start[6:].decode()
  assert c.splitlines()[1]==b'+++ b/'+p.encode()
  if p.startswith('reference/ocaml/'):
   assert '..' not in pathlib.PurePosixPath(p).parts;kept.append(c)
  else:
   assert p=='compiler/m2/development/stream_reference.py' and 'pins' in name;p0=p;skipped.append(p)
 patch=b''.join(kept)
 print(name,'full SHA',sha(b),'in-scope SHA',sha(patch),'skipped',skipped,flush=True)
 for dry in [True,False]:
  r=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0']+(['--dry-run'] if dry else []),cwd=root,input=patch,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  print('dry' if dry else 'apply',r.returncode,r.stdout.decode(),r.stderr.decode(),flush=True);assert r.returncode==0
