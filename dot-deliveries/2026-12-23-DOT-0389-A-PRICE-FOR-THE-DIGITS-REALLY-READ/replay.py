import json,gzip,base64,hashlib,pathlib,resource,collections
from panel import draw,oracle,OPS
from PROGRAMS import build
from model_bits import Model as Old,Cut as OldCut
from model_prices import Model as New,Cut as NewCut
resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
p=next(pathlib.Path('../inputs/dot-deliveries').glob('*0381*'));ix=json.load(open(p/'ARCHIVE.json'));b=base64.b64decode(b''.join((p/x).read_bytes().strip() for x in ix['parts']));raw=gzip.decompress(b);assert hashlib.sha256(raw).hexdigest()==ix['sha256']
a=json.loads(raw);bank=base64.b64decode(a['panel.jsonl']);assert hashlib.sha256(bank).hexdigest()==ix['members']['panel.jsonl']['sha256'];old={(r['task'],r['i']):r for r in map(json.loads,bank.splitlines())}
def result(m,v):
 try:out=m.run(v);return {'status':'return','value':str(out),'W':m.W,'C':m.C,'E':m.E,'rows':dict(m.rows)}
 except (OldCut,NewCut) as e:return {'status':'work-cut','row':str(e),'W':m.W,'C':m.C,'E':m.E}
for t,i,n,v in draw():
 q=old[t,i];assert list(v)==q['v'] and n==q['n'];out={'task':t,'i':i,'n':n,'v':v}
 for arm,enabled in [('full',set(OPS)),('none',set())]:
  d=build(t,enabled,n);r=result(Old(d),v);expected=q['arms'][arm]
  assert r['status']=='return' and [r[k] for k in ('W','C','E')]==[expected[k] for k in ('W','C','E')] and r['value']==expected['result'],(t,i,arm,r,expected)
  vals={'old':r}
  for mode in ('tight','simple'):
   m=New(d);m.tariff=mode;z=result(m,v);assert z['status']=='return' and z['value']==r['value'] and z['C']==r['C'] and z['E']==r['E'] and z['W']<=r['W']
   # Ample constructor grant and no schedules; same exact new total W as old cap.
   if mode=='tight':cut=result(Old(d,cap=z['W']),v);assert (cut['status']=='work-cut')==(z['W']<r['W']);vals['old_under_tight_W']=cut
   vals[mode]=z
  assert vals['tight']['W']<=vals['simple']['W']
  out[arm]=vals
 print(json.dumps(out,separators=(',',':')),flush=True)
