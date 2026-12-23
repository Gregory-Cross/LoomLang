"""Analytical capacity illustration only; no workload generation."""
from bounds import Envelope,route_bound
import json
from pathlib import Path
p=Path(__file__).parent
ops=[('entry',1),('literal',0),('local',0),('call',16),('add',2),('sub',2),('compare',2),('tuple',16),('case',1),('get',2),('length',1)]
kw=dict(raw_name=20,grant_digits=8,raw_number_digits=8,choice_count=3,count_digits=1,arity=16,frame_count=1,ancestors=1,work=40_000_000,construction=2_000_000,paid=2_000_000,structural=0)
coarse=Envelope(**kw)
e=Envelope(**kw,escaped_max=66)
f={op:route_bound(e,op,j) for op,j in ops}
fixed=max(f.values())
bound=min((e.P+1)*e.cap,(e.P+1)*fixed+4*e.W*(e.digit_item+1)+4*e.C)+e.cap
m=json.loads((p/'MODEL.json').read_text());pb=sum(v for k,v in m['groupbytes'].items() if k not in ('projection','let-extension','analysis-enter','analysis-select'))
answer=dict(input_parameters=kw,escaped_max=66,coarse_union_bytes=coarse.run_bound(),
            route_fixed_bytes=f,selective_bound_bytes=bound,digit_item_bytes=e.digit_item,
            structural_per_line_bound=e.structural_line,current_tool_private_event_cap=(e.P+1)*e.cap,
            modeled_mean_private_bytes_per_paid=pb/m['total_paid'],
            modeled_mean_all_bytes_per_paid=m['total_bytes']/m['total_paid'])
print(json.dumps(answer,indent=2))
