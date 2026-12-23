from pathlib import Path
import tarfile,io,gzip,base64,hashlib,json
P=Path(__file__).parent;D=P/'chunks';D.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
rows=[]
def pack(name,raw,meta):
 z=gzip.compress(raw,mtime=0);parts=[]
 for i in range(0,len(z),65000):
  p=D/f'{name}-{i//65000:03}.gz.b64';p.write_bytes(base64.b64encode(z[i:i+65000])+b'\n');parts.append(str(p.relative_to(P)))
 rows.append({'name':name,'raw_bytes':len(raw),'raw_sha256':sha(raw),'gzip_sha256':sha(z),'parts':parts,**meta})
for n in ['captures','captures-r0']:
 d=P/n;buf=io.BytesIO();members=[]
 with tarfile.open(fileobj=buf,mode='w') as tar:
  for f in sorted(d.iterdir()):
   raw=f.read_bytes();m=tarfile.TarInfo(str(f.relative_to(P)));m.size=len(raw);tar.addfile(m,io.BytesIO(raw));members.append({'path':m.name,'bytes':len(raw),'sha256':sha(raw)})
 pack(n+'.tar',buf.getvalue(),{'members':members})
 for f in d.iterdir():f.unlink()
 d.rmdir()
for f in sorted(P.iterdir()):
 if f.is_file() and f.stat().st_size>96000 and f.name!='INPUT_BINDINGS.json':
  pack(f.name,f.read_bytes(),{});f.unlink()
(P/'ARCHIVE-INDEX.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
