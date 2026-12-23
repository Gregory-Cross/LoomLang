"""Summaries of actual ordinary output. Prices from last settled field, only complete projection.
No price inferred from timeout; model count file separate."""
import pathlib,json
D=pathlib.Path(__file__).resolve().parent
rows=[]
for name in ('PRIMARY','SUPPLEMENT','TINY','FRONTIER','BOUNDARY','NEGATIVE'):
 p=D/f'{name}.jsonl'
 if p.exists():
  for l in p.read_text().splitlines():
   try:rows.append(json.loads(l))
   except ValueError:continue
pairs={}
def finish(row):
 r=row.get('result',{});p=r.get('projection')
 if row.get('build_error'):return ('BUILD',None)
 if r.get('timed_out'):return ('TIME',None)
 if r.get('exit')!=0:return ('EXIT '+str(r.get('exit')),None)
 if not p:return ('NO PROJECTION',None)
 v=p['projection']
 if 'stop' in v:return ('STOP '+str(v['stop']),None)
 if 'result' not in v:return ('NO RESULT',None)
 return ('RETURN '+str(v['result']),v['result'])
def price(row):
 if finish(row)[1] is None:return ['','']
 r=row['result'];s=[x['settled']for x in r['trailing_price_fields']if 'settled'in x]
 if not s:return ['','']
 return [10**15-int(s[-1][0]),10**12-int(s[-1][1])]
T=[['name','arm','status','oracle','sha256','elapsed','bytes','lines','W spent','C spent','live_closed','rss_kib','build_seconds']]
for row in rows:
 q=row.get('result',{});status,v=finish(row);W,C=price(row)
 T.append([row['name'],row['arm'],status,str(v==row['expected'])if v is not None else '',q.get('sha256',''),f"{q.get('elapsed',0):.6f}",q.get('bytes',''),q.get('lines',''),W,C,q.get('live_closed',''),q.get('rss_kib',''),row.get('build_seconds','')])
 pairs.setdefault(row['name'],{})[row['arm']]=row
(D/'ACTUAL.tsv').write_text(''.join('\t'.join(map(str,r))+'\n'for r in T))
C=[['name','ref_terminal','compiled_terminal','exact_complete_digest','ref_price','compiled_price']]
for name,p in pairs.items():
 if not ('ref'in p and 'compiled'in p):continue
 r,c=p['ref'],p['compiled'];rt,rv=finish(r);ct,cv=finish(c)
 a=r.get('result',{});b=c.get('result',{})
 exact=rv is not None and cv is not None and rv==cv and all(a.get(k)==b.get(k)for k in ('sha256','bytes','lines')) and bool(b.get('live_closed'))
 C.append([name,rt,ct,exact,price(r),price(c)])
(D/'PAIRS.tsv').write_text(''.join('\t'.join(map(str,r))+'\n'for r in C))
