"""Verify/recover replay logs from lossless archive chunks."""
import json,base64,gzip,hashlib,pathlib,sys
p=pathlib.Path(__file__).parent
o=pathlib.Path(sys.argv[1]);o.mkdir(exist_ok=False)
for r in json.loads((p/'ARCHIVES.json').read_text()):
 z=base64.b64decode(''.join((p/n).read_text().strip()for n in r['chunks']),validate=True)
 assert hashlib.sha256(z).hexdigest()==r['gzip_sha256']
 b=gzip.decompress(z)
 assert hashlib.sha256(b).hexdigest()==r['sha256'] and len(b)==r['bytes']
 (o/r['file']).write_bytes(b)
print('All replay log archives exactly recovered')
