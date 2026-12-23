import pathlib,json,hashlib,gzip,base64,sys
p=pathlib.Path(__file__).resolve().parent
r=json.load(open(p/'RUNS-BINDING.json'))
z=b''.join(base64.b64decode((p/a).read_bytes()) for a in r['chunks'])
assert hashlib.sha256(z).hexdigest()==r['gzip_sha256']
b=gzip.decompress(z); assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
if len(sys.argv)!=2:print('pass output file path (fresh scratch)');sys.exit(1)
out=pathlib.Path(sys.argv[1])
with out.open('xb') as f:f.write(b)
print('verified',len(b),'bytes')
