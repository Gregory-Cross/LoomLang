"""Lossless packet-relative archive chunks for large or binary evidence.
python -B archive.py pack FILE... ; python -B archive.py unpack DEST
"""
from pathlib import Path,PurePosixPath
import sys,hashlib,base64,gzip,json
P=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def legal(n):
 p=PurePosixPath(n)
 assert not p.is_absolute() and '..' not in p.parts
 return p
def pack(names):
 archive=P/'archives';archive.mkdir(exist_ok=True);out=[]
 for i,name in enumerate(names):
  legal(name);raw=(P/name).read_bytes();data=gzip.compress(raw,compresslevel=6,mtime=0);chunks=[]
  for j,k in enumerate(range(0,len(data),72000)):
   enc=base64.b64encode(data[k:k+72000])+b'\n';p=archive/f'{i:03d}-{j:03d}.gz.b64';p.write_bytes(enc)
   chunks.append(dict(path=str(p.relative_to(P)),bytes=len(enc),sha256=sha(enc)))
  out.append(dict(path=name,bytes=len(raw),sha256=sha(raw),codec='gzip+base64',compressed_bytes=len(data),compressed_sha256=sha(data),chunks=chunks))
 (P/'ARCHIVES.json').write_text(json.dumps({'archives':out},indent=2)+'\n')
def unpack(dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
 for x in json.loads((P/'ARCHIVES.json').read_text())['archives']:
  bs=[]
  for q in x['chunks']:
   legal(q['path']);raw=(P/q['path']).read_bytes();assert len(raw)==q['bytes'] and sha(raw)==q['sha256'];bs.append(base64.b64decode(raw))
  data=b''.join(bs);assert len(data)==x['compressed_bytes'] and sha(data)==x['compressed_sha256'];raw=gzip.decompress(data)
  assert len(raw)==x['bytes'] and sha(raw)==x['sha256'];legal(x['path']);p=dest/x['path'];p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_bytes(raw)
if __name__=='__main__':
 if sys.argv[1]=='pack':pack(sys.argv[2:])
 else:assert sys.argv[1]=='unpack';unpack(sys.argv[2])
