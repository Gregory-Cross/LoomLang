import json,pathlib,collections
D=pathlib.Path(__file__).resolve().parent
rows=list(map(json.loads,open(D/'ACTUAL.jsonl')))
def shown(x):
 return '⟨'+','.join(map(shown,x))+'⟩' if isinstance(x,list) else str(x)
def oracle(row):return row['expected'][0]+'.0('+shown(row['expected'][1])+')'
print('rows',len(rows),'exact',sum(r.get('equal',False) for r in rows),'reference expected',sum(r.get('ref',{}).get('result')==oracle(r) for r in rows))
by={}
for r in rows:
 by.setdefault(r['name'],{})[r['form']]=r
 print(r['name'],r['form'],r.get('ref',{}).get('result'),r.get('ref',{}).get('cost'),r.get('ref',{}).get('seconds'),r.get('ref',{}).get('bytes'),r.get('native',{}).get('seconds'),r.get('equal'))
print('Price comparisons:')
for n,d in by.items():
 if set(d)=={'before','after'}:
  a=d['after']['ref'];b=d['before']['ref']
  if a['result']==b['result'] and a['result'] is not None:print(n,b['cost'],a['cost'])
