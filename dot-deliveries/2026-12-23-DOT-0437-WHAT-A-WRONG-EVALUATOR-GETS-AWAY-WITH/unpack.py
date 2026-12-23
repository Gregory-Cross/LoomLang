"""Reconstruct original exact journals into a fresh directory."""
import pathlib,json,hashlib,gzip,base64,sys
P=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]);out.mkdir(exist_ok=False)
def sha(b):return hashlib.sha256(b).hexdigest()
for x in json.loads((P/'ARCHIVE.json').read_text()):
 s=b''
 for t in x['parts']:
  b=(P/t['path']).read_bytes();assert len(b)==t['bytes']and sha(b)==t['sha256'];s+=b
 z=base64.b64decode(s);assert sha(z)==x['gzip_sha256'];b=gzip.decompress(z);assert len(b)==x['raw_bytes']and sha(b)==x['raw_sha256'];(out/x['path']).write_bytes(b)
