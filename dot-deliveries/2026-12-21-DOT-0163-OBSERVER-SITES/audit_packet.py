#!/usr/bin/env python3
"""Secondary geometric audit of exported results only; no checker or repo imports."""
from collections import Counter
import json
from pathlib import Path
import sys

def check(d):
    s=json.loads((d/'SITES.json').read_bytes())
    m=json.loads((d/'MUTATIONS.json').read_bytes())
    assert s['pin']==m['pin']=='554bea9417426cbcedfb2d0117e2b274058d5a66'
    by={row['id']:row for row in s['sites']}
    modules={mod['subject']:mod for mod in s['modules']}
    assert len(by)==len(s['sites'])==12 and len(modules)==5
    assert s['totals']=={'edits':12,'modules':5,'variants':62}
    pairs=set()
    for module,record in modules.items():
        order=record['edit_ids']
        previous=0
        delta=0
        for i in order:
            detail=by[i]
            lo,hi=detail['original_half_open']
            assert previous<=lo<hi<=record['original_bytes']
            assert hi-lo==detail['anchor_bytes'] and detail['subject']==module
            assert lo+delta==detail['baseline_offset_before_this_edit']
            assert detail['live_length_before']==record['original_bytes']+delta
            delta+=detail['replacement_bytes']-detail['anchor_bytes']
            assert detail['live_length_after']==record['original_bytes']+delta
            previous=hi
        assert record['edited_bytes']==record['original_bytes']+delta
        assert record['right_to_left'] and record['inverse_exact']
        pairs.update(zip(order,order[1:]))
    assert len(pairs)==7
    table={(x['kind'],tuple(x['targets'])):x for x in m['variants']}
    assert len(table)==len(m['variants'])==62
    expected={(k,(i,)) for k in ('remove','duplicate','one-byte','comment-only') for i in by}
    expected|={(k,t) for k in ('adjacent-swap','two-removals') for t in pairs}
    assert table.keys()==expected
    peak=0
    for (kind,targets),case in table.items():
        base=modules[case['subject']]
        order=base['edit_ids'].copy()
        lengths={i:by[i]['anchor_bytes'] for i in order}
        inc={i:by[i]['replacement_bytes']-lengths[i] for i in order}
        starts={i:by[i]['original_half_open'][0] for i in order}
        first=targets[0]
        if kind in ('remove','two-removals'):
            input_size=base['original_bytes']-sum(lengths[i] for i in targets)
            counts={i:([] if i in targets else [x-sum(lengths[t] for t in targets if starts[t]<x)])
                    for i,x in starts.items()}
        elif kind=='comment-only':
            # prefix is three bytes, anchor, then four bytes; one original anchor removed.
            input_size=base['original_bytes']+7
            counts={i:([3] if i==first else [x+7+lengths[first]*(x<starts[first])])
                    for i,x in starts.items()}
        elif kind=='duplicate':
            bump=lengths[first]+1
            input_size=base['original_bytes']+bump
            counts={i:([x,x+bump] if i==first else [x+bump*(starts[first]<x)])
                    for i,x in starts.items()}
        else:
            input_size=base['original_bytes']
            counts={i:([] if kind=='one-byte' and i==first else [x]) for i,x in starts.items()}
            if kind=='adjacent-swap':
                j=order.index(first)
                order[j:j+2]=order[j:j+2][::-1]
        assert case['input_size']==input_size
        done=[]
        failure=None
        expected_length=input_size
        for at,step in enumerate(case['steps']):
            site=order[at]
            assert step['id']==site and step['current_byte_length_before']==expected_length
            here=counts[site]
            assert step['current_offsets']==[x+sum(delta for y,delta in done if y<x) for x in here]
            assert step['match_count']==len(here) and step['replaced']==(len(here)==1)
            if len(here)!=1:
                failure=site
                assert at==len(case['steps'])-1
                break
            done.append((here[0],inc[site]))
            expected_length+=inc[site]
            assert step['current_byte_length_after']==expected_length
            peak=max(peak,expected_length)
        peak=max(peak,input_size)
        assert expected_length==case['desk_final_or_last_prefix_size']
        assert case['inverse_exact'] and case['right_to_left_exact']
        assert failure==case['first_refusal']
        assert case['withheld_later_steps']==order[len(case['steps']):]
        if kind in ('comment-only','adjacent-swap'):
            assert failure is None and len(order)==len(case['steps']) and case['outcome']=='accepted'
            if kind=='adjacent-swap':
                assert case['classification']=='same-output'
                assert case['desk_final_or_last_prefix_sha256']==base['edited_sha256']
            else:
                assert case['classification']=='wrong-site'
        else:
            assert failure==first and case['outcome']=='refused'
            if kind=='two-removals':
                assert case['classification']=='earlier-mask'
                assert targets[1] in case['withheld_later_steps']
            elif kind=='duplicate':
                assert case['classification']=='two-hit'
            else:
                assert case['classification']=='zero-hit'
    assert peak==s['max_observed_virtual_bytes']
    assert Counter(x['classification'] for x in table.values())=={'zero-hit':24,'two-hit':12,'wrong-site':12,
                                                               'same-output':7,'earlier-mask':7}
    for k,actual in m['witnesses'].items():
        rows=[x for x in table.values() if x['classification']==k]
        assert actual==min(rows,key=lambda a:(a['input_size'],a['subject'],a['targets'],a['kind']))
    print('Independent packet audit: 12 exact interval geometries, 62 translated mutation/control traces, 7 masked sites, 5 minimum witnesses; PASS.')

if __name__=='__main__':
    check(Path(sys.argv[1]))
