"""Preserve independent blind artifacts in exact ASCII shards."""
import pathlib,json,base64,gzip,hashlib,sys
D=pathlib.Path(__file__).resolve().parent
B=D.parent/'blind'
def sha(b):return hashlib.sha256(b).hexdigest()
def write(name,bs):
 (D/name).write_bytes(bs)
 return {'path':name,'sha256':sha(bs),'bytes':len(bs)}
files=[]
for p in sorted(B.rglob('*')):
 if p.is_file():
  b=p.read_bytes();b.decode('utf-8')
  files.append({'path':p.relative_to(B).as_posix(),'sha256':sha(b),'bytes':len(b),'data':base64.b64encode(b).decode('ascii')})
raw=json.dumps(files,sort_keys=True,separators=(',',':')).encode('ascii')
z=gzip.compress(raw,mtime=0)
enc=base64.b64encode(z)
parts=[write(f'BLIND-ARCHIVE-{i//120000:03}.gz.b64',enc[i:i+120000]+b'\n') for i in range(0,len(enc),120000)]
manifest={'raw_size':len(raw),'raw_sha256':sha(raw),'gzip_sha256':sha(z),'parts':parts,'files':[{k:v for k,v in x.items() if k!='data'} for x in files]}
(D/'BLIND-ARCHIVE.json').write_text(json.dumps(manifest,indent=2)+'\n')
assert gzip.decompress(base64.b64decode(b''.join((D/x['path']).read_bytes() for x in parts)))==raw
for x in files:
 assert base64.b64decode(x['data'])==(B/x['path']).read_bytes()
print(len(files),'files',len(parts),'shards, exact reconstruction')
