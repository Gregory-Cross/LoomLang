"""Preserve large journals as lossless base64 gzip shards; never destroy source evidence."""
import pathlib,json,hashlib,gzip,base64,shutil
P=pathlib.Path(__file__).resolve().parent;Q=P.parent;RAW=Q/'raw-audit';RAW.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
names=['FIXTURES.jsonl','BASELINE.jsonl','CAMPAIGN.jsonl','DISPOSITIONS.json','TARGETED-RESULTS.jsonl','READER-ARCHIVE-WITNESSES.jsonl']
if (P/'COVER-RECORDS.jsonl').exists() and (P/'COVER-RECORDS.jsonl').stat().st_size>100000:names+=['COVER-RECORDS.jsonl']
a=[]
for n in names:
 src=P/n
 if not src.exists():continue
 b=src.read_bytes();assert b'/workspace/scratch/' not in b and b'C:\\Users\\grego' not in b
 z=gzip.compress(b,mtime=0);s=base64.b64encode(z);parts=[]
 for i in range(0,len(s),80000):
  f=P/(n+'.%03d.gz.b64'%(i//80000));f.write_bytes(s[i:i+80000]);parts.append(dict(path=f.name,bytes=f.stat().st_size,sha256=sha(f.read_bytes())))
 raw=gzip.decompress(base64.b64decode(b''.join((P/x['path']).read_bytes()for x in parts)));assert raw==b
 a.append(dict(path=n,raw_bytes=len(b),raw_sha256=sha(b),gzip_bytes=len(z),gzip_sha256=sha(z),parts=parts))
 shutil.move(str(src),str(RAW/n))
(P/'ARCHIVE.json').write_text(json.dumps(a,indent=2)+'\n')
print('archived',len(a),'raw bytes',sum(x['raw_bytes']for x in a),'parts',sum(len(x['parts'])for x in a))
