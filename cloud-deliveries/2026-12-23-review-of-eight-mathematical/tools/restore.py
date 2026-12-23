import json,gzip,base64,hashlib,sys,pathlib
for d in map(pathlib.Path,sys.argv[1:]):
    A=json.loads((d/'ARCHIVE.json').read_text())
    for r in A['files']:
        b=gzip.decompress(b''.join(base64.b64decode((d/c['path']).read_bytes()) for c in r['chunks']))
        assert hashlib.sha256(b).hexdigest()==r['sha256']; q=d/'restored'/r['path']; assert '..' not in r['path']; q.parent.mkdir(parents=True,exist_ok=True); q.write_bytes(b)
    print(d.name,[ (r['path'],r['bytes']) for r in A['files']][:12])
