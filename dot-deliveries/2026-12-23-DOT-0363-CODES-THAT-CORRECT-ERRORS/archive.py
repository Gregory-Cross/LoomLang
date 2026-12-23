"""Archive oversized or binary exact artifacts using deterministic base64/gzip chunks."""
import pathlib,sys,hashlib,gzip,base64,json,shutil
P=pathlib.Path;LIMIT=119000;CHUNK=72000
def sha(b):return hashlib.sha256(b).hexdigest()
def utf(b):
 try:b.decode('utf-8');return True
 except UnicodeError:return False
def unpack(src,out):
 A=json.loads((src/'ARCHIVE.json').read_text())
 for r in A['files']:
  q=out/r['path'];assert not q.exists();q.parent.mkdir(parents=True,exist_ok=True);parts=[]
  for c in r['chunks']:
   b=(src/c['path']).read_bytes();assert len(b)==c['bytes'] and sha(b)==c['sha256'];parts.append(base64.b64decode(b.strip(),validate=True))
  raw=gzip.decompress(b''.join(parts));assert len(raw)==r['bytes'] and sha(raw)==r['sha256'];q.write_bytes(raw)
 print('archive verified',len(A['files']),sum(r['bytes'] for r in A['files']))
def pack(src,ret):
 ret.mkdir(exist_ok=False);d=src/'archive';d.mkdir();A=[]
 for p in sorted(src.rglob('*')):
  if not p.is_file() or d in p.parents:continue
  raw=p.read_bytes()
  if len(raw)<LIMIT and utf(raw):continue
  name=p.relative_to(src).as_posix();z=gzip.compress(raw,mtime=0);r=dict(path=name,bytes=len(raw),sha256=sha(raw),chunks=[])
  for i in range(0,len(z),CHUNK):
   q=d/f'{len(A):03d}-{i//CHUNK:03d}.b64';b=base64.b64encode(z[i:i+CHUNK])+b'\n';q.write_bytes(b);r['chunks'].append(dict(path=q.relative_to(src).as_posix(),bytes=len(b),sha256=sha(b)))
  A.append(r)
  out=ret/'original'/name;out.parent.mkdir(parents=True,exist_ok=True);shutil.move(p,out)
 (src/'ARCHIVE.json').write_text(json.dumps(dict(format='gzip mtime=0; sequential compressed pieces, base64 each',files=A),indent=2)+'\n');unpack(src,ret/'verified')
 for r in A:assert (ret/'original'/r['path']).read_bytes()==(ret/'verified'/r['path']).read_bytes()
if __name__=='__main__':
 op,src,dst=sys.argv[1:];(pack if op=='pack' else unpack)(P(src).resolve(),P(dst).resolve())
