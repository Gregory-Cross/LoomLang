import pathlib,json,sys
D=pathlib.Path(__file__).parent
import model
from shift_r2 import r2
ns=model.ns
def pred(r):
 d=r['data'];num=r['number']
 if d['question']['claim']=='mod':
  p=json.loads(next((model.Q/'inputs/examples').glob('12-*/program.json')).read_text())
  doc,_,_=model.run.make_start(p,'polynomial',dict(data=d,grant=dict(W=0,C=0)))
  out=ns['count'](doc);return dict(id=r['id'],number=num,paid=out[:2],grant=[1000000,1000000],return_model=ns['result'],tariffs=dict(ns['totals']),formula=False)
 a=model.prediction(r);a['formula']=True
 if num=='12'and d['evidence']['shift']==1:
  p=json.loads(next((model.Q/'inputs/examples').glob('12-*/program.json')).read_text())
  a['grant']=r2(p,d);a['ratio']=[a['grant'][i]/a['paid'][i]for i in(0,1)]
 return a
out=[]
for r in json.loads((D/'EXTRA-PANEL.json').read_text()):
 a=pred(r);print(json.dumps(a),flush=True);out.append(a)
(D/'EXTRA-MODEL.json').write_text(json.dumps(out,indent=2)+'\n')
