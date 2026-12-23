import json,gzip,base64,hashlib,csv,pathlib,io,collections
from suggest import rewrite
p=next(pathlib.Path('../inputs/dot-deliveries').glob('*0365*'));b=next(pathlib.Path('../inputs/dot-deliveries').glob('*0361*'))
ix=json.load(open(p/'SITE-COUNTS-ARCHIVE.json'));z=base64.b64decode(b''.join((p/k['path']).read_bytes() for k in ix['chunks']));assert hashlib.sha256(z).hexdigest()==ix['compressed_sha256'];raw=gzip.decompress(z);assert hashlib.sha256(raw).hexdigest()==ix['sha256'] and len(raw)==ix['bytes']
calls=collections.Counter()
for r in csv.DictReader(io.StringIO(raw.decode()),delimiter='\t'):
 if r['row']=='call.ordinary':calls[r['card'],r['key'],r['definition'],r['site']]+=int(r['E'])
for r in map(json.loads,(p/'PROGRAMS.jsonl').read_text().splitlines()):
 if r['card']!='0361':
  print(json.dumps({'card':r['card'],'key':r['key'],'graph_sha':r['graph_sha'],'old':r['price'],'status':'NOT RUN: exact graph/start not bound; cannot derive rewrite applicability from site counts alone'},separators=(',',':')));continue
 d=json.load(open(b/r['graph']));g=d['program'];assert hashlib.sha256(json.dumps(g,sort_keys=True,separators=(',',':')).encode()).hexdigest()==r['graph_sha']
 new,ls,kept=rewrite(g)
 saving=sum(q['W']*calls[r['card'],r['key'],q['def'],q['site']] for q in kept)
 print(json.dumps({'card':r['card'],'key':r['key'],'graph_sha':r['graph_sha'],'old':r['price'],'static_suggestions':len(ls),'selected':len(kept),'forecast':[r['price'][0]-saving,r['price'][1]],'saving':saving,'status':'source matched and historical site ledger exact; author native replay separately'},separators=(',',':')))
