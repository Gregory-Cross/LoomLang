from library import *
from pathlib import Path
import json,hashlib
D=Path(__file__).resolve().parent
class Trace(Meter):
    def __init__(self,d):super().__init__(d);self.trace=[]
    def pay(self,row,w,c):super().pay(row,w,c);self.trace.append([w,c])
rows=[json.loads(x) for p in sorted(D.glob('PREDICTIONS-*.jsonl')) for x in p.read_text().splitlines()]
doc=json.loads((D/'PROGRAM.json').read_bytes())
seen=set();controls=[]
for r in rows:
    op=r['op']
    if op in seen:continue
    seen.add(op)
    m=Trace(doc);m.run(op,r['args']);assert [m.W,m.C]==[r['W'],r['C']]
    for axis,idx in [('W',0),('C',1)]:
        grant=[m.W,m.C]
        if not grant[idx]:continue
        grant[idx]-=1;rem=grant.copy();paid=[0,0];E=0
        for w,c in m.trace:
            if w>rem[0] or c>rem[1]:break
            rem[0]-=w;rem[1]-=c;paid[0]+=w;paid[1]+=c;E+=1
        else:raise AssertionError('no stop')
        key='cut-'+op+'-'+axis
        b=encode(make_start(doc,op,r['args'],*grant,key))
        controls.append(dict(key=key,cohort='control',op=op,args=r['args'],grant=grant,paid=paid,E=E,outcome={'W':'work','C':'construction'}[axis],sha256=hashlib.sha256(b).hexdigest(),bytes=len(b)))
    # linked-exact fresh purchase, selecting top entry event; expect [1,0] debit and [W-1,C] immediately-after-entry available
    controls.append(dict(r,cohort='linked-control',observer='linked-exact',paid=[r['W'],r['C']],outcome='return',linked=[[1,0],[r['W']-1,r['C']]]))
(D/'CONTROL-PREDICTIONS.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in controls))
print('Frozen control starts',len(controls))
