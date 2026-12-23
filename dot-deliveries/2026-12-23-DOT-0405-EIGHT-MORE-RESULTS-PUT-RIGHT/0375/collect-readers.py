"""Reproducibly package complete reader walks; remove machine scratch prefix only."""
import pathlib,hashlib,json,gzip,base64,tarfile,io
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parent.parent
PRIVATE=str(ROOT).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def collect(src,dst):
 dst.mkdir(parents=True,exist_ok=True);items=[];mem=io.BytesIO()
 with tarfile.open(fileobj=mem,mode='w',format=tarfile.PAX_FORMAT) as tf:
  for f in sorted(src.rglob('*')):
   if not f.is_file() or '__pycache__' in f.parts:continue
   rel=f.relative_to(src);b=f.read_bytes()
   out=b.replace(PRIVATE,b'<SCRATCH_ROOT>')
   t=tarfile.TarInfo(name=rel.as_posix());t.mtime=0;t.uid=t.gid=0;t.size=len(out);tf.addfile(t,io.BytesIO(out))
   items.append({'source':rel.as_posix(),'source_sha256':sha(b),'logical_bytes':len(out),'logical_sha256':sha(out),'scratch_path_redacted':b!=out})
   # Readable key evidence outside archive too.
   if rel.as_posix() in ('REPORT.md','READ.md','RESULTS.md','REVIEW.md','DERIVATION.md','FREEZE.md','PREDICTIONS.md','SUMMARY.tsv','RESULTS.csv','RESULTS.jsonl','RUN.log','prediction-time','start-time','end-time'):
    (dst/rel.name).write_bytes(out)
 raw=mem.getvalue();z=gzip.compress(raw,mtime=0);parts=[]
 for i in range(0,len(z),65000):
  name=f'walk-{i//65000:02}.tar.gz.b64';(dst/name).write_bytes(base64.b64encode(z[i:i+65000])+b'\n');parts.append(name)
 index={'source_directory':src.name,'tar_bytes':len(raw),'tar_sha256':sha(raw),'gzip_sha256':sha(z),'chunks':parts,'files':items}
 (dst/'COLLECTION.json').write_text(json.dumps(index,indent=2)+'\n')
 print(src.name,len(items),sum(x['logical_bytes'] for x in items),'logical bytes',sum(x['scratch_path_redacted'] for x in items),'paths redacted',len(parts),'archive chunks')
if __name__=='__main__':
 for n,d in [('q0375-reader-a','A'),('q0375-reader-b','B'),('q0375-root-reader','C'),('q0375-retest-a','D'),('q0375-retest-b','E')]:
  if (ROOT/n).exists():collect(ROOT/n,P/'readers'/d)
