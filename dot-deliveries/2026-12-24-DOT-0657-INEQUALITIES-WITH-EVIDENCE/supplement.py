import json,sys,pathlib,hashlib
from generate657 import D,start
from finder import check
W=pathlib.Path(sys.argv[2]);rows=[]
for s in json.loads((D/'CONTROL-SUPPLEMENT.json').read_text()):
 args=[s[k]for k in ('n','B','D','relations','tag','w','d')];assert check(*args)==s['expected'];doc=start(s['name'],*args);raw=(json.dumps(doc,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/f'{s["name"]}.json').write_bytes(raw);rows.append(dict(**{k:v for k,v in s.items()if k!='expected'},m=len(s['B']),group='supplement',expected=str(s['expected']),start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
(D/'PLAN-supplement.json').write_text(json.dumps(rows,indent=2)+'\n');old=json.loads((W/'PLAN.json').read_text());(W/'PLAN.json').write_text(json.dumps([r for r in old if r['group']!='supplement']+rows))
