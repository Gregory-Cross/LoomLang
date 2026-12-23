import pathlib,json,gzip,base64,hashlib,resource,sys
from panel import draw,oracle,arms,run,OPS
from PROGRAMS import build
from model_bits import Model,Cut
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
ix=json.load(open('ARCHIVE.json'));raw=gzip.decompress(base64.b64decode(b''.join(pathlib.Path(x).read_bytes().strip()for x in ix['parts'])));assert hashlib.sha256(raw).hexdigest()==ix['sha256']
bank=json.loads(raw)
mode=sys.argv[1];name='panel.jsonl'if mode=='main'else'supplement.jsonl';data=base64.b64decode(bank[name]);assert hashlib.sha256(data).hexdigest()==ix['members'][name]['sha256']
if mode=='main':
 rows={(a['task'],a['i']):a for a in map(json.loads,data.splitlines())}
 for t,i,n,v in draw():
  expected=rows[t,i];assert expected['n']==n and expected['v']==list(v)
  for arm,en in arms():
   _,got=run(t,i,n,v,arm,en);assert got==expected['arms'][arm],(t,i,arm)
  print(json.dumps(dict(task=t,i=i,arms=7,match=True)),flush=True)
else:
 rows={(a['task'],a['i'],a['operation']):a for a in map(json.loads,data.splitlines())}
 for t,i,n,v in draw():
  for op in ('and','or','xor'):
   m=Model(build(t,set(OPS)-{op},n,True))
   try:status='match'if m.run(v)==oracle(t,n,v)else'difference'
   except Cut:status='model-cap'
   a=rows[t,i,op];assert [status,m.W,m.C,m.E]==[a[k]for k in ('status','W','C','E')]
  print(json.dumps(dict(task=t,i=i,arms=3,match=True)),flush=True)
