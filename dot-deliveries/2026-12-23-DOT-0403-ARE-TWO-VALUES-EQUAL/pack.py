from pathlib import Path
import hashlib,base64,gzip,io,tarfile,json
P=Path(__file__).parent;D=P/'chunks';D.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
rows=[]
def pack(name,raw,meta):
 z=gzip.compress(raw,mtime=0);parts=[]
 for i in range(0,len(z),65000):
  p=D/f'{name}-{i//65000:03}.gz.b64';p.write_bytes(base64.b64encode(z[i:i+65000])+b'\n');parts.append(str(p.relative_to(P)))
 rows.append({'name':name,'raw_bytes':len(raw),'raw_sha256':sha(raw),'gzip_sha256':sha(z),'parts':parts,**meta})
d=P/'traces';buf=io.BytesIO();members=[]
with tarfile.open(fileobj=buf,mode='w') as tar:
 for f in sorted(d.iterdir()):
  raw=f.read_bytes();m=tarfile.TarInfo(str(f.relative_to(P)));m.size=len(raw);tar.addfile(m,io.BytesIO(raw));members.append({'path':m.name,'bytes':len(raw),'sha256':sha(raw)})
pack('traces.tar',buf.getvalue(),{'members':members})
for f in d.iterdir():f.unlink()
d.rmdir()
for f in sorted(P.rglob('*')):
 if f.is_file() and f.stat().st_size>96000 and D not in f.parents:
  if f.name=='INPUT_BINDINGS.json':
   x=json.loads(f.read_bytes());f.write_text(json.dumps(x,separators=(',',':'))+'\n')
   if f.stat().st_size<=96000:continue
  name=str(f.relative_to(P)).replace('/','--');pack(name,f.read_bytes(),{'restore_path':str(f.relative_to(P))});f.unlink()
(P/'ARCHIVE-INDEX.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
for x in rows:
 z=b''.join(base64.b64decode((P/p).read_bytes()) for p in x['parts']);b=gzip.decompress(z);assert sha(z)==x['gzip_sha256'] and len(b)==x['raw_bytes'] and sha(b)==x['raw_sha256']
 if 'members'in x:
  with tarfile.open(fileobj=io.BytesIO(b)) as t:
   for m in x['members']:
    b=t.extractfile(m['path']).read();assert len(b)==m['bytes'] and sha(b)==m['sha256']
print('checked',len(rows),'archives and',len(members),'members')
