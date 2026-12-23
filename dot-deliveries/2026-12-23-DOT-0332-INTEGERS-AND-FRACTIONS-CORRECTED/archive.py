"""Stream archive exact started JSON documents and split compressed evidence without private paths."""
from library import *
import lzma,gzip,hashlib,base64,json,shutil
D=Path(__file__).resolve().parent;out=D.parent/'delivery';arc=out/'archives';arc.mkdir(exist_ok=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
docs={};records=[]
for f in ['predictions.jsonl','topup-predictions.jsonl','confirm-predictions.jsonl']:
 records.extend(json.loads(x) for x in (D/f).read_text().splitlines())
assert len(records)==4933==len({x['key'] for x in records})
h=hashlib.sha256();total=0
packfile=D/'START-DOCUMENTS.jsonl.xz'
with lzma.open(packfile,'wb',preset=3) as zf:
 for r in records:
  kind,var=r['kind'],r.get('variant','F')
  k=(kind,var)
  if k not in docs:docs[k]=json.loads((D/f'{kind}-{var}.json').read_bytes())
  raw=encode(make_start(docs[k],unpack(r['cmd']),r['W'],r['C'],r['key'],kind,var))
  assert len(raw)==r['bytes'] and sha(raw)==r['sha256']
  zf.write(raw);h.update(raw);total+=len(raw)
h2=hashlib.sha256();n=0
with lzma.open(packfile,'rb') as zf:
 for line,r in zip(zf,records,strict=True):
  assert len(line)==r['bytes'] and sha(line)==r['sha256'];h2.update(line);n+=1
assert n==len(records) and h.digest()==h2.digest()
manifest=[]
def chunks(name,raw_length,raw_sha,compressed,algorithm):
 parts=[]
 for i in range(0,len(compressed),87000):
  b=compressed[i:i+87000];encoded=base64.b64encode(b)+b'\n';target=arc/f'{name}.{i//87000:03}.{algorithm}.b64';target.write_bytes(encoded);assert len(encoded)<=120000
  parts.append(dict(path=target.relative_to(out).as_posix(),bytes=len(encoded),sha256=sha(encoded),decoded_sha256=sha(b)))
 assert b''.join(base64.b64decode((out/r['path']).read_bytes()) for r in parts)==compressed
 manifest.append(dict(name=name,compression=algorithm,uncompressed_bytes=raw_length,uncompressed_sha256=raw_sha,compressed_bytes=len(compressed),compressed_sha256=sha(compressed),parts=parts))
chunks('START-DOCUMENTS.jsonl',total,h.hexdigest(),packfile.read_bytes(),'xz')
print('exact starts reconstructed and compressed',n,total,packfile.stat().st_size,flush=True)
names=['bank.jsonl','predictions.jsonl','native-results.jsonl','topup-bank.jsonl','topup-predictions.jsonl','native-extra.jsonl','confirm-predictions.jsonl','confirm-native.jsonl','historical-repriced.jsonl','price-studies.json','price-sums.json','direct-fraction-prices.jsonl','common-factor-extra.json','exploratory-swap-counterexamples.jsonl']
for name in names:
 b=(D/name).read_bytes();c=gzip.compress(b,compresslevel=9,mtime=0);assert gzip.decompress(c)==b
 chunks(name,len(b),sha(b),c,'gz')
(out/'ARCHIVES.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('archives',len(manifest),sum(len(m['parts']) for m in manifest),flush=True)
