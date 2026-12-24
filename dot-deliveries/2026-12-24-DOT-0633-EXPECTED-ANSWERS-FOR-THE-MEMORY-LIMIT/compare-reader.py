"""Compare frozen reader forecasts to frozen author hand forecasts and models."""
import json,pathlib,copy
from count import Count
D=pathlib.Path(__file__).parent
pred=json.loads((D/'reader/PREDICTIONS.json').read_text())
docs={d['start']:d for d in json.loads((D/'READER-DOCS.json').read_text())}
allrows={r['id']:r for i in range(1,6) for r in json.loads((D/f'MODEL-{i:02}.json').read_text())}
out=[]
for r in pred:
 d=copy.deepcopy(docs[r['start']]);d['grant']['L']=10000
 z=Count(d).run()
 checks=[e for e in z.events if e.get('check') is not None]
 p=max(e['values']+e['calls']+e['growth'] for e in checks)
 i=next(i for i,e in enumerate(checks) if e['values']+e['calls']+e['growth']==p)
 e=checks[i];df,site=e['site'].split('.',1)
 f=r['first_max']; model=allrows[r['start']]
 checks_equal=[e['values']+e['calls']+e['growth'] for e in checks]==r['requests']==model['hand']['requests']
 first_equal=(df,site,e['visit'],i+1,e['values'],e['calls'],e['growth'])==(f['definition'],f['site'],f['visit'],f['check_ordinal_1based'],f['values'],f['calls'],f['growth'])
 h=model['hand'];lo=model['model']['one_less']
 match=checks_equal and first_equal and p==r['peak']==h['largest'] and lo['largest']==r['one_less']['largest_alive'] and lo['end']=='live'
 out.append(dict(id=r['start'],sequence_match=checks_equal,first_max_match=first_equal,threshold_match=(lo['largest']==r['one_less']['largest_alive'] and lo['end']=='live'),all=match))
(D/'READER-COMPARE.json').write_text(json.dumps(out,indent=2)+'\n')
print('reader',len(out),'all',sum(x['all']for x in out),'first max',sum(x['first_max_match']for x in out))
