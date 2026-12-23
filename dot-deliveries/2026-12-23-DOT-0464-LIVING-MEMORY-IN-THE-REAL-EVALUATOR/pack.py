import pathlib,gzip,base64,hashlib,json,sys
d=pathlib.Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
if len(sys.argv)>1:
 out=pathlib.Path(sys.argv[1]);out.mkdir(exist_ok=True)
 for m in json.loads((d/'LEDGER-ARCHIVES.json').read_text()):
  parts=[]
  for x in m['parts']:
   b=(d/x['path']).read_bytes();assert sha(b)==x['sha256'] and len(b)==x['bytes'];parts.append(b)
  z=base64.b64decode(b''.join(parts));assert sha(z)==m['gzip_sha256']
  raw=gzip.decompress(z);assert len(raw)==m['bytes'] and sha(raw)==m['sha256'];(out/m['path']).write_bytes(raw)
else:
 manifest=[]
 for name in ('PANEL-TRANSLATOR-R0.jsonl','PANEL.jsonl','BRANCH-CONTROLS.jsonl'):
  p=d/name;raw=p.read_bytes();z=gzip.compress(raw,mtime=0);b=base64.b64encode(z);parts=[]
  for i in range(0,len(b),48000):
   part=b[i:i+48000];fn=f'{name}.gz.b64.{i//48000:03}';(d/fn).write_bytes(part);parts.append({'path':fn,'sha256':sha(part),'bytes':len(part)})
  assert gzip.decompress(base64.b64decode(b''.join((d/x['path']).read_bytes() for x in parts)))==raw
  manifest.append({'path':name,'bytes':len(raw),'sha256':sha(raw),'gzip_sha256':sha(z),'parts':parts})
  p.unlink()
 (d/'LEDGER-ARCHIVES.json').write_text(json.dumps(manifest,indent=2)+'\n')
