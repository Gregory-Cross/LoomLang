from pathlib import Path
import gzip,base64,hashlib,json,tarfile,io,shutil
P=Path(__file__).parent;Q=P.parent;R=next((Q/'inputs/dot-deliveries').glob('*0388*'))
def sha(b):return hashlib.sha256(b).hexdigest()
a={x['name']:x for x in json.loads((R/'ARCHIVE-INDEX.json').read_bytes())}
def decode(n):
 x=a[n];z=b''.join(base64.b64decode((R/p).read_bytes()) for p in x['parts']);assert sha(z)==x['gzip_sha256'];b=gzip.decompress(z);assert len(b)==x['raw_bytes'] and sha(b)==x['raw_sha256'];return b
r=[x for x in map(json.loads,decode('RESULTS.jsonl').splitlines()) if x['key']=='bound-first' and x['observer']=='ordinary'][0]
with tarfile.open(fileobj=io.BytesIO(decode('captures.tar'))) as t:
 m={x['path']:x for x in a['captures.tar']['members']}
 chunks=[]
 for x in r['record']['parts']:
  k='captures/'+x;b=t.extractfile(k).read();assert sha(b)==m[k]['sha256'] and len(b)==m[k]['bytes'];chunks.append(base64.b64decode(b))
 z=b''.join(chunks);assert sha(z)==r['record']['gz_sha256'];raw=gzip.decompress(z);assert sha(raw)==r['record']['sha256']
out=Q/'visitor-command-test';out.mkdir(exist_ok=True);clone=out/'LoomLang';clone.mkdir(exist_ok=True);(clone/'docs/start').mkdir(parents=True,exist_ok=True)
shutil.copyfile(P/'pages/docs/start/read_record.py',clone/'docs/start/read_record.py')
record=out/'loom-linux';record.mkdir(exist_ok=True);(record/'record.jsonl').write_bytes(raw)
print('historical raw',sha(raw),len(raw))
# exact record helper invocation from final page, no current evaluator.
