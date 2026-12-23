import json,hashlib,copy
from pathlib import Path
from collections import Counter
from generate import generate
from model_a import model as a
from model_b import model as b
P=Path(__file__).resolve().parent
docs,table=generate();tab={t['name']:t for t in table if t['name']};n=paid=0;status=Counter();rows=Counter();outdocs=[];answers=[]
def dump(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n'
def chunk(name,records,limit=235000):
 files=[];buf=b'';start=1;idx=1
 for j,row in enumerate(records,1):
  data=dump(row).encode();assert len(data)<limit
  if len(buf)+len(data)>limit:
   file=f'{name}-{idx:02d}.jsonl';(P/file).write_bytes(buf);files.append(dict(path=file,first=start,last=j-1,bytes=len(buf),sha256=hashlib.sha256(buf).hexdigest()));idx+=1;start=j;buf=b''
  buf+=data
 if buf:
  file=f'{name}-{idx:02d}.jsonl';(P/file).write_bytes(buf);files.append(dict(path=file,first=start,last=len(records),bytes=len(buf),sha256=hashlib.sha256(buf).hexdigest()))
 return files
for d,standing,marks in docs:
 expected=a(d);name=d['start'];assert expected==b(d),(name,'generous',expected,b(d))
 if standing=='B14':
  assert expected['end']=='B14',(name,expected)
  d['grant']={'W':0,'C':0};variants=[('X',d)]
 else:
  assert expected['end']=='return',(name,expected)
  W,C=expected['paid'];variants=[]
  for suffix,ww,cc in [('F',W,C),('W',W-1,C),('C',W,C-1)]:
   if cc<0:tab[name]['construction_minus_one']='IMPOSSIBLE_NEGATIVE_GRANT';continue
   x=copy.deepcopy(d);x['grant']={'W':ww,'C':cc};variants.append((suffix,x))
 for suffix,x in variants:
  x['start']=name+'-'+suffix
  aa=a(x);bb=b(x)
  assert aa==bb,(x['start'],aa,bb)
  assert aa['end']=={'X':'B14','F':'return','W':'work','C':'construction'}[suffix],(x['start'],aa['end'])
  n+=1;paid+=len(aa['events']);assert n<=1500 and paid<=100000
  status[aa['end']]+=1;rows.update(aa['rows']);outdocs.append(x);answers.append(dict(start=x['start'],**aa))
  if suffix=='F':
   for tag,pos in marks.items():
    key='.'.join(pos)
    assert aa['reaches'].get(key,0)>=1,(name,tag,key,aa)
    if name.startswith('S'):assert aa['reaches'][key]==2 and aa['open'][key]==1,(name,aa)
    if name.startswith('O'):assert aa['reaches'][key]==2 and aa['open'][key]==2,(name,aa)
   tab[name]['full_paid']=aa['paid'];tab[name]['expected']=aa['result']
  tab[name].setdefault('documents',[]).append(x['start'])
(P/'TABLE.json').write_text(json.dumps(table,ensure_ascii=False,indent=2)+'\n')
# compact per-line role table so large matrix output stays splittable
if (P/'TABLE.json').stat().st_size>235000:
 tablefile=chunk('TABLE',table);(P/'TABLE.json').unlink()
else:tablefile=[{'path':'TABLE.json'}]
di=chunk('DOCUMENTS',outdocs);ai=chunk('ANSWERS',answers)
idx=dict(documents=di,answers=ai,table=tablefile,order='same line ordinals for docs and answers')
(P/'INDEX.json').write_text(json.dumps(idx,indent=2)+'\n')
res=dict(candidates=len(docs),matrix=len([t for t in table if t['outer'] not in ('TRIPLE','REPEAT')]),matrix_status=dict(Counter(t['status'] for t in table if t['outer'] not in ('TRIPLE','REPEAT'))),table_status=dict(Counter(t['status'] for t in table)),starts=n,event_rows=paid,endings=dict(status),paid_rows=dict(rows),missing_C=sum('construction_minus_one'in t for t in table),open_repeat=sum(t['outer']=='REPEAT' and t['place']=='open' and t['status']=='ALLOWED' for t in table),after_repeat=sum(t['outer']=='REPEAT' and t['place']=='after' and t['status']=='ALLOWED' for t in table))
(P/'RESULTS.json').write_text(json.dumps(res,indent=2)+'\n');print(json.dumps(res,indent=2))
