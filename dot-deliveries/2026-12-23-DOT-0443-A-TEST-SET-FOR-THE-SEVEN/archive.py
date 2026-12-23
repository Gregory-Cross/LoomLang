"""Pack exact raw files into lossless ASCII archive; unpack separately in a fresh directory."""
import pathlib,sys,json,hashlib,gzip,base64
d=pathlib.Path(sys.argv[1]);mode=sys.argv[2]
def sha(b):return hashlib.sha256(b).hexdigest()
if mode=='pack':
 paths=[d/n for n in ('BANK.json','MUTATION-MATRIX.json','SENTENCES.jsonl','MINIMUM-SENTENCES.jsonl','PANEL-POLICY.jsonl')]
 paths+=sorted((d/'set/records').glob('*.jsonl'))+sorted((d/'minimum-set/records').glob('*.jsonl'))
 groups=[paths[:5],paths[5:]]
 manifest=[]
 for j,group in enumerate(groups):
  entries=[]
  for p in group:
   b=p.read_bytes();entries.append({'path':p.relative_to(d).as_posix(),'sha256':sha(b),'bytes':len(b),'data':base64.b64encode(b).decode()})
  raw=json.dumps(entries,separators=(',',':')).encode();z=gzip.compress(raw,mtime=0);enc=base64.b64encode(z).decode()
  parts=[]
  for k in range(0,len(enc),120000):
   name=f'ARCHIVE-{j}-{k//120000:03}.gz.b64';b=(enc[k:k+120000]+'\n').encode();(d/name).write_bytes(b);parts.append({'name':name,'sha256':sha(b),'bytes':len(b)})
  assert gzip.decompress(base64.b64decode(''.join((d/x['name']).read_text() for x in parts)))==raw
  manifest.append({'raw_sha256':sha(raw),'raw_bytes':len(raw),'gzip_sha256':sha(z),'parts':parts,'files':[{k:v for k,v in x.items() if k!='data'}for x in entries]})
 (d/'ARCHIVES.json').write_text(json.dumps(manifest,indent=2)+'\n')
 # Delete only our own exact redundant delivery copies after successful reconstruction.
 for p in paths:p.unlink()
 print('archived',len(paths),'files into',sum(len(m['parts'])for m in manifest),'shards')
elif mode=='unpack':
 dest=pathlib.Path(sys.argv[3]);assert not dest.exists()
 dest.mkdir()
 for group in json.loads((d/'ARCHIVES.json').read_text()):
  pieces=[]
  for x in group['parts']:
   b=(d/x['name']).read_bytes();assert sha(b)==x['sha256'] and len(b)==x['bytes'];pieces.append(b)
  z=base64.b64decode(b''.join(pieces));assert sha(z)==group['gzip_sha256']
  raw=gzip.decompress(z);assert sha(raw)==group['raw_sha256'] and len(raw)==group['raw_bytes']
  es=json.loads(raw);assert len(es)==len(group['files'])
  for x,f in zip(es,group['files']):
   assert {k:v for k,v in x.items()if k!='data'}==f
   p=pathlib.PurePosixPath(x['path']);assert not p.is_absolute() and '..' not in p.parts
   b=base64.b64decode(x['data']);assert sha(b)==x['sha256'] and len(b)==x['bytes']
   target=dest/p;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
 print('exact unpack success')
