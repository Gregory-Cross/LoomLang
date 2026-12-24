import pathlib,shutil,subprocess,re,hashlib,json,tempfile
r=pathlib.Path('q0620').resolve(); i=r/'inputs'; out=pathlib.Path(tempfile.mkdtemp(prefix='loom0620-table.')); print(out)
shutil.copytree(i/'reference/lean/E3',out/'reference/lean/E3')
s=i/'cloud-deliveries/2026-12-24-three-proofs-read'; p=i/'cloud-deliveries/2026-12-24-proofs-joined/e3'
paths=[next((s/'clean').glob(f'{x:02}-*.patch')) for x in range(1,7)]+[next((s/'series').glob(f'{x:02}-*.patch')) for x in [2,3,4]]+[next((s/'clean').glob(f'{x:02}-*.patch')) for x in [10,11]]+sorted(p.glob('0[123]-*.patch'))
for path in paths:
 chunks=re.split(b'(?=diff --git )',path.read_bytes()); patch=b''.join(c for c in chunks if re.match(rb'diff --git a/reference/lean/.*[.]lean b/reference/lean/.*[.]lean\n',c))
 if patch:
  print(path.name,hashlib.sha256(patch).hexdigest(),flush=True)
  subprocess.run(['patch','-s','-p1','--fuzz=0','--batch','--forward'],cwd=out,input=patch,check=True)
(r/'table-helper/workpath').write_text(str(out)+'\n')
