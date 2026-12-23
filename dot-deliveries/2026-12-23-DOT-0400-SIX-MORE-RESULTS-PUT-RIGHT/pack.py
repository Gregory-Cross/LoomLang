"""Lossless public evidence transport: exact path/digest/length frames, XZ, bounded UTF8 chunks."""
import pathlib,sys,json,hashlib,io,lzma,base64,shutil
P=pathlib.Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def checked(p):
 b=p.read_bytes();b.decode('utf8')
 assert b'/workspace'+b'/scratch/'not in b and b'C:'+b'\\Users'not in b,(str(p.relative_to(P)),'private path')
 return b
def row(p,root,b):return {'path':p.relative_to(root).as_posix(),'sha256':sha(b),'bytes':len(b)}
def read(root,index):
 m=json.load(open(index));data=[]
 for r in m['chunks']:
  b=(root/r['path']).read_bytes();assert len(b)==r['bytes']and sha(b)==r['sha256'];data.append(b.strip())
 with lzma.LZMAFile(io.BytesIO(base64.b64decode(b''.join(data),validate=True)),'rb')as z:
  for r in m['members']:
   head=json.loads(z.readline());assert head==r;b=z.read(r['bytes']);assert len(b)==r['bytes']and sha(b)==r['sha256'];yield r,b
  assert not z.read(1)
def bulk(root,f):
 n=f.name
 if n in ('INPUT_BINDINGS.json','ORIGINAL-OUTPUT_BINDINGS.json','WORKER-OUTPUT_BINDINGS.json','OUTPUT_BINDINGS.json'):return False
 if n.endswith(('.md','.py','.sh','.patch','.lean','.loom'))and f.stat().st_size<95000:return False
 if n.startswith(('PROGRAM','LIBRARY','START','EXAMPLE'))and n.endswith('.json')and f.stat().st_size<95000:return False
 if n.endswith(('.sha256','.utc','.exit'))and f.stat().st_size<20000:return False
 if n in ('SUMMARY.json','R1-NATIVE-SUMMARY.json','R1-REACH-RECOMPARE.json','R1-RECORD-MUTATIONS.json','STATUS.json','R1-SOURCE-BINDINGS.json','R1-CLI-RECOMPARE.json','R1-CLI-TESTS.json','HISTORY.json'):return f.stat().st_size>95000
 # preserve main pages/programs/code and all metadata; aggregate old raw/log/fixture rows rather than hundreds of transport calls
 return True
def pack(root,outer=False):
 old=root/'OUTPUT_BINDINGS.json'
 if old.exists()and not outer:
  m=json.load(open(old));rs=m if isinstance(m,list)else m['files']
  for r in rs:
   b=checked(root/r['path']);assert len(b)==r['bytes']and sha(b)==r['sha256'],(root.name,r['path'])
  old.rename(root/'WORKER-OUTPUT_BINDINGS.json')
 if outer:
  pool=[f for f in root.iterdir()if f.is_file()and bulk(root,f)and f.name not in ('REPORT.md','HANDOFF.md','INPUT_BINDINGS.json')]
 else:pool=[f for f in sorted(root.rglob('*'))if f.is_file()and bulk(root,f)]
 rs=[];chunks=[];keep=P.parent/'packed-originals'/root.name;keep.mkdir(parents=True,exist_ok=True)
 if pool:
  A=root/'R1-TRANSPORT';A.mkdir(exist_ok=False)
  tmp=P.parent/('archive-'+root.name+'.xz')
  with lzma.open(tmp,'wb',preset=6)as z:
   for f in sorted(pool):
    b=checked(f);r=row(f,root,b);rs.append(r);z.write((json.dumps(r,separators=(',',':'))+'\n').encode());z.write(b)
    dest=keep/r['path'];dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(b)
  b64=base64.b64encode(tmp.read_bytes())
  for i in range(0,len(b64),96000):
   f=A/f'part-{i//96000:04}.xz.b64';b=b64[i:i+96000]+b'\n';f.write_bytes(b);chunks.append(row(f,root,b))
  idx=root/'R1-TRANSPORT-INDEX.json';idx.write_text(json.dumps({'codec':'concatenated base64 of XZ stream, member JSON header LF plus exact byte count','members':rs,'chunks':chunks},indent=1)+'\n')
  # remove only duplicate *delivery copy* after exact restoration check and exact backup; original staged input files untouched.
  for r,b in read(root,idx):
   f=root/r['path'];assert b==checked(f)==(keep/r['path']).read_bytes();f.unlink()
  print(root.name,'packed',len(rs),'raw',sum(r['bytes']for r in rs),'chunks',len(chunks),'base64',len(b64),flush=True)
 if not outer:
  (root/'R1-TRANSPORT.md').write_text('Complete folder: direct pages/programs/proofs/test source and lossless R1-TRANSPORT archive. From card root run python -B pack.py restore '+root.name+' NEW_SCRATCH; all restored bytes independently checked against member SHA/size. Historical OUTPUT manifest retained as ORIGINAL or WORKER, actual published set below. Restore before running old scripts; no unbound dependency may be fetched, see corrected report.\n')
  files=[row(f,root,checked(f))for f in sorted(root.rglob('*'))if f.is_file()]
  (root/'OUTPUT_BINDINGS.json').write_text(json.dumps({'files':files},indent=1)+'\n')
def restore(root,d):
 d.mkdir(exist_ok=False)
 outer=root==P
 for f in sorted(root.rglob('*')):
  if not f.is_file():continue
  rel=f.relative_to(root)
  if 'R1-TRANSPORT'in rel.parts:continue
  q=d/rel;q.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(f,q)
 idx=root/'R1-TRANSPORT-INDEX.json'
 if idx.exists():
  for r,b in read(root,idx):
   q=d/r['path'];assert not q.exists();q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
 if outer:
  for fold in ('0373','0374','0379','0380','0382','0383','independent-reader','independent-reader-r2'):
   idx=root/fold/'R1-TRANSPORT-INDEX.json'
   if idx.exists():
    for r,b in read(root/fold,idx):
     q=d/fold/r['path'];assert not q.exists();q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
if __name__=='__main__':
 if sys.argv[1]=='pack':
  for n in ('0373','0374','0379','0380','0382','0383','independent-reader','independent-reader-r2'):pack(P/n)
  pack(P,outer=True)
 elif sys.argv[1]=='restore':restore(P if sys.argv[2]=='.'else P/sys.argv[2],pathlib.Path(sys.argv[3]))
