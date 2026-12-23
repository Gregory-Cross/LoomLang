from checker import fields,make_program
import json,pathlib,base64,gzip,hashlib
P=pathlib.Path(__file__).parent
fs=json.load(open(P/'CERTIFICATES.json'))+json.load(open(P/'PRICE-FAMILIES.json'))
for f in fs:
 g,c,e=make_program(f);M=len(g['definitions']['main']['sites']);L=len(fields(f));H=len(e);S=sum(len(x[0]) for x in e)
 assert all(len(x[0])==len(x[1]) for x in e)
 assert M==22+9*L+5*H+4*S,(f['name'],M,L,H,S)
 print(f["name"],f["degree"],f["claimdegree"],'lanes',L,'checks',H,'scalar-sum',S,'sites',M)
binding=json.load(open(P/'RUNS-BINDING.json')); packed=b''.join(base64.b64decode((P/x).read_bytes()) for x in binding['chunks']); assert hashlib.sha256(packed).hexdigest()==binding['gzip_sha256']; raw=gzip.decompress(packed); assert len(raw)==binding['bytes'] and hashlib.sha256(raw).hexdigest()==binding['sha256']; rows=[json.loads(x) for x in raw.splitlines()]
assert all(r['bound_ok'] for r in rows)
assert all(r['events']<=r['sites']+1 for r in rows)
print('all',len(rows),'within W,C and event bounds')
for r in rows:
 if r['kind']=='price':
  print(r['start'],r['sites'],r['b'],r['paid'],[r['boundW'],r['boundC']],r['events'])
