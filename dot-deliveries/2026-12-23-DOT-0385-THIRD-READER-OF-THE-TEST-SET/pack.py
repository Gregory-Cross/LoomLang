"""Exact archives for large and raw observations, reconstruct and verify bytes."""
from pathlib import Path
import hashlib,json,lzma,base64,sys,shutil
P=Path(__file__).resolve().parent;sha=lambda b:hashlib.sha256(b).hexdigest()
if sys.argv[1]=='store':
 A=P/'archives';A.mkdir(exist_ok=False);rows=[]
 # Separate original captured native outputs and current/old copied mutation records, encode per exact file.
 files=[f for f in P.rglob('*') if f.is_file() and f.stat().st_size>120000];files+=list((P.parent/'native').glob('*.stdout'))+list((P.parent/'native').glob('*.stderr'));entries=[]
 for f in sorted(set(files)):
  b=f.read_bytes();n=f.relative_to(P).as_posix() if P in f.parents else 'native-captures/'+f.name;entries.append(dict(path=n,bytes=len(b),sha256=sha(b),data=base64.b64encode(b).decode()))
 raw=json.dumps(entries,separators=(',',':')).encode();b64=base64.b64encode(lzma.compress(raw,preset=6));chunks=[]
 for i in range(0,len(b64),96000):
  b=b64[i:i+96000]+b'\n';f=A/f'payload-{i//96000:03d}.xz.b64';f.write_bytes(b);chunks.append(dict(path=f.relative_to(P).as_posix(),sha256=sha(b),bytes=len(b)))
 got=json.loads(lzma.decompress(base64.b64decode(b''.join((P/r['path']).read_bytes().strip()for r in chunks))));assert got==entries
 for x in entries:
  q=P.parent/'archived-originals'/x['path'];q.parent.mkdir(parents=True,exist_ok=True);b=base64.b64decode(x['data']);assert sha(b)==x['sha256'];q.write_bytes(b)
  if (P/x['path']).is_file():(P/x['path']).unlink()
 (P/'ARCHIVE-INDEX.json').write_text(json.dumps(dict(codec='xz-base64 JSON exact files with individual base64',chunks=chunks,files=[{k:v for k,v in x.items()if k!='data'}for x in entries]),indent=1)+'\n');print('pack exact originals',len(entries),'chunks',len(chunks),'encoded bytes',len(b64))
else:
 q=Path(sys.argv[2]);q.mkdir(exist_ok=False);m=json.load(open(P/'ARCHIVE-INDEX.json'));c=[]
 for x in m['chunks']:
  b=(P/x['path']).read_bytes();assert len(b)==x['bytes']and sha(b)==x['sha256'];c.append(b.strip())
 rows=json.loads(lzma.decompress(base64.b64decode(b''.join(c))));assert [{k:v for k,v in x.items()if k!='data'}for x in rows]==m['files']
 for x in rows:
  b=base64.b64decode(x['data']);assert len(b)==x['bytes']and sha(b)==x['sha256'];f=q/x['path'];f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
