from more import *
from panel import panel
import gzip,base64
ix=json.load(open('ARCHIVE.json'));b=gzip.decompress(base64.b64decode(b''.join(pathlib.Path(p).read_bytes().strip()for p in ix['parts'])));assert hashlib.sha256(b).hexdigest()==ix['sha256'];old={(x['family'],x['n']):x for x in map(json.loads,b.splitlines())}
for f,n,d,p in panel():
 a=old.get((f,n));z=capture(d,p,None);z['family']=f;z['n']=n
 if a:
  refs={r['sha256']for r in a['runs']if r['arm']=='old'and r['status']=='complete'}
  z['old_complete_hashes']=sorted(refs);z['same_old_record']=z['sha256']in refs if refs else None
 print(json.dumps(z,ensure_ascii=False),flush=True)
