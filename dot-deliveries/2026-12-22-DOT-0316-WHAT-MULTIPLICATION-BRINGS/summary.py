from collections import Counter,defaultdict
from pathlib import Path
import json
D=Path(__file__).resolve().parent
def rows(pat):return [json.loads(l) for p in sorted(D.glob(pat)) for l in p.read_text().splitlines()]
ps=rows('panel-*.jsonl')
print('PANEL',len(ps))
for k in ['integer','fraction','system','polynomial']:
 x=[r for r in ps if r['kind']==k];good=[r for r in x if all(r[a].get('match') and r[a].get('prior_price_match',True) for a in ['old','new'])]
 print(k,'total',len(x),'both match',len(good),'old price prior match',sum(r['old'].get('prior_price_match',False) for r in x),'prior rows',sum(r['prior'] is not None for r in x))
 print('  invoices old/new',*[list(map(sum,zip(*(r[a]['price'] for r in good)))) if good else [] for a in ['old','new']])
 for i,n in enumerate(['W','C','E']):
    print(n,'new <,=,>',sum(r['new']['price'][i]<r['old']['price'][i] for r in good),sum(r['new']['price'][i]==r['old']['price'][i] for r in good),sum(r['new']['price'][i]>r['old']['price'][i] for r in good))
 for r in x:
  if r not in good:print('  NONPASS',r['key'],r['old'].get('incomplete'),r['new'].get('incomplete'),r['old'].get('match'),r['new'].get('match'),r['old'].get('prior_price_match'))
cs=rows('curves-*.jsonl')
print('CURVES',len(cs))
for r in cs:
 print(r['kind'],r['key'],r['old'].get('price',r['old'].get('incomplete')),r['new'].get('price',r['new'].get('incomplete')))
for k in ['fraction','system','polynomial']:
 x=[r for r in cs if r['kind']==k]
 for arm in ['old','new']:
    good=[r for r in x if r[arm].get('match') and r[arm]['price'][0]<=10000000]
    print('ENVELOPE',k,arm,'largest sampled',good[-1]['key'] if good else None,good[-1][arm]['price'] if good else None)
gs=rows('gcd-[0-9]*.jsonl')
print('GCD',len(gs),'match',sum(r['match'] for r in gs))
by={(r['width'],r['family'],r['arm']):r for r in gs}
for w,f in sorted({(r['width'],r['family']) for r in gs}):
 a,b=by[w,f,0],by[w,f,1];print(w,f,a['price'],b['price'],'division' if a['price'][0]<b['price'][0] else 'shift' if b['price'][0]<a['price'][0] else 'tie')
n=rows('NATIVE-RUNS-*.jsonl')
print('NATIVE total',len(n),'pass',sum(r['passed'] for r in n),Counter((r['arm'],r['outcome']) for r in n))
for r in n:
 if not r['passed']:print('native nonpass',r['kind'],r['key'],r['arm'],r['outcome'],r.get('incomplete'),r.get('exit'))
