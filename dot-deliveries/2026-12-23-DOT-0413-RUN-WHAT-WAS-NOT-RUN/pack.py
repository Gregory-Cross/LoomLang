import pathlib,tarfile,gzip,hashlib,base64,json,io
p=pathlib.Path('q0413');out=p/'delivery';rows=[]
def sha(b):return hashlib.sha256(b).hexdigest()
def pack(name,b,files=None):
 z=gzip.compress(b,mtime=0);a=base64.b64encode(z).decode();chunks=[]
 for i in range(0,len(a),96000):
  k=f'{name}-{i//96000:03d}.gz.b64';(out/k).write_text(a[i:i+96000]+'\n');chunks.append(k)
 rows.append(dict(name=name,raw_bytes=len(b),raw_sha256=sha(b),gzip_sha256=sha(z),chunks=chunks,files=files))
for label,f in [('regular-image',p/'build/evaluator'),('probe-image',p/'probe/build/evaluator')]:pack(label,f.read_bytes())
for label,files in [('shelf-raw',[f for d in sorted((p/'runs').glob('*')) if d.is_dir() for f in sorted(d.glob('*')) if f.is_file()]),('run-logs',list(sorted((p/'runs').glob('*.jsonl'))))]:
 stream=io.BytesIO();meta=[]
 with tarfile.open(fileobj=stream,mode='w')as t:
  for f in files:
   b=f.read_bytes();name=str(f.relative_to(p/'runs'));i=tarfile.TarInfo(name);i.size=len(b);i.mtime=0;t.addfile(i,io.BytesIO(b));meta.append(dict(path=name,sha256=sha(b),bytes=len(b)))
 pack(label,stream.getvalue(),meta)
(out/'ARCHIVE.json').write_text(json.dumps(rows,indent=2)+'\n')
for r in rows:print(r['name'],r['raw_bytes'],len(r['chunks']))
