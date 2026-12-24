"""Replay only 150 frozen friendly documents in two bound paper-model interpreters."""
import json,pathlib,copy,hashlib,collections
from count import Count
from alive import Run
D=pathlib.Path(__file__).parent
def classify(end):
 if 'result' in end:return 'return'
 if 'failure' in end:return 'failure'
 if 'stop' in end:
  z=end['stop']
  if isinstance(z,dict):return z.get('axis',z.get('cause','planned')) if z.get('axis')=='live' else 'planned'
  return str(z)
 return str(end)
def measure(d,L):
 doc=copy.deepcopy(d);doc['grant']['L']=L
 a=Run(doc).run();z=Count(doc).run()
 req=[v+c+g for v,c,g,ok in z.checks]
 # Only mathematical/proposed logical values, first max and status. Do not export internal events.
 return dict(requests=req,largest=z.peak,end=classify(z.end),agreement=(a.events==z.events and a.largest==z.peak and a.end==z.end and a.paid==z.paid),last_public=z.end)
rows=[]
for i in range(1,6):
 docs=json.loads((D/f'DOCS-{i:02}.json').read_text());ans=json.loads((D/f'HAND-{i:02}.json').read_text())
 for d,h in zip(docs,ans):
  assert d['start']==h['id'];m=h['largest']
  measures={}
  for kind,L in [('generous',10000),('equal',m),('one_less',m-1),('one_above',m+1)]:
   try:measures[kind]=measure(d,L)
   except (ValueError,KeyError,TypeError,IndexError,RecursionError,Exception) as e:measures[kind]={'error':type(e).__name__}
  g=measures['generous'];eq=measures['equal'];lo=measures['one_less'];hi=measures['one_above']
  agree=all(x.get('agreement') for x in measures.values())
  match= (g.get('requests')==h['requests'] and g.get('largest')==m and g.get('end')==h['at_limit_end'] and eq.get('largest')==m and eq.get('end')==h['at_limit_end'] and hi.get('largest')==m and hi.get('end')==h['above_limit_end'] and lo.get('largest')==h['one_less_largest'] and lo.get('end')==h['one_less_end'])
  rows.append(dict(id=h['id'],family=h['family'],hand=h,model=measures,match=match,models_agree=agree))
for i in range(5):
 (D/f'MODEL-{i+1:02}.json').write_text(json.dumps(rows[i*30:(i+1)*30],separators=(',',':'))+'\n')
print('docs',len(rows),'models agree',sum(r['models_agree'] for r in rows),'hand match',sum(r['match']for r in rows))
for f in range(1,16):
 rr=[r for r in rows if r['family']==f]
 print(f,sum(r['match']for r in rr),sum(r['models_agree']for r in rr), next(((r['id'],r['model']['generous'],r['model']['one_less']) for r in rr if not r['match']),None))
