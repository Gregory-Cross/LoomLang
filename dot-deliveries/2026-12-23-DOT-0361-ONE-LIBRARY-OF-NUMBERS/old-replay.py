import pathlib,sys,json,base64,gzip,lzma,hashlib,io
q=pathlib.Path(sys.argv[1]);d=q/'delivery';p=next((q/'inputs').rglob('2026-12-23-DOT-0332-INTEGERS-AND-FRACTIONS-CORRECTED'));sys.path.insert(0,str(p))
import library as lib
sys.setrecursionlimit(30000)
manifest=json.loads((p/'ARCHIVES.json').read_text())
def stream(a):
 data=b''.join(base64.b64decode((p/x['path']).read_bytes()) for x in a['parts'])
 assert len(data)==a['compressed_bytes'] and hashlib.sha256(data).hexdigest()==a['compressed_sha256']
 return gzip.GzipFile(fileobj=io.BytesIO(data)) if a['compression']=='gz' else lzma.LZMAFile(io.BytesIO(data))
pred=[]
for a in manifest:
 if a['name'] in ('predictions.jsonl','topup-predictions.jsonl','confirm-predictions.jsonl'):
  with stream(a) as f:b=f.read()
  assert len(b)==a['uncompressed_bytes'] and hashlib.sha256(b).hexdigest()==a['uncompressed_sha256']
  pred.extend(map(json.loads,b.splitlines()))
print('predictions',len(pred),file=sys.stderr)
a=next(a for a in manifest if a['name']=='START-DOCUMENTS.jsonl')
hh=hashlib.sha256();size=0;count=0
with stream(a) as f:
 for ln in f:
  hh.update(ln);size+=len(ln)
  # archive is ordered aligned one exact start per prediction line
  assert hashlib.sha256(ln).hexdigest()==pred[count]['sha256'],count
  count+=1
assert count==len(pred) and size==a['uncompressed_bytes'] and hh.hexdigest()==a['uncompressed_sha256']
print('exact archived start bytes',size,'count',count,file=sys.stderr)
doc=json.loads((d/'LIBRARY.json').read_text())
cache={}
for row in pred:
 v=row.get('variant','F');kind=row['kind'];cmd=lib.unpack(row['cmd'])
 if v=='F':
  use=doc;entry='main' if kind=='integer' else 'frac_z_main'
 else:
  key=(kind,v)
  if key not in cache:cache[key]=json.loads((p/f'{kind}-{v}.json').read_text())
  use=cache[key];entry='main'
 meter=lib.Meter(use);meter.cap=500000;meter.pay('entry',1,0)
 try:out=meter.call(entry,[cmd])
 except RuntimeError as e: print(json.dumps(dict(key=row['key'],variant=v,cap=str(e))));continue
 exact=lib.pack(out)==row['expected'] and [meter.W,meter.C,meter.E]==[row['W'],row['C'],row['E']]
 print(json.dumps(dict(key=row['key'],variant=v,kind=kind,exact=exact,W=meter.W,C=meter.C,E=meter.E,shown=lib.display(out)),ensure_ascii=False),flush=True)
