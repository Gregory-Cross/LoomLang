#!/usr/bin/env python3
"""Audit the exported packet from independently tabulated paid lengths."""
import json
import sys
from collections import Counter
from pathlib import Path

d=json.loads(Path(sys.argv[1]).read_bytes())
order={'A':('Entry','Variable','Return','Call'),
       'B':('Call','Return','Entry','Variable'),'C':('Entry',)}
fees={'A':(1,1,0,1), 'B':(1,0,1,1), 'C':(1,)}
paid={'A':(0,1,3,4,4),'B':(0,2,3,4,4),'C':(0,1,1,1,1)}
assert d['events']=={k:list(v) for k,v in order.items()}
for name in 'ABC':
    for b in range(5):
        for j,row in enumerate(d['local_histories'][name][str(b)]):
            p=min(j,paid[name][b])
            u=sum(fees[name][:p])
            account=[b,u,b-u]
            assert row['paid_prefix']==p
            assert row['callback_labels']==[f'{name}{i+1}' for i in range(p)]
            assert row['view'][0]==account and all(x>=0 for x in account)
            if p<j:
                bill=[0,0,0,1,1]
                failure=['fuel.insufficient',bill,order[name][p],[name,p+1],0,account]
                assert row['view'][1]==failure
            else:
                failure=None
                assert row['view'][1] is None
            if j:
                fee=fees[name][j-1]
                assert row['pay'][0]==[0,0,0,fee,fee]
                tail=['ok',f'{name}{j}',1,account] if p==j else ['error',failure,0,None]
                assert row['pay'][1:]==tail
            else:
                assert row['pay'] is None
        assert len(d['local_histories'][name][str(b)])==len(order[name])+1

merges=sorted(''.join('A' if (mask>>j)&1 else 'B' for j in range(8))
              for mask in range(1<<8) if mask.bit_count()==4)
assert len(merges)==70 and len(set(merges))==70
keys=[[a,b,m] for a in range(5) for b in range(5) for m in merges]
assert d['trace_keys']==keys
mut=d['mutations']
reps={k:[] for k in mut}
counts=Counter()
for a,b,merge in keys:
    budget={'A':a,'B':b,'C':a}
    p={m:paid[m][budget[m]] for m in 'ABC'}
    i=dict.fromkeys('ABC',0)
    # Observation order, skipping the explicit C-creation boundary after 8.
    scheduled=list(enumerate(merge,1))+[(10,'C')]
    first={k:-1 for k in mut}
    first.update(shared_cells=0 if a!=b else 1,lazy_observation=1,reset_on_create=9)
    globally_stopped=False
    for stage,name in scheduled:
        i[name]+=1
        j=i[name]
        is_paid=j<=p[name]
        first_stop_here=j==p[name]+1
        quote=fees[name][j-1]
        counts['requests']+=1
        counts['requests_'+name]+=1
        if is_paid:
            counts['callbacks']+=1
            counts['callbacks_'+name]+=1
            if quote==0 and sum(fees[name][:j])==budget[name]:
                counts['free_at_running_zero']+=1
        elif first_stop_here:
            counts['first_stops']+=1
            counts['first_stops_'+name]+=1
        else:
            counts['repeat_stops']+=1
            if quote==0:
                counts['free_after_stop']+=1
        if is_paid and quote>0 and first['mutable_saved_balance']==-1:
            first['mutable_saved_balance']=stage
        if globally_stopped and (is_paid or first_stop_here) and first['leaked_stop']==-1:
            first['leaked_stop']=stage
        if globally_stopped and is_paid and first['global_callback_suppression']==-1:
            first['global_callback_suppression']=stage
        if quote==0 and first['charge_return']==-1:
            first['charge_return']=stage
        if j>p[name]+1 and first['replace_first_failure']==-1:
            first['replace_first_failure']=stage
        globally_stopped|=first_stop_here
    for k in reps:
        reps[k].append(first[k])
counts['retained_inspections']=len(keys)*(2*sum(range(1,10))+21+24)
counts['fresh_meter_observations']=len(keys)*(2*9+3*2)
assert counts==d['baseline_counts']
for k,c in mut.items():
    assert reps[k]==c['first_stage_by_trace'],k
    hist=Counter(reps[k])
    assert c['first_stage_histogram']=={str(stage):n for stage,n in hist.items()}
    assert c['differing_traces']==len(keys)-hist[-1]
    options=[(stage,key) for stage,key in zip(reps[k],keys) if stage>=0]
    if options:
        w=min(options)
        s=c['minimum_witness']
        assert not c['indistinguishable']
        assert (s['stage'],s['trace'])==w
        assert s['expected']!=s['observed']
    else:
        assert c['indistinguishable'] and c['minimum_witness'] is None
assert mut['charge_return']['differing_traces_by_channel']['pay']==1610
assert d['used']['variant_trace_comparisons']==17500
assert d['used']['retained_pair_inspections_per_trace_per_model']==135
print('Independent artifact audit PASS: 60 local snapshots, 1,750 exact keys, '
      '15,750 closed-form requests, 17,500 altered first stages and ten minimum witnesses/control absences.')
