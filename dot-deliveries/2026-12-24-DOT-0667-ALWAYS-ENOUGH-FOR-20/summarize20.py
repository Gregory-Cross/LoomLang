"""Check mathematical answers & witnessed subsets, compare aggregate operation counts."""
import json,pathlib,sys,itertools,collections,hashlib
from fractions import Fraction
p=pathlib.Path(sys.argv[1]);o=pathlib.Path(sys.argv[2])
P={x['name']:x for x in json.loads((o/'PANEL20.json').read_text())}
R=[json.loads(s) for s in p.read_text().splitlines()]
assert len({r['name'] for r in R})==len(R)
issues=[];witnesses=0;loaded=[];max_by_op={}
for r in R:
 a=P[r['name']]
 if r.get('incomplete'):issues.append((r['name'],r['incomplete']));continue
 if not r['count_ok'] or not r['width_ok'] or r['answer']!=a['expected']:issues.append((r['name'],'count/width/answer'))
 if r['answer'][0]=='ramsey' and r['answer'][1]>0:
  n,s,t,rows=a['input'];mode=r['answer'][1];mask=r['witness'];xs=[i for i in range(n) if mask>>i&1]
  if not (mask<1<<n and len(xs)==(s if mode==1 else t) and all((rows[i]>>j&1)==(mode==1) for i,j in itertools.combinations(xs,2))):issues.append((r['name'],'wrong witness'))
  else:witnesses+=1
 bound=sum(r['bound'].values());loaded.append((r,Fraction(r['events'],bound)))
 for op,v in r['vector'].items():
  q=Fraction(v,r['bound'][op])
  if op not in max_by_op or q>max_by_op[op][0]:max_by_op[op]=(q,r['name'])
r,ratio=max(loaded,key=lambda x:x[1]);s42=next(x for x in R if x['name']=='shelf42')
summary=dict(expected=len(P),completed=len(loaded),issues=issues,witnesses_checked=witnesses,
 answers={str(k):v for k,v in collections.Counter(tuple(r['answer']) for r,_ in loaded).items()},
 max_total_ratio={'name':r['name'],'count':r['events'],'bound':sum(r['bound'].values()),'ratio':str(ratio)},
 max_by_op={k:{'ratio':str(q),'name':n} for k,(q,n) in max_by_op.items()},graph42=s42,
 digest=hashlib.sha256(p.read_bytes()).hexdigest())
(o/'SUMMARY20.json').write_text(json.dumps(summary,indent=2)+'\n')
with (o/'MODEL20-SUMMARY.tsv').open('w') as f:
 f.write('name\tanswer\twitness\tmath_events\tbound_events\twidth\tB\tcount_ok\twidth_ok\n')
 for r,_ in loaded:
  f.write('\t'.join(map(str,[r['name'],'.'.join(map(str,r['answer'])),r['witness'],r['events'],sum(r['bound'].values()),r['width'],r['B'],r['count_ok'],r['width_ok']]))+'\n')
print(json.dumps({k:summary[k] for k in ('expected','completed','issues','witnesses_checked','max_total_ratio')},indent=2))
