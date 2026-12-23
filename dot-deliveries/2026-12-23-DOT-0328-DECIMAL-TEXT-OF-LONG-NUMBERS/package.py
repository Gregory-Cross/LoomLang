"""Create replay archives from exact captured text and record all staged/binary identities."""
from pathlib import Path
import json,hashlib,gzip,base64,sys,shutil
p=Path(__file__).resolve().parent
d=p/'../delivery'
def sha(b):return hashlib.sha256(b).hexdigest()
logs=d/'logs';logs.mkdir(exist_ok=True)
archive=d/'archives';archive.mkdir(exist_ok=True)
manifest=[]
for name in ['micro.jsonl','numbers.jsonl','coremicro.jsonl','suites.jsonl','suite-summary.json','e2e.jsonl']:
 f=p/name
 if not f.exists():continue
 raw=f.read_bytes()
 if len(raw)<=115000:
  target=logs/name;target.write_bytes(raw);manifest.append(dict(name=name,format='plain',bytes=len(raw),sha256=sha(raw),file=target.relative_to(d).as_posix()));continue
 gz=gzip.compress(raw,compresslevel=9,mtime=0)
 parts=[]
 for i in range(0,len(gz),87000):
  b=gz[i:i+87000];encoded=base64.b64encode(b)+b'\n'
  target=archive/f'{name}.{i//87000:03}.gz.b64'
  target.write_bytes(encoded)
  assert len(encoded)<=120000
  parts.append(dict(file=target.relative_to(d).as_posix(),sha256=sha(encoded),decoded_sha256=sha(b),bytes=len(encoded)))
 joined=b''.join(base64.b64decode((d/r['file']).read_bytes()) for r in parts)
 assert sha(joined)==sha(gz) and gzip.decompress(joined)==raw
 manifest.append(dict(name=name,format='gzip concatenated chunks then base64 individually',bytes=len(raw),sha256=sha(raw),compressed_bytes=len(gz),compressed_sha256=sha(gz),parts=parts))
for f in sorted(p.glob('build-*.log')):shutil.copyfile(f,logs/f.name)
(logs/'PATCH1-APPLY.txt').write_bytes((p/'patch1.log').read_bytes())
(logs/'paused-checkpoint.txt').write_text('Native activity paused at a completed batch boundary on coordinator request. The micro and number runners continued only missing IDs; both suite and e2e wrappers created empty logs before first call and were restarted from zero. No live child interrupted.\n')
(d/'ARCHIVES.json').write_text(json.dumps(manifest,indent=2)+'\n')
stages=[]
for f in sorted(p.glob('*-stage/STAGED.json')):stages.append(json.loads(f.read_bytes()))
(d/'BASELINE_STAGING.json').write_text(json.dumps(stages,indent=2)+'\n')
images=[]
for mode in ['base','patch1']:
 for profile in ['regular','probe']:
  for method in ['original','horner']:
   exe=(p.parents[1]/'workshop-base/build/evaluator') if (mode,profile,method)==('base','regular','original') else p/f'{mode}-{profile}-{method}/evaluator'
   if exe.exists():
    b=exe.read_bytes()
    # Verify actual compiler inputs from stage (including the root's prebuilt evaluator).
    stage=p/f'{mode}-{profile}-stage'; base=(exe.parent)
    rows=[]
    for f in sorted(list(stage.glob('*.ml'))+list(stage.glob('*.mli'))):
     expected=(p/'horner.ml').read_bytes() if f.name=='nat.ml' and method=='horner' else f.read_bytes()
     actual=(base/f.name).read_bytes()
     assert expected==actual,(mode,profile,method,f.name)
     rows.append(dict(file=f.name,bytes=len(actual),sha256=sha(actual)))
    images.append(dict(mode=mode,profile=profile,method=method,bytes=len(b),sha256=sha(b),sources=rows))
(d/'IMAGES.json').write_text(json.dumps(images,indent=2)+'\n')
print(len(images),'images verified;',len(manifest),'logs indexed')
