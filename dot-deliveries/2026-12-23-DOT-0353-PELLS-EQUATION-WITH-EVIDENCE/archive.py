"""Pack exact large immutable output files into UTF-8 base64 gzip chunks.
Usage: python -B archive.py pack FILE... (then originals may leave payload)
       python -B archive.py unpack DIRECTORY
Archives.json paths are packet-relative; unpack writes only into named directory.
"""
import sys,pathlib,json,hashlib,base64,gzip
P=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def pack(names):
 manifest=[];base=P/'archives';base.mkdir(exist_ok=True)
 for name in names:
  assert pathlib.PurePosixPath(name).name==name
  raw=(P/name).read_bytes();data=gzip.compress(raw,compresslevel=6,mtime=0);chunks=[]
  for i in range(0,len(data),72000):
   enc=base64.b64encode(data[i:i+72000])+b'\n';q=base/f'{name}.{i//72000:03d}.gz.b64';q.write_bytes(enc);chunks.append(dict(path=str(q.relative_to(P)),bytes=len(enc),sha256=sha(enc)))
  manifest.append(dict(path=name,bytes=len(raw),sha256=sha(raw),codec='gzip+base64',compressed_bytes=len(data),compressed_sha256=sha(data),chunks=chunks))
 (P/'ARCHIVES.json').write_text(json.dumps({'archives':manifest},indent=2)+'\n')
def unpack(path):
 path=pathlib.Path(path);path.mkdir(parents=True,exist_ok=True)
 for r in json.loads((P/'ARCHIVES.json').read_text())['archives']:
  v=[]
  for q in r['chunks']:
   raw=(P/q['path']).read_bytes();assert len(raw)==q['bytes'] and sha(raw)==q['sha256'];v.append(base64.b64decode(raw))
  data=b''.join(v);assert len(data)==r['compressed_bytes'] and sha(data)==r['compressed_sha256'];raw=gzip.decompress(data)
  assert len(raw)==r['bytes'] and sha(raw)==r['sha256']
  dest=path/r['path'];assert not dest.exists();dest.write_bytes(raw)
if __name__=='__main__':
 if sys.argv[1]=='pack':pack(sys.argv[2:])
 else:assert sys.argv[1]=='unpack';unpack(sys.argv[2])
