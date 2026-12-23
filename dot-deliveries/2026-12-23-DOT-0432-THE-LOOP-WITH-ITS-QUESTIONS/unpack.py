import json,hashlib,gzip,base64,pathlib,sys
p=pathlib.Path(__file__).resolve().parent;r=pathlib.Path(sys.argv[1]);r.mkdir(exist_ok=True)
def sha(b):return hashlib.sha256(b).hexdigest()
for f in json.loads((p/'ARCHIVES.json').read_text()):
 parts=[]
 for x in f['parts']:
  b=(p/x['path']).read_bytes();assert sha(b)==x['sha256'] and len(b)==x['bytes'];parts.append(b)
 b=gzip.decompress(base64.b64decode(b''.join(parts)));assert sha(b)==f['sha256'] and len(b)==f['bytes'] and len(b.splitlines())==f['lines'];(r/f['path']).write_bytes(b)
print('all raw evidence restored')
