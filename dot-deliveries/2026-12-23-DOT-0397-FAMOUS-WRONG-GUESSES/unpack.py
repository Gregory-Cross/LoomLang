import sys,pathlib,json,hashlib,base64,lzma
P=pathlib.Path(sys.argv[1]);O=pathlib.Path(sys.argv[2]);O.mkdir(exist_ok=True)
for x in json.loads((P/'ARCHIVES.json').read_text()):
 if x.get('encoding')=='plain concatenation':b=b''.join((P/p).read_bytes()for p in x['parts'])
 else:
  z=base64.b64decode(''.join((P/p).read_text()for p in x['parts']))
  assert len(z)==x['xz_bytes'] and hashlib.sha256(z).hexdigest()==x['xz_sha256'];b=lzma.decompress(z)
 assert len(b)==x['raw_bytes'] and hashlib.sha256(b).hexdigest()==x['raw_sha256'];(O/x['file']).write_bytes(b)
