import json,hashlib,gzip,base64,pathlib,sys
p=pathlib.Path('.');r=pathlib.Path('../raw-evidence')
def sha(b):return hashlib.sha256(b).hexdigest()
manifest=[]
for f in sorted(r.glob('*.jsonl')):
 b=f.read_bytes();z=gzip.compress(b,mtime=0);a=base64.b64encode(z);parts=[]
 for i in range(0,len(a),80000):
  out=p/f'{f.name}.{i//80000:03}.gz.b64';out.write_bytes(a[i:i+80000])
  parts.append(dict(path=out.name,sha256=sha(out.read_bytes()),bytes=out.stat().st_size))
 assert gzip.decompress(base64.b64decode(b''.join((p/x['path']).read_bytes()for x in parts)))==b
 manifest.append(dict(path=f.name,bytes=len(b),sha256=sha(b),lines=len(b.splitlines()),parts=parts))
(p/'ARCHIVES.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('archives',len(manifest),'parts',sum(len(x['parts'])for x in manifest),'raw bytes',sum(x['bytes']for x in manifest))
