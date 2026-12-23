from pathlib import Path
import gzip,base64,json,hashlib,shutil
Q=Path(__file__).resolve().parents[1];W=Q/'work';D=Q/'delivery';A=D/'archive';A.mkdir(exist_ok=True)
S=lambda b:hashlib.sha256(b).hexdigest()
for n in ['positive.py','analysis_more.py','bank.py','package.py']:
 shutil.copy(W/n,D/n)
archives={}
for n in ['requests.jsonl','index.jsonl','positive.jsonl','positive-analysis.jsonl','supplement-native.jsonl','analysis-native.jsonl']:
 raw=(W/n).read_bytes();z=gzip.compress(raw,mtime=0);parts=[]
 for i in range(0,len(z),75000):
  p=A/f'{n}.{i//75000:03}.gz.b64';b=base64.b64encode(z[i:i+75000])+b'\n';p.write_bytes(b);parts.append({'path':p.relative_to(D).as_posix(),'sha256':S(b),'bytes':len(b)})
 assert gzip.decompress(b''.join(base64.b64decode((D/x['path']).read_bytes()) for x in parts))==raw
 archives[n]={'raw_sha256':S(raw),'raw_bytes':len(raw),'rows':raw.count(b'\n'),'gzip_sha256':S(z),'gzip_bytes':len(z),'chunks':parts}
(D/'ARCHIVE-INDEX.json').write_text(json.dumps(archives,indent=2)+'\n')
print([(k,x['raw_bytes'],x['gzip_bytes']) for k,x in archives.items()])
