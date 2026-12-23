import json,gzip,base64,hashlib,pathlib,resource,collections
from panel import draw,OPS
from PROGRAMS import build
from model_r1 import Model,Cut
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
p=pathlib.Path('.');ix=json.load(open(p/'ARCHIVE.json'));raw=gzip.decompress(base64.b64decode(b''.join((p/x).read_bytes().strip()for x in ix['parts'])));assert hashlib.sha256(raw).hexdigest()==ix['sha256']
b=base64.b64decode(json.loads(raw)['REPLAY.jsonl']);assert hashlib.sha256(b).hexdigest()==ix['members']['REPLAY.jsonl']['sha256']
prior={(r['task'],r['i']):r for r in map(json.loads,b.splitlines())}
def result(m,v):
 try:out=m.run(v);return dict(status='return',value=str(out),W=m.W,C=m.C,E=m.E,rows=dict(m.rows))
 except Cut as e:return dict(status='work-cut',row=str(e),W=m.W,C=m.C,E=m.E)
for t,i,n,v in draw():
 r=prior[t,i];assert n==r['n'] and list(v)==r['v']
 out=dict(task=t,i=i,n=n,v=v)
 for arm,enabled in [('full',set(OPS)),('none',set())]:
  d=build(t,enabled,n);o=r[arm]['old'];vals={}
  for mode in ('old','tight','simple','reviewer','reviewer-half'):
   m=Model(d);m.tariff=mode.removesuffix('-half');m.half_short=mode.endswith('-half');z=result(m,v)
   assert z['status']=='return' and [z[k]for k in ('value','C','E')]==[o[k]for k in ('value','C','E')],(t,i,mode,z,o)
   if mode in ('old','tight','simple'):assert z['W']==r[arm][mode]['W']
   vals[mode]=z
  assert vals['reviewer-half']['W']<=vals['reviewer']['W']<=o['W']
  out[arm]=vals
 print(json.dumps(out,separators=(',',':')),flush=True)
