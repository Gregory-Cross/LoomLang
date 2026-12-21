"""Packet-only verification: no model or compiler imports."""
from collections import Counter
from pathlib import Path
import argparse
import json


def main():
    p=argparse.ArgumentParser()
    p.add_argument('packet', type=Path)
    args=p.parse_args()
    data=json.loads(args.packet.read_bytes())
    pred=json.loads(args.packet.with_name('PREDICTIONS.json').read_bytes())
    totals=data['totals']
    obs=data['source_order_rows']
    batches=data['runs_for_both_endings']
    assert len(pred)==len(obs)==120 and len(batches)==360
    count=Counter()
    rows=Counter()
    for rec in pred:
        ident, mode, src, entry, argument, fuel, tail=rec['fields']
        assert (mode,tail)==('primitives','-')
        got=obs[ident]
        assert got==rec['prediction']
        if got['line'] is not None:
            assert got['exception'] is None
            assert got['line'].split('\t')==[ident,'|'.join(got['fields'])+'\n']
            status,_,location,fee,failed,balance,started,log=got['fields']
            used,left=(int(n) for n in balance.split(','))
            assert used+left==int(fuel)
            assert got['balance']==[used,left] and log=='-'
            if status=='refused':
                assert used==0 and started=='0' and 'argument_conversion' not in got['reached']
            elif status=='fuel.insufficient':
                assert started=='1' and left==0 and fee=='0,0,0,1,1' and failed=='0'
                assert location==('0:-@-' if used==0 else '0:[]@12')
            elif status=='returned':
                assert (src,entry,fuel)==('identity.loom','main','2')
                assert started=='1' and used==2
            else: raise AssertionError(status)
            rows[status]+=1
        else:
            assert got['fields'] is None and got['exception'] is not None
        for order in ('single','test-first','control-first'):
            packet=batches[ident+'/'+order]
            req=packet['fields']
            ids=[f[0] for f in req]
            assert len(req)==len(set(ids))==(1 if order=='single' else 2)
            answer=packet['result']
            target_pos=int(order=='control-first')
            assert req[target_pos][1:]==rec['fields'][1:]
            if got['exception']:
                assert answer['attempted']==ids[:target_pos+1]
                assert answer['stdout']=='' and answer['exit']==2
                assert answer['stderr']=='ERROR '+got['exception'][1]+'\n'
                assert answer['exception']=={'id':ids[target_pos],'exception':got['exception']}
                expected_lines=target_pos
            else:
                assert answer['attempted']==ids
                assert answer['exit']==0 and answer['exception'] is None and not answer['stderr']
                expected_lines=len(ids)
                assert answer['stdout']==f'PROCESSED {expected_lines}\n'
            assert answer['processed_count']==answer['completed_writes']==len(answer['answer_lines'])==expected_lines
            for offset,line in enumerate(answer['answer_lines']):
                test_line=(ids[offset]+'\t'+got['line'].split('\t',1)[1]) if offset==target_pos else (
                    ids[offset]+'\treturned|N0|-|-|-|2,0|1|-\n')
                assert line==test_line
            count[('exit',answer['exit'])]+=1
            count[('writes','total')]+=expected_lines
    assert rows=={'refused':36,'fuel.insufficient':4,'returned':2}
    assert (2*count[('exit',0)],2*count[('exit',2)],2*count[('writes','total')])==(
        totals['summary_lines'],totals['error_exits'],totals['completed_answer_lines'])
    assert totals['differences_across_endings']==0
    assert len(data['mutations'])==10 and all(r['differences']>0 for r in data['mutations'].values())
    assert 2*len(batches)+sum(r['compared'] for r in data['mutations'].values())==totals['primary_plus_control']<=800
    print('PASS: 120 exported rows, 360 common logical batches, exact answer strings and captions, and 10 classified controls')


if __name__=='__main__': main()
