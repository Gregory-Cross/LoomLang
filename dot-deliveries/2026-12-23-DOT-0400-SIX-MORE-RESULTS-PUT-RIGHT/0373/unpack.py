import pathlib,sys,json,hashlib,base64,lzma
d=pathlib.Path(__file__).parent
out=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else None
if out:out.mkdir(exist_ok=False)
for a in json.loads((d/'ARCHIVES.json').read_text()):
 raw=lzma.decompress(base64.b64decode(b''.join((d/p).read_bytes()for p in a['parts']),validate=True))
 assert len(raw)==a['bytes'] and hashlib.sha256(raw).hexdigest()==a['sha256']
 if out:(out/a['name']).write_bytes(raw)
 print(a['name'],len(raw),a['sha256'])
