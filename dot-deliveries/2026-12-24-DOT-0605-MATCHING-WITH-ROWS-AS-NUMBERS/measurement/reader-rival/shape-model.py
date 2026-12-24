from generate import start,P
from model import eval_start
from copy import deepcopy
import json
base=start([[0,1],[1,2],[2]],3,{0:0,1:1,2:2},{0,1,2},set())
pool=base["pool"];root=pool[base["admissions"]["input"]];left=pool[root[1][0]];rowc=pool[left[1][0]];row=pool[rowc[4]]
empty=next(k for k,v in pool.items() if v==["tuple",[]])
out=[]
for name,mut in [('top-extra',lambda d: d['pool'][d['admissions']['input']][1].append('0')),
 ('premature-edge-sentinel',lambda d:d['pool'][rowc[4]][1].__setitem__(0,row[1][-1])),
 ('missing-edge-sentinel',lambda d:d['pool'][rowc[4]][1].pop()),
 ('wrong-sentinel-payload',lambda d:d['pool'][row[1][-1]].__setitem__(4,'0')),
 ('second-selected-in-row',lambda d:d['pool'][row[1][1]].__setitem__(3,1)),
 ('wrong-endpoint-kind',lambda d:d['pool'][row[1][0]].__setitem__(4,empty))]:
 d=deepcopy(base);mut(d);r,p,c=eval_start(d);assert r==0,(name,r);out.append(dict(case=name,result=r,paid=p))
(P/'shape-model-summary.json').write_text(json.dumps(out,indent=2)+'\n')
