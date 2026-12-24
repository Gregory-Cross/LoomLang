import json,hashlib,sys,pathlib,copy
from formulas import body,plus,U
Q=pathlib.Path(sys.argv[1]);W=pathlib.Path(sys.argv[2]);D=pathlib.Path(__file__).parent
P=next((Q/'inputs/dot-deliveries').glob('*0641*'));sys.path.insert(0,str(P))
from generate import start
lib=json.loads((P/'library.json').read_text())
ext=json.loads((D/'CLIENT-PROGRAM.json').read_text());ext['program']['entry']='fromNat'
rows=[]
for n in (0,42):
 for label,p in [('old',lib),('appended',ext)]:
  name=f'{label}-{n}';d=start(p,name,n);price=plus(body('fromNat',n),U(1));d['grant']={'W':price[0],'C':price[1]}
  raw=(json.dumps(d,separators=(',',':'),ensure_ascii=False)+'\n').encode();(W/'starts'/(name+'.json')).write_bytes(raw)
  rows.append(dict(name=name,op='fromNat',x=n,y=0,group='prefix',expected=f'signed.0({n})',price=price,start_sha=hashlib.sha256(raw).hexdigest(),observers=['ordinary']))
(D/'PREFIX-PANEL.json').write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n');(W/'PLAN.json').write_text(json.dumps(rows))
