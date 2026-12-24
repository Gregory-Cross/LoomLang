from pathlib import Path
import json,sys,hashlib
w=Path(sys.argv[1]);out=w/'entry-recheck';p=[]
for row in json.loads((w/'PLAN.json').read_text()):
 if row['group']!='known':continue
 x=json.loads((w/'starts'/(row['name']+'.json')).read_text());x['selection']=[x['program']['entry'],'entry',1]
 row['name']+='-entry';x['start']=row['name'];row['group']='known-entry'
 b=json.dumps(x,separators=(',',':')).encode();row['start_sha']=hashlib.sha256(b).hexdigest()
 (out/'starts'/(row['name']+'.json')).write_bytes(b);p.append(row)
(out/'PLAN.json').write_text(json.dumps(p,separators=(',',':'))+'\n')
