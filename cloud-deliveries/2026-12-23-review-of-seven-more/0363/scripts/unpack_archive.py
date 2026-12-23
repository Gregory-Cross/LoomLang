import json,sys,base64,gzip,hashlib,pathlib
s=pathlib.Path(sys.argv[1]);o=pathlib.Path(sys.argv[2])
for r in json.loads((s/'ARCHIVE.json').read_text())['files']:
    b=gzip.decompress(b''.join(base64.b64decode((s/c['path']).read_bytes()) for c in r['chunks']))
    assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'],r['path']
    q=o/r['path'];q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(b)
print('ok')
