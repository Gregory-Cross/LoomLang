import json,base64,pathlib,gzip,hashlib,sys
q=pathlib.Path(sys.argv[1]);out=q/'delivery';S=json.loads((out/'minimum-set/expected.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
for pol,tag in [('R+1','R-plus-one'),('2(max+1)','two-max-plus-one')]:
 dest=out/'minimum-set'/tag;dest.mkdir(exist_ok=True);expected=[];rawrows=[]
 for x in S:
  name=x['document'].removesuffix('.json');d=(out/'minimum-set/documents'/x['document']).read_bytes();assert sha(d)==x['sha256'];e={'name':name,'document':sha(d),'answers':{}}
  for r in x['records']:
   if r['policy']!=pol:continue
   b=(out/'minimum-set/records'/r['file']).read_bytes();assert sha(b)==r['sha256']
   ending='pre-entry' if not b else 'stop' if 'stop' in json.loads(b.splitlines()[-1]).get('projection',{}) else 'return'
   e['answers'][r['observer']]={'exit':r['exit'],'sha256':r['sha256'],'ending':ending}
   rawrows.append(json.dumps([name,r['observer'],b.decode()],ensure_ascii=False,separators=(',',':'))+'\n')
  expected.append(e)
 (dest/'expected.jsonl').write_text(''.join(json.dumps(x,separators=(',',':'),sort_keys=True)+'\n' for x in expected))
 raw=''.join(rawrows).encode();z=gzip.compress(raw,mtime=0);(dest/'records.jsonl.gz.b64').write_text(base64.b64encode(z).decode()+'\n')
 (dest/'records-binding.json').write_text(json.dumps({'raw_sha256':sha(raw),'raw_bytes':len(raw),'gzip_sha256':sha(z),'gzip_bytes':len(z)},indent=2)+'\n')
 # Smoke test exact historical tuple archive shape and expected rows against the prepared documents.
 archive={tuple(x[:2]):x[2].encode() for x in map(json.loads,gzip.decompress(base64.b64decode((dest/'records.jsonl.gz.b64').read_text())).splitlines())}
 for x in expected:
  for o,a in x['answers'].items():assert sha(archive[x['name'],o])==a['sha256']
 print(tag,len(expected),len(archive),'archive/expected SHA matches')
