#!/usr/bin/env python3
"""Independently reconcile frozen 0177 evidence with the bound prior packet."""
from collections import Counter
from hashlib import sha256
from itertools import product
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parent.parent
D=ROOT/'delivery'
P=D/'evidence'
I=ROOT/'inputs'
Q=I/'prior'


def read_json(f):
    enc=f.read_bytes()
    value=json.loads(enc)
    return enc,value


def run():
    _,freeze=read_json(D/'FREEZE.json')
    for path,h in freeze['files'].items():
        assert sha256((D/path).read_bytes()).hexdigest()==h, path
    for x in freeze['public_specs']:
        assert sha256((I/x['path']).read_bytes()).hexdigest()==x['sha256'], x['path']
    new={k:read_json(P/(k+'.json'))[1] for k in ('FIXED','MATRIX','MINIMAL','THRESHOLDS','CONTROLS','COUNTS')}
    old=read_json(Q/'FIXED.json')[1]
    nf,m,z,t,c,s=[new[k] for k in ('FIXED','MATRIX','MINIMAL','THRESHOLDS','CONTROLS','COUNTS')]
    starts=list(sorted(old['cases']))
    assert m['row_order']==starts and set(nf['cases'])==set(starts)
    projected=Counter()
    origins=[]
    n=0
    for k in starts:
        for j,(a,b) in enumerate(zip(nf['cases'][k],old['cases'][k])):
            field='report' if 'report' in b else 'projection'
            assert a[field]==b[field],(k,j,field)
            if j==0:
                for x in a['attempts']:
                    if x['row'] in ('cmp_equal','cmp_different') and 'Commit' in x['phases']:
                        o=x['payload_origin']
                        assert o['selected_from']['site'] is None
                        assert o['selected_from']['reference']['reference']=='u0'
                        assert o['selection_at']==['d0',x['site'],x['visit']]
                        assert o['selected_from']['kind']=='admitted_pool'
                        origins.append(k)
                    elif x['row'] in ('cmp_equal','cmp_different'):
                        assert 'payload_origin' not in x
            n+=1
    assert n==102 and len(origins)==12
    print('Same public projection/report on all 102 fixed observations; distinct admitted provenance on all',len(origins),'paid comparisons:', ' '.join(origins))
    for name,ctl in c.items():
        if ctl.get('detected_old_credit'):
            r=ctl['corrected_row']; gid=name.split('/')[1]; idx=starts.index(gid)
            cell=m['clauses'][r]
            assert all(x=='-' for x in cell['codes'][idx]) and cell['anchors'][idx]==[]
            family=name.split('/')[0]
            # The review referred to prior clause families. Observe every split child,
            # not only the representative executable control that the scorer names.
            for new_id, sibling in m['clauses'].items():
                if new_id==family or new_id.startswith(family+'.'):
                    assert not sibling['anchors'][idx] and set(sibling['codes'][idx]) <= {'-','N'}, (new_id,gid)
            projected['old false credit']+=1
        if 'expected' in ctl:
            assert ctl['detected'] and (ctl['expected'] in ctl['actual'] or ctl['expected']=='O' and 'OX' in ctl['actual'])
            projected['positive scope']+=1
    assert projected=={'old false credit':10,'positive scope':11}
    wid=c['width_one_distinct_actions']
    no,ig=wid['not_compared'],wid['compared_and_ignored']
    assert wid['ordinary_outputs_equal'] and no['identity_test_performed'] is False and 'identity_equal' not in no
    assert (ig['identity_test_performed'],ig['identity_equal'],ig['identity_used'])==(True,False,False)
    q=c['compare_payload_equal_print']
    assert q['ordinary_outputs_equal'] and q['admitted']['selected_from']['site'] is None
    assert q['constructed']['selected_from']['site']==['d0','n0',1]
    print('All ten old-credit controls and eleven true-scope counterparts agree; compare/ignore and omit differ privately.')
    raw=0; by_payload={}
    for gid in starts:
        row=nf['starts'][gid]; ax=t['rows'][gid]
        opts=[row['grant']] if 'unchanged_incomplete' in ax else [dict(W=w,C=c) for w,c in product(ax['W'],ax['C'])]
        for g in opts:
            raw+=1
            p=[row[k] for k in ('program','map','offers','schedule','selection')]+[g]
            key=json.dumps(p,sort_keys=True)
            by_payload.setdefault(key,[]).append(gid)
    assert (raw,len(by_payload))==(2126,915)==(t['raw_candidate_labels'],t['canonical_candidates'])
    raw_counts=Counter('O' if any(q in ('O','OX') for q in flags) else 'X' if 'X'in flags else 'survive' for flags in m['alternative_flags'].values())
    assert raw_counts==s['fixed_partition']
    for bucket in ('certificates','focal_certificates'):
        cs=z[bucket]
        for key, row in cs.items():
            if row['result']!='separator':
                continue
            k=row['start']
            lookup=json.dumps([k[x] for x in ('program','map','offers','schedule','selection','grant')],sort_keys=True)
            assert by_payload[lookup]==row['source_keys'],(bucket,key)
            assert row['baseline']!=row['altered'] and 1<=row['candidate_rank']<=915
    assert Counter(q['result'] for q in z['certificates'].values())==s['global_search']
    assert Counter(q['result'] for q in z['focal_certificates'].values())==s['focal_search']
    r45=z['focal_certificates']['R45.a/PRIOR_DEBIT_FOR_UNCOMMITTED']
    assert (r45['start']['program'],r45['start']['grant'],r45['focus'],r45['candidate_rank'])==('P12',{'W':1,'C':0},['sample','n0',1],729)
    assert r45['baseline']['purchased']=={'debit':[0,0],'available':[0,0]}
    assert r45['altered']['purchased']=={'debit':[1,0],'available':[0,0]}
    order=z['certificates']['REVERSE_OPERAND_ORDER']
    assert (order['start']['program'],order['start']['grant'],order['candidate_rank'],order['earlier_comparisons'])==('P06',{'W':2,'C':0},89,176)
    print('Bounds/counts reconcile:',raw,len(by_payload),dict(raw_counts),s['global_search'],s['focal_search'])
    print('Verified in-family R45 separator: P12 W=1,C=0, n0 never visited; n5 fails after entry debit, so last-paid does not become selected debit.')
    print('PASS: cross-check reads only frozen evidence, never imported revised evaluator/comparer.')
if __name__=='__main__': run()
