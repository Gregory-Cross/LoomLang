"""Replay output of the new desk models only. Check invariants independently of the engines."""
import json
from pathlib import Path
from collections import Counter
from direct import Direct
from machine import Machine
from panel import family,new_cases,old_controls
from itertools import product
D=Path(__file__).parent
def reconcile(grant,record):
    paid=[0,0];K=list(grant);ordinal=0
    for x in record['trace']:
        if x['kind']!='event':continue
        assert x['pre']==K
        q=x['debit'];paid=[paid[i]+q[i] for i in range(2)];K=[K[i]-q[i] for i in range(2)]
        assert all(i>=0 for i in K) and x['post']==K
        if q!=[0,0]:
            ordinal+=1;assert x['ordinal']==ordinal and q[0]>0 and 'Commit' in x['phases']
        else:assert 'Commit' not in x['phases']
    assert record['paid']==paid and record['remaining']==K
def main():
    roots=json.loads((D/'OLD-HAND-CONTROLS.json').read_text())
    old={r['old_hand_control']:r['record'] for r in roots}
    assert sum(x['kind']=='replacement' for x in old['tail replacement']['trace'])==2
    assert [x['check'] for x in old['guard accepts']['trace'] if x['kind']=='guard-state']==['membership(1)','condition(1)']
    assert [x['check'] for x in old['guard rejects']['trace'] if x['kind']=='guard-state']==['membership(1)']
    assert not any(x.get('op')=='call' for x in old['guard rejects']['trace'])
    assert 'ConstructionCheck' in old['arithmetic C only']['trace'][-1]['phases']
    assert old['natural get decision']['trace'][-1]['witness']==[0,0,False,True]
    assert old['entry unpaid']['trace'][0]['loc'][-1] is None
    print('7 extra old hand-row conditions confirmed')
    new={r['expected']['name']:r for r in json.loads((D/'NEW-CASES.json').read_text())}
    for r in new.values():reconcile(r['expected']['doc']['grant'],r['record'])
    for label in ('unpaid-test','cut-in-committed-test','test-unmatched','first-accept-second-test-cut','nontruth-unreached'):
        r=new[label]['record'];last=[x for x in r['trace'] if x['kind']=='guard-state'][-1]
        assert last['original']==r['end']['loc'],label
        assert not any(x.get('op')=='call' and x['loc'][:2]==['d','r'] for x in r['trace'])
    r=new['rejected-condition']['record'];assert r['end']['definition']=='f' and r['end']['guard']=='condition(1)' and r['end']['args']==[1]
    r=new['accepted-then-unpaid-written']['record'];assert r['trace'][-1]['op']=='call' and r['trace'][-1]['debit']==[0,0]
    print('20 new prefix conservation checks; 5 propagated locus/written-quote controls; rejection payload and next unpaid written quote')
    # A fresh sufficient-grant test of ordinary valid finite programs, not old exact records.
    tested=0
    for f,x,y in product(range(8),range(1,7),range(21,24)):
        d={**family(f,x,y),'grant':(10000,1000)};e={**d,'grant':(10011,10003)}
        a=Direct(d).run();b=Machine(e).run()
        assert a['end']['kind'] in ('return','failure','guard-failure')
        assert a['end']==b['end'] and a['paid']==b['paid'] and a['ordinary']==b['ordinary']
        assert [a['remaining'][i]+[11,9003][i] for i in range(2)]==b['remaining']
        assert [a['linked']['available'][i]+[11,9003][i] for i in range(2)]==b['linked']['available']
        assert a['linked']['selected_debit']==b['linked']['selected_debit']
        def strip(r):
            return [{k:v for k,v in x.items() if k not in ('pre','post')} for x in r['trace']]
        assert strip(a)==strip(b)
        reconcile(d['grant'],a);reconcile(e['grant'],b);tested+=1
    print(tested,'fresh sufficient-grant pairs, 2*pair count prefix conservation I/O checks')
if __name__=='__main__':main()
