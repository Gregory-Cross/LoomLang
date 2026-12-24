"""Safe comparison tables and allowance check; old matching rows archived, not rerun."""
import json,sys
from pathlib import Path
from panel import graph_cases
R=Path(__file__).resolve().parent
def rows(p):return list(map(json.loads,p.read_text().splitlines()))
def fmt(x):
 if x is None:return 'NOT RUN'
 if not x['complete']:return ('NOT RUN after cap' if not x.get('attempted') else 'INCOMPLETE '+x['reason']+f"; {x.get('record_bytes','')} B")
 w,c=x['paid'];return f"{x['result']}; {w:,}/{c:,}; {x['elapsed']:.3f}s; {x['record_bytes']:,} B"
def ratio(x,y):return f'{x["paid"][0]/y["paid"][0]:.3f}' if x and y and x['complete'] and y['complete'] else '—'
data={(x['family'],x['size'],x['arm']):x for x in rows(R/'PANEL.jsonl')}
prev=Path(sys.argv[1]);old={x['case']:x for x in rows(prev/'panel-safe.jsonl')}
for x in rows(prev/'extension-safe.jsonl'):
 if x['status']=='MATCH':old[x['case']]=x
print('# Actual comparison, R2 admitted source only\nAll completed entries result; paid W/C; wall seconds excluding slot wait; record bytes. Previous R1 exit2 admission ledger separate. Incomplete prefixes not answers.')
print('|family/size|n,m|direct per-place sum|one edge walk + immutable tuple updates|update/direct W|')
print('|--|--|--|--|--:|')
valid=0
for f,k,cert,expect in graph_cases():
 a,b=[data.get((f,k,arm)) for arm in ('program','update')]
 n=cert[0] if type(cert[0])==int else None;m=len(cert[3]);print(f'|{f}/{k}|{n},{m}|{fmt(a)}|{fmt(b)}|{ratio(b,a)}|')
 if expect==1:
  B=max(1,cert[-1].bit_length(),*(max(c.bit_length(),v.bit_length()) for u,w,c,v in cert[3]))
  D=n+m+B+10;K=1000*(1+m+n*(m+1));cap=128*D*K
  for x in [a,b]:
   if x and x['complete']:assert max(x['paid'])<=cap;valid+=1
print('\nCompleted valid-shape pairs within paper allowance:',valid)
print('\n## Same matching incidence graph, archived 0591 vs new flow conversion')
print('|matching family|0591 matching W/C|flow direct W/C|flow update W/C|')
print('|--|--|--|--|')
for f,k,cert,expect in graph_cases():
 if f not in ('dense-match','prior-match'):continue
 key='dense-'+str(k) if f=='dense-match' else str(k).replace('matching-','')
 a=old.get(key)
 ov=f"{a['paid'][0]:,}/{a['paid'][1]:,}" if a and a['status']=='MATCH' else 'INCOMPLETE' if a else 'NOT RUN'
 def price(x):return f"{x['paid'][0]:,}/{x['paid'][1]:,}" if x and x['complete'] else 'INCOMPLETE' if x and x.get('attempted') else 'NOT RUN'
 print(f'|{k}|{ov}|{price(data.get((f,k,"program")))}|{price(data.get((f,k,"update")))}|')
