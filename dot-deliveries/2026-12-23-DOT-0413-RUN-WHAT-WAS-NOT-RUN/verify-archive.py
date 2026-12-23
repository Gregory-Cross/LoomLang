import pathlib,hashlib,json,base64,gzip,tarfile,io
p=pathlib.Path(__file__).parent
def sha(b):return hashlib.sha256(b).hexdigest()
for r in json.loads((p/'ARCHIVE.json').read_text()):
 z=base64.b64decode(''.join((p/n).read_text().strip()for n in r['chunks']),validate=True);assert sha(z)==r['gzip_sha256']
 b=gzip.decompress(z);assert len(b)==r['raw_bytes']and sha(b)==r['raw_sha256']
 if r['files']is not None:
  with tarfile.open(fileobj=io.BytesIO(b))as t:
   for f in r['files']:
    m=t.getmember(f['path']);assert m.isfile()
    raw=t.extractfile(m).read();assert len(raw)==f['bytes']and sha(raw)==f['sha256']
 print(r['name'],'exact',r['raw_sha256'])
