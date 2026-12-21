#!/usr/bin/env python3
"""Independent read-only check of the sealed export; imports no experiment code."""
from collections import Counter
import json
import sys
from pathlib import Path

def audit(obj):
    lines=obj['rosters']
    n=len(lines['forward'])
    assert n==84 and lines['reverse']==lines['forward'][::-1] and lines['empty']==[]
    assert len(set(lines['forward']))==n
    assert [r['id'] for r in obj['inventory']]==lines['forward']
    assert [r['line'] for r in obj['inventory']]==list(range(1,n+1))
    assert sum(r['steps'] for r in obj['inventory'])==154
    rmap={r['id']:r for r in obj['records']}
    assert len(rmap)==len(obj['records'])==848
    def ids(card, path):
        state,count,key=card['paths'][path]
        if state in ('current','fresh'):
            assert key==card['order'] and 0<=count<=len(lines[key])
            return lines[key][:count]
        assert key is None
        return [] if state=='empty_after_open' else None
    seen=set()
    def inspect(key, phase, a,b,d, completed, status, old=None):
        seen.add(key)
        r=rmap[key]
        a_ids,b_ids=ids(r,'request'),ids(r,'expected')
        order=lines[r['order']]
        assert r['failure']==phase and r['trace_prefix']==completed
        assert a_ids==(None if a is None else order[:a]),key
        assert b_ids==(None if b is None else order[:b]),key
        assert r['paths']['derivation'][0]==d
        if d=='fresh':
            assert ids(r,'derivation')==order[:completed]
        if old: assert r['paths'][old][0]=='preexisting'
        assert r['normal_exit']==status
        assert r['generator_marker']==(None if status is None else f'EXPECTED {completed}')
        probe = r['probe_if_invoked']
        if a is None:
            assert probe==['unknown_preexisting_contents',None,None,None]
        else:
            assert probe==['conditional',a,f'PROCESSED {a}',0 if a else 2]
        pair=a_ids is not None and b_ids is not None
        equal=pair and a_ids==b_ids
        full=equal and a_ids==order
        chk=r['checks']
        assert chk['equal_known_counts']==(pair and len(a_ids)==len(b_ids))
        assert chk['same_known_ordered_ids']==equal==chk['probe_would_match_expected_ids']
        assert chk['full_ordered_plan_in_pair']==full
        assert chk['full_pinned_84_pair']==(full and len(order)==n)
        assert chk['fresh_derivation']==(d=='fresh')
        assert chk['generator_success']==(status==0)
        assert chk['derivation_exists']==(d!='absent')
        assert chk['probe_would_return_zero']==(probe[3]==0)
        assert r['actions']<=512
        return r
    for order in ('forward','reverse'):
        for i in range(n):
            for k,p in [('malformed_json','json_decode'),('invalid_funding','funding_selection'),
                        ('through_zero','funding_prefix'),('preceding_id','duplicate_id')]:
                if k=='preceding_id' and i==0: continue
                r=inspect(f'{order}/{k}/{i+1}',p,i,i,'absent',i,None)
                assert r['first_position']==i and r['later_source_rows_not_modeled']==n-i-1
        inspect(f'{order}/healthy',None,n,n,'fresh',n,0)
    inspect('empty/healthy',None,0,0,'fresh',0,2)
    for i in range(n):
        inspect(f'forward/request_write/{i+1}','request_write',i,i,'absent',i,None)
        inspect(f'forward/expected_write/{i+1}','expected_write',i+1,i,'absent',i,None)
    inspect('forward/derivation_write','derivation_write',n,n,'empty_after_open',n,None)
    inspect('forward/pre.request','request_open',None,None,'absent',0,None,'request')
    inspect('forward/pre.expected','expected_open',0,None,'absent',0,None,'expected')
    inspect('forward/pre.stale.early','json_decode',0,0,'stale',0,None)
    inspect('forward/pre.stale.success',None,n,n,'fresh',n,0)
    inspect('forward/pre.stale.open-fault','derivation_open',n,n,'stale',n,None)
    inspect('forward/pre.stale.write-fault','derivation_write',n,n,'empty_after_open',n,None)
    assert set(rmap)==seen
    assert obj['summary']['max_actions']==max(r['actions'] for r in rmap.values())==431
    for obj_trace in obj['smallest_traces'].values():
        assert len(obj_trace['events'])==rmap[obj_trace['id']]['actions']
        events=[p for p,_ in obj_trace['events']]
        assert ('generator.marker' in events)==(rmap[obj_trace['id']]['generator_marker'] is not None)
    totals=Counter(r['failure'] or f"normal_exit_{r['normal_exit']}" for r in rmap.values())
    assert dict(totals)==obj['summary']['outcomes']
    for k,v in obj['summary']['class_totals'].items():
        assert v==sum(x['checks'][k] for x in rmap.values())
    ordinary={'complete':True}
    ordinary.update({name:False for name in
                     ('same_size_reordered','same_size_duplicate','matching_short_prefix',
                      'correct_ids_stale_derivation','correct_ids_nonmatching_payload',
                      'complete_ids_no_derivation','complete_ids_no_generator_marker','complete_ids_no_probe_marker')})
    assert obj['completeness_controls']['outcomes']==ordinary
    print(f"PASS: {len(rmap)} label partitions, exact roster-prefix joins, {len(obj['smallest_traces'])} event-length witnesses, and {len(ordinary)} proposed-check controls.")

if __name__=='__main__':
    audit(json.loads(Path(sys.argv[1]).read_bytes()))
