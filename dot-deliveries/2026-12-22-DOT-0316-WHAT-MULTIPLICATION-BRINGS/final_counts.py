from pathlib import Path
import json,collections
D=Path(__file__).resolve().parent
def rows(pat):
 return [json.loads(l) for p in sorted(D.glob(pat)) for l in p.read_text().splitlines()]
p=rows('panel-*.jsonl');c=rows('curves-*.jsonl');g=rows('gcd-[0-9]*.jsonl');a=rows('NATIVE-RUNS-*.jsonl');b=rows('CONTINUATION-RUNS-*.jsonl')
key=lambda r:(r['kind'],r['key'])
actual={}
for r in a+b:
 if r['arm']=='new':
  k=key(r);assert k not in actual,k;actual[k]=r
priority=rows('PRIORITY-RUNS-*.jsonl')
for r in priority:
 k=key(r);assert actual[k]['outcome']=='NOT RUN-budget';actual[k]=r
print('PRIORITY',len(priority),sum(x['passed'] for x in priority),collections.Counter(x['outcome'] for x in priority))
for label,data in [('panel',p),('curves',c),('gcd',[dict(kind='gcd',**r) for r in g])]:
 for kind in sorted({r['kind'] for r in data}):
  x=[r for r in data if r['kind']==kind];counter=collections.Counter()
  for r in x:
   y=actual.get(key(r))
   if y is None:counter['pending']+=1;continue
   if y['passed']:
    m=r['new'] if label!='gcd' else r
    assert y.get('doc_sha',y.get('doc_sha256'))==m['sha256']
    counter['pass']+=1
   else:counter[y['outcome']]+=1
  print(label,kind,len(x),dict(counter))
print('initial',len(a),'passes',sum(r['passed'] for r in a),'continuation',len(b),'passes',sum(r['passed'] for r in b),collections.Counter(r['outcome'] for r in b))
for r in a+b+priority:
 if not r['passed'] and not r['outcome'].startswith('NOT RUN'):print('NONPASS',r['kind'],r['key'],r['arm'],r['outcome'],r.get('incomplete'),r.get('exit'))
r=rows('SYSTEM-REFINEMENT.jsonl')
print('refinement',len(r))
for arm in ['old','new']:
 x=[r0 for r0 in r if r0[arm].get('match') and r0[arm]['price'][0]<=10000000]
 if x:print(arm,'highest bracket',x[-1]['key'],x[-1][arm]['price'])
