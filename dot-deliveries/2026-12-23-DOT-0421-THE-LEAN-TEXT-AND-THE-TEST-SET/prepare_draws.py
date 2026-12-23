"""Use only the bound draws function (do not import blind evaluator or run old commands)."""
import ast,base64,gzip,hashlib,json,random,pathlib,sys
p=pathlib.Path(sys.argv[1]); s=(p/'compare.py').read_text()
tree=ast.parse(s); body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='draws']
assert len(body)==1
env={'random':random};exec(compile(ast.Module(body=body,type_ignores=[]),'bound 0406 draws only','exec'),env)
a=json.loads((p/'ARCHIVE.json').read_text()); payload={}
for r in a:
 b=gzip.decompress(b''.join(base64.b64decode((p/x).read_text()) for x in r['chunks']))
 assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256']
 payload[r['raw']]={(x['start'],x['observer']):x for x in map(json.loads,b.splitlines()) if x['group']=='drawn'}
from itertools import islice
n=0
for d in islice(env['draws'](),2000):
 raw=json.dumps(d,separators=(',',':'),ensure_ascii=False).encode()
 sha=hashlib.sha256(raw).hexdigest()
 row={'start':d['start'],'sha256':sha}
 for o in ['ordinary','linked-exact']:
  x=payload['EXPECTED.jsonl'][d['start'],o]; y=payload['COMPARISON.jsonl'][d['start'],o]
  assert x['input_sha256']==y['input_sha256']==sha and x['rc']==y['actual_rc'] and x['sha256']==y['actual_sha256']
  row[o]={'prior_rc':x['rc'],'prior_sha256':x['sha256']}
 print(json.dumps(row,separators=(',',':'))); n+=1
assert n==2000
