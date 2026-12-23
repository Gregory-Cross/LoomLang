import pathlib,sys,json,gzip,base64,hashlib
src=pathlib.Path(sys.argv[1]);dst=pathlib.Path(sys.argv[2]);h=lambda b:hashlib.sha256(b).hexdigest()
for e in json.loads((src/'ARCHIVES.json').read_text()):
 c=base64.b64decode(''.join((src/x).read_text() for x in e['chunks']));assert h(c)==e['gzip_sha256']
 raw=gzip.decompress(c);assert len(raw)==e['bytes'] and h(raw)==e['sha256'];p=dst/e['file'];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw);print(e['file'],len(raw),h(raw),"PASS")
