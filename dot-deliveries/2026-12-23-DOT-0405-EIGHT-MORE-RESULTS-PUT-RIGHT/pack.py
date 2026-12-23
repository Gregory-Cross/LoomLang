"""Exact lossless UTF-8 publication transport; no evaluator, test runner or external source."""
import pathlib,resource,sys,hashlib,json,io,lzma,base64,shutil
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
P=pathlib.Path(__file__).resolve().parent
FOLDERS=('0367','0368','0369','0371','0372','0375','0376','0384','visitor-historical-supplement','independent-formula-reader','independent-visitor-reader')
sha=lambda b:hashlib.sha256(b).hexdigest()
def exact(p):
 b=p.read_bytes();b.decode('utf8');assert b'/workspace'+b'/scratch/'not in b and b'C:'+b'\\Users'not in b,(p.name,'private path')
 return b
def row(root,f,b):return {'path':f.relative_to(root).as_posix(),'sha256':sha(b),'bytes':len(b)}
def decode(root):
 m=json.load(open(root/'TRANSPORT-INDEX.json'));parts=[]
 for r in m['chunks']:
  b=(root/r['path']).read_bytes();assert sha(b)==r['sha256']and len(b)==r['bytes'];parts.append(b.strip())
 with lzma.LZMAFile(io.BytesIO(base64.b64decode(b''.join(parts),validate=True)),'rb')as z:
  for r in m['members']:
   assert json.loads(z.readline())==r;b=z.read(r['bytes']);assert sha(b)==r['sha256']and len(b)==r['bytes'];yield r,b
  assert not z.read(1)
def select(root,f):
 n=f.name;rel=f.relative_to(root).parts
 if n in ('INPUT_BINDINGS.json','ORIGINAL-OUTPUT_BINDINGS.json','WORKER-OUTPUT_BINDINGS.json','OUTPUT_BINDINGS.json'):return False
 if n.endswith(('.md','.py','.sh','.patch','.lean','.loom','.diff'))and f.stat().st_size<96000:return False
 if n.endswith(('.sha256','.utc','.exit'))and f.stat().st_size<16000:return False
 if n.startswith(('PROGRAM','LIBRARY','START','EXAMPLE'))and n.endswith('.json')and f.stat().st_size<96000:return False
 if rel[0]=='visitor'and n.endswith(('.svg','.json','.jsonl'))and f.stat().st_size<96000:return False
 if n in ('SUMMARY.json','SOURCE-LOCK.json','R1-SOURCE-BINDINGS.json','R1-WIDTH-CHECK.json','R1-TOOL-CLI.json','R1-DAMAGE-CONTROLS.json','R1-HISTORICAL-RESTORE.json','R1-OLD-NATIVE.json','R1-OLD-DRAW.json','R1-HOSTILE-REPLAY.json','PNG-INDEX.json')and f.stat().st_size<96000:return False
 return True
def pack(root,outer=False):
 p=root/'OUTPUT_BINDINGS.json'
 if p.exists()and not outer:
  m=json.load(open(p));rr=m['files']if type(m)is dict else m
  for r in rr:
   b=exact(root/r['path']);assert sha(b)==r['sha256']and len(b)==r['bytes'],(root.name,r['path'])
  p.rename(root/'WORKER-OUTPUT_BINDINGS.json')
 paths=sorted(f for f in (root.iterdir()if outer else root.rglob('*'))if f.is_file()and select(root,f))
 if paths:
  a=root/'TRANSPORT';a.mkdir(exist_ok=False)
  backup=P.parent/'packed-originals'/root.name;backup.mkdir(parents=True,exist_ok=True)
  t=P.parent/('transport-'+root.name+'.xz');rs=[];chunks=[]
  with lzma.open(t,'wb',preset=6)as z:
   for f in paths:
    b=exact(f);r=row(root,f,b);rs.append(r);z.write((json.dumps(r,separators=(',',':'))+'\n').encode());z.write(b)
    q=backup/r['path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
  b64=base64.b64encode(t.read_bytes())
  for i in range(0,len(b64),96000):
   f=a/f'part-{i//96000:04}.xz.b64';b=b64[i:i+96000]+b'\n';f.write_bytes(b);chunks.append(row(root,f,b))
  (root/'TRANSPORT-INDEX.json').write_text(json.dumps({'codec':'base64 concat of XZ member frames: JSON LF then exact bytes','members':rs,'chunks':chunks},indent=1)+'\n')
  for r,b in decode(root):
   f=root/r['path'];assert b==exact(f)==(backup/r['path']).read_bytes();f.unlink()
  print(root.name,'packed',len(rs),'members',sum(r['bytes']for r in rs),'raw bytes',len(chunks),'chunks',len(b64),'transport bytes',flush=True)
 if not outer:
  (root/'TRANSPORT.md').write_text('Complete corrected folder: direct page/proof/program/test code and lossless data/log archives. Restore from card root: python -B pack.py restore '+root.name+' FRESH_SCRATCH. Exact member path, byte count and SHA checked by reader; original/worker manifests historical, new OUTPUT_BINDINGS covers published set. Restore before replay and respect named inputs and bounds.\n')
  fs=[row(root,f,exact(f))for f in sorted(root.rglob('*'))if f.is_file()]
  p.write_text(json.dumps({'files':fs},indent=1)+'\n')
def restore(root,out):
 out.mkdir(exist_ok=False)
 for f in root.rglob('*'):
  if not f.is_file():continue
  rel=f.relative_to(root)
  if 'TRANSPORT'in rel.parts:continue
  q=out/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,q)
 for n in ('',*FOLDERS)if root==P else ('',):
  a=root/n
  if (a/'TRANSPORT-INDEX.json').exists():
   for r,b in decode(a):
    q=out/n/r['path'];assert not q.exists();q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
if __name__=='__main__':
 if sys.argv[1]=='pack':
  for n in FOLDERS:pack(P/n)
  pack(P,True)
 elif sys.argv[1]=='restore':restore(P if sys.argv[2]=='.'else P/sys.argv[2],pathlib.Path(sys.argv[3]))
