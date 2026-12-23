"""Archive independently inspectable new variants/review only, exact lossless.
Canonical and blind bank replay from sealed inputs via panel.py."""
import pathlib, json, hashlib, base64, gzip
D=pathlib.Path(__file__).resolve().parent;Q=D.parent
sha=lambda x:hashlib.sha256(x).hexdigest()
paths=[*sorted((Q/'bank/benign').glob('*.c')),*sorted((Q/'review').iterdir())]
items=[]
for p in paths:
 b=p.read_bytes();b.decode('utf-8')
 items.append({'path':p.relative_to(Q).as_posix(),'size':len(b),'sha256':sha(b),'data':base64.b64encode(b).decode()})
raw=json.dumps(items,separators=(',',':'),sort_keys=True).encode()
z=gzip.compress(raw,mtime=0);enc=base64.b64encode(z)
parts=[]
for i in range(0,len(enc),120000):
 f=f'VARIANTS-ARCHIVE-{i//120000:03}.gz.b64';b=enc[i:i+120000]+b'\n';(D/f).write_bytes(b);parts.append({'name':f,'size':len(b),'sha256':sha(b)})
m={'files':[{k:v for k,v in x.items() if k!='data'} for x in items],'parts':parts,'raw_size':len(raw),'raw_sha256':sha(raw),'gzip_sha256':sha(z)}
(D/'VARIANTS-ARCHIVE.json').write_text(json.dumps(m,indent=2)+'\n')
assert gzip.decompress(base64.b64decode(b''.join((D/x['name']).read_bytes() for x in parts)))==raw
for x in items:
 assert base64.b64decode(x['data'])==(Q/x['path']).read_bytes()
print('packed and verified',len(items),'files',len(parts),'parts')
