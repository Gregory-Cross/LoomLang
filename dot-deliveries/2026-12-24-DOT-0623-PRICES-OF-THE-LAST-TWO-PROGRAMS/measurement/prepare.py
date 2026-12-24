"""Source-bind, then stage exactly public reference and one-shelf programs."""
import pathlib,hashlib,json,subprocess,shutil,sys
q=pathlib.Path('q0623'); inputs=q/'inputs'
D=q/'measure-helper'
manifest=json.loads((q/'public-inputs.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
rows={x['path']:x for x in manifest['files']}
def read(p):
 b=(inputs/p).read_bytes(); row=rows[p]
 assert sha(b)==row['sha256'] and len(b)==row['bytes'],p
 return b
stage=pathlib.Path(sys.argv[1])
stage.mkdir()
for p in rows:
 if p in ('reference/ocaml/run.py','reference/ocaml/linux-quickstart.py','reference/ocaml/PROGRAM-INPUT.md') or p.startswith('reference/ocaml/src/'):
  dest=stage/p; dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(read(p))
patch='cloud-deliveries/2026-12-24-last-lines-four/series/1-evaluator.patch'
parts=['diff --git '+x for x in read(patch).decode().split('diff --git ')[1:] if x.startswith('a/reference/ocaml/')]
r=subprocess.run(['patch','-p1','--batch','--forward','--fuzz=0'],input=''.join(parts).encode(),cwd=stage,capture_output=True)
print('reference patch exit',r.returncode, '\n',r.stdout.decode(),r.stderr.decode());assert r.returncode==0
for prog,file in ((18,'10-program-18.patch'),(19,'11-program-19.patch')):
 name={18:'18-sorting-network',19:'19-primes-below'}[prog]
 p='cloud-deliveries/2026-12-24-one-shelf/series/'+file
 rel='examples/'+name+'/program.json'
 text=read(p).decode()
 chunk=next(x for x in text.split('diff --git ')[1:] if x.startswith('a/'+rel+' '))
 assert 'new file mode ' in chunk
 data=('\n'.join(x[1:] for x in chunk.splitlines() if x.startswith('+') and not x.startswith('+++'))+'\n').encode()
 actual=pathlib.Path((q/'workpath').read_text().strip())/rel
 assert data==actual.read_bytes(),rel
 dest=D/f'program-{prog}.json';dest.write_bytes(data)
 print(rel,sha(data),len(data),'matched lead stage')
src={str(p.relative_to(stage)):dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes())) for p in sorted(stage.rglob('*')) if p.is_file()}
(D/'source-bindings.json').write_text(json.dumps(src,indent=2)+'\n')
