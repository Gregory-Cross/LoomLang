import pathlib,json,hashlib,gzip,base64,tarfile,io,sys
p=pathlib.Path(__file__).parent;o=pathlib.Path(sys.argv[1]);o.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
for r in json.loads((p/'ARCHIVE.json').read_text()):
 z=base64.b64decode(''.join((p/k).read_text().strip()for k in r['chunks']),validate=True);assert sha(z)==r['gzip_sha256']
 b=gzip.decompress(z);assert sha(b)==r['raw_sha256']
 f=o/r['family'];f.mkdir()
 with tarfile.open(fileobj=io.BytesIO(b))as t:
  for row in r['files']:
   name=row['path'];assert pathlib.Path(name).name==name
   m=t.getmember(name);assert m.isfile()
   data=t.extractfile(m).read();assert len(data)==row['bytes']and sha(data)==row['sha256']
   (f/name).write_bytes(data)
print('both complete archives verified')
