"""Recreate only the supplied work-card generated starts, in a new directory."""
import sys,json,base64,gzip,pathlib,hashlib
d=pathlib.Path(__file__).resolve().parent
out=pathlib.Path(sys.argv[1]);out.mkdir(exist_ok=False)
sha=lambda b:hashlib.sha256(b).hexdigest()
m=json.loads((d/'STARTS-BINDINGS.json').read_text())
z=base64.b64decode((d/'STARTS.gz.b64').read_bytes());assert sha(z)==m['gzip_sha256']
raw=gzip.decompress(z);assert sha(raw)==m['raw_sha256']
for name,x in json.loads(raw).items():
 assert pathlib.PurePath(name).name==name and name.endswith('.json')
 b=x['text'].encode();assert sha(b)==x['sha256']==m['files'][name]['sha256'] and len(b)==x['bytes']==m['files'][name]['bytes']
 (out/name).write_bytes(b)
