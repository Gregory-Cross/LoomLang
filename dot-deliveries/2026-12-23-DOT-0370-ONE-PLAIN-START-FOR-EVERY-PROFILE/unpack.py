import pathlib,sys,json,base64,lzma,struct,hashlib
D=pathlib.Path(__file__).parent
m=json.loads((D/'RAW-MANIFEST.json').read_text())
chunks=sorted(D.glob('RAW-*.xz.b64')); assert len(chunks)==m['chunks']
binary=b''.join(p.read_bytes() for p in chunks);assert len(binary)==m['base64_bytes']
b=lzma.decompress(base64.b64decode(binary,validate=True));assert len(b)==m['bytes'] and hashlib.sha256(b).hexdigest()==m['sha256']
i=n=0
target=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else None
if target:target.mkdir(exist_ok=False)
while i<len(b):
 h,o,e=struct.unpack_from('>III',b,i);i+=12
 meta=json.loads(b[i:i+h]);i+=h;out=b[i:i+o];i+=o;err=b[i:i+e];i+=e
 assert hashlib.sha256(out).hexdigest()==meta['stdout_sha256'];assert hashlib.sha256(err).hexdigest()==meta['stderr_sha256']
 if target:
  stem=target/(meta['batch']+'--'+meta['id']+'--'+meta['observer'])
  stem.with_suffix('.out').write_bytes(out);stem.with_suffix('.err').write_bytes(err)
 n+=1
assert i==len(b) and n==m['records']
print(n,'whole output/error pairs verified')
