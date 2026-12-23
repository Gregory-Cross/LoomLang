import sys,json,pathlib,collections,copy,time
from reference_run import run
P=pathlib.Path(__file__).resolve().parent;E,L=sys.argv[1:3]
panel=json.load(open(P/'R1-FORMULA-PANEL.json'));rows=[]
def check(row,d,ex,label):
 r=run(d,E,L);ok=r.get('terminal')==ex['terminal']and r.get('paid')==ex['price']and r.get('events')==ex['paid_events']
 return dict(case=row['key'],mode=label,expected=ex,actual=r,match=ok)
for row in panel:
 for key in ('old','new'):
  rows.append(check(row,row[key+'_doc'],row[key],key))
 if row['case'].startswith('in'):
  # At minimum old grant, old must return and new iff both total prices affordable.
  for arm in ('old','new'):
   d=copy.deepcopy(row[arm+'_doc']);d['start']+='-old-grant';d['context']['program']=d['start'];d['grant']=dict(zip(('W','C'),row['old']['price']))
   r=run(d,E,L);can=all(x<=y for x,y in zip(row[arm]['price'],row['old']['price']))
   ok=(r.get('terminal')==row[arm]['terminal']and r.get('paid')==row[arm]['price'])if can else r['status']=='STOP'and 'axis'in r['terminal']['stop']
   rows.append(dict(case=row['key'],mode=arm+'-old-grant',expected_can_return=can,actual=r,match=ok))
(P/'R1-FORMULA-NATIVE.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n'for x in rows))
print('total',len(rows),'match',sum(x['match']for x in rows),'status',collections.Counter((x['actual']['status'],x['match'])for x in rows),flush=True)
