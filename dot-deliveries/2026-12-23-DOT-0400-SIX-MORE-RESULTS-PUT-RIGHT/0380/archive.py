"""Encode exact large artifacts into individually small UTF-8 XZ/base64 chunks; restore to fresh folder."""
import pathlib,hashlib,lzma,base64,json,sys
P=pathlib.Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def store():
 rows=[];A=P/'archives';A.mkdir(exist_ok=False)
 for f in sorted(P.rglob('*')):
  if not f.is_file() or f.stat().st_size<=120000:continue
  raw=f.read_bytes();comp=lzma.compress(raw,preset=6);b64=base64.b64encode(comp);chunks=[];name=f.relative_to(P).as_posix();stem=name.replace('/','_')
  for i in range(0,len(b64),96000):
   c=b64[i:i+96000]+b'\n';q=A/f'{stem}.{i//96000:04}.b64';q.write_bytes(c);chunks.append(dict(path=q.relative_to(P).as_posix(),bytes=len(c),sha256=sha(c)))
  b=lzma.decompress(base64.b64decode(b''.join((P/x['path']).read_bytes().strip() for x in chunks),validate=True));assert b==raw;rows.append(dict(original=name,bytes=len(raw),sha256=sha(raw),codec='xz-base64',chunks=chunks));f.unlink()
 (P/'ARCHIVES.json').write_text(json.dumps({'archives':rows},indent=2)+'\n');print('archive',[(r['original'],r['bytes'],len(r['chunks'])) for r in rows])
def restore(q):
 q.mkdir(exist_ok=False);m=json.loads((P/'ARCHIVES.json').read_text())
 for r in m['archives']:
  parts=[]
  for x in r['chunks']:
   b=(P/x['path']).read_bytes();assert len(b)==x['bytes'] and sha(b)==x['sha256'];parts.append(b.strip())
  b=lzma.decompress(base64.b64decode(b''.join(parts),validate=True));assert len(b)==r['bytes'] and sha(b)==r['sha256'];p=q/r['original'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
if __name__=='__main__':
 if sys.argv[1]=='store':store()
 else:restore(pathlib.Path(sys.argv[2]))
