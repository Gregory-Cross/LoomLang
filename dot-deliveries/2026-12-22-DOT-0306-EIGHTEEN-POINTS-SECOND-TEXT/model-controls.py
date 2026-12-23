"""Evaluate the actual authored AST in the paper model for every frozen control.
Separate from native runs; counters are model-only."""
import pathlib,json,itertools
from generate import controls,document
from independent import extra
from model import model
p=pathlib.Path(__file__).resolve().parent
rows=[]
groups={}
for name,g in itertools.chain(controls(),extra()):
    row=model(document(g,name))
    expected=int(name=='renamed-positive')
    assert row['answer']==expected,(name,row)
    rows.append([name,row['answer'],row['paid'],row['W'],row['C'],row['calls'].get('clique',0)])
    family=name.split('-')[0];g=groups.setdefault(family,[0,0,0,0])
    g[0]+=1;g[1]+=row['paid'];g[2]=max(g[2],row['paid']);g[3]+=int(row['calls'].get('clique',0)>0)
    if len(rows)%1000==0:print('checked',len(rows),flush=True)
for i in range(0,len(rows),1000):
    (p/f'model-controls-{i//1000}.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rows[i:i+1000]))
print('TOTAL',len(rows),'all expected answer; groups count,total paid,max paid, reached clique',json.dumps(groups,sort_keys=True))
