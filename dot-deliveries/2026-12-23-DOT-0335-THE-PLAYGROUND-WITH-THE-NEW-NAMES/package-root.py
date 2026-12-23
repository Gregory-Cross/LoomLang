from pathlib import Path
import json,hashlib,shutil,difflib,gzip,base64
q=Path('q0335');w=q/'work';d=q/'delivery';p=w/'playground';s=q/'inputs'/'playground'
sha=lambda b:hashlib.sha256(b).hexdigest()
parts=[]
for n in ['README.md','app.js','examples.js','loom.js','test/compare.mjs']:
 a,b=(s/n).read_text(),(p/n).read_text();parts.extend(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='a/playground/'+n,tofile='b/playground/'+n))
parts.extend(difflib.unified_diff([], (p/'test/names.mjs').read_text().splitlines(True),fromfile='/dev/null',tofile='b/playground/test/names.mjs'))
(d/'PLAYGROUND.patch').write_text(''.join(parts))
def archive(src,n):
 raw=src.read_bytes();z=gzip.compress(raw,mtime=0);chunks=[]
 for i in range(0,len(z),75000):
  name=f'{n}.{i//75000:03d}.gz.b64';b=base64.b64encode(z[i:i+75000])+b'\n';(d/name).write_bytes(b);chunks.append({'path':name,'sha256':sha(b),'bytes':len(b)})
 (d/(n+'.INDEX.json')).write_text(json.dumps({'raw_sha256':sha(raw),'raw_bytes':len(raw),'rows':raw.count(b'\n'),'gzip_sha256':sha(z),'chunks':chunks},indent=2)+'\n')
 assert gzip.decompress(b''.join(base64.b64decode((d/c['path']).read_bytes()) for c in chunks))==raw
for n in ['panel.py','capture.py','names-original.mjs','DRAWN.jsonl','HAND-NAMES.jsonl','DRAWN-R2.jsonl','HAND-NAMES-R2.jsonl','CAPTURE.log','CAPTURE-R2.log','COMPARE.log','COMPARE-R2.log','--sealed.log','--projection-only.log']+[f'F{i}{suffix}.log' for i in range(1,6) for suffix in ('','.final')]:
 src=w/n
 if src.stat().st_size>120000:archive(src,n)
 else:shutil.copy(src,d/n)
shutil.copy(p/'test/names.mjs',d/'names.mjs')
for n in ['PANEL.jsonl','PANEL-R2.jsonl','COMPARE.jsonl','COMPARE-R2.jsonl','--sealed.jsonl','--projection-only.jsonl']:archive(w/n,n)
b=json.loads((q/'public-inputs.json').read_text());assert len(b['files'])==197
for a in b['files']:
 x=(q/'inputs'/a['path']).read_bytes();assert len(x)==a['bytes'] and sha(x)==a['sha256']
b['card_sha256']=sha((q/'card.md').read_bytes());b['pointer_sha256']=sha((q/'pointer.json').read_bytes());b['runtime']={'elf_sha256':'c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad','dependencies':'EVALUATOR-DEPS.json','pin':'cb15f11581c51b7ef87a05d9788ffefd95e1704a'}
shutil.copy('workshop-base3332/prepared/DEPENDENCIES.json',d/'EVALUATOR-DEPS.json');(d/'INPUT_BINDINGS.json').write_text(json.dumps(b,indent=2)+'\n')
print(len(list(d.iterdir())))
