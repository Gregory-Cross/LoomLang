import json,pathlib,hashlib
from e3 import *
from model import model
import native
P=pathlib.Path('.');W=P/'../work'
rows=[]
for key,kind,n,r,v in [('hand-S2-near','schur',4,2,[0,0,1,0]),('last-W3','vdw',8,2,[0,0,1,1,0,0,1,0])]:
    g=lower_graph(kind,n,r,3);d=make_start(g,v,n,key)
    x=model(d);assert x['output'][:3]==('case','color_result',3)
    if key=='hand-S2-near': assert (x['W'],x['C'],x['E'])==(260,17,70)
    b=raw(d);p=W/(key+'.start.json');p.write_bytes(b)
    row=native.run(p,'color_result.3(⟨⟩)',dict(key=key,start_sha256=hashlib.sha256(b).hexdigest(),model=x))
    row['model']=x;row['values']=v;rows.append(row)
    print(key,row['status'],row.get('W'),row.get('C'),row.get('E'),flush=True)
(P/'HAND-CONTROLS.jsonl').write_text(''.join(json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n' for x in rows))
