"""Post-reveal comparison to 0207's prior logical results and a grant control."""
from pathlib import Path
import json
from collections import Counter
from run import result, family
D=Path(__file__).parent
old=json.loads(next((D.parent/'inputs/dot-deliveries').glob('*/logical-comparison.json')).read_text())
rows={}
for p in D.glob('FROZEN-RECORDS-*.jsonl'):
    for l in p.read_text().splitlines():
        r=json.loads(l)
        if r['observer']=='linked-exact':rows[Path(r['path']).name]=r['record']
comparisons=[]
for r in old:
    a=r['copy'];b=rows[r['file']]
    for key in ('paid','remaining','ordinary','linked-exact'):
        assert a[key]==b[key],(r['file'],key)
    ae=[x for x in a['trace'] if x['kind']=='event'];be=[x for x in b['trace'] if x['kind']=='event']
    assert len(ae)==len(be)
    for x,y in zip(ae,be):
        for k in ('operation','debit','post','effect','result_name','interned','operands'):
            assert x.get(k)==y.get(k),(r['file'],k)
        assert x.get('requested')==y.get('request')
    comparisons.append({'file':r['file'],'events':len(ae),'unchanged':True})
print('0207 comparable starts',len(comparisons),'equal common priced rows',sum(r['events'] for r in comparisons))
(D/'PRIOR-COMPARISON.json').write_text(json.dumps(comparisons,indent=2)+'\n')

# Expected independent pencil totals from bound E3 mixed starts.
expected={'MixA.json':([56,4],[0,0]),'MixB.json':([43,6],[0,0]),'Fail.json':([3,0],[0,0]),
          'G28.json':([9,4],[11,6]),'G28C.json':([6,2],[3,1]),'G28W.json':([6,2],[2,2]),'G28WC.json':([6,2],[2,1])}
for fn,(paid,left) in expected.items():
    assert rows[fn]['paid']==paid and rows[fn]['remaining']==left
assert rows['G28C.json']['end']['axis']=='construction'
assert rows['G28WC.json']['end']['axis']=='work'
assert rows['Fail.json']['ordinary']['failure']=={'definition':'f','arguments':[0],'held':[]}
print('seven hand-derived mixed totals and three terminal controls PASS')

def strip(x):
    if type(x) is dict:return {k:strip(v) for k,v in x.items() if k not in ('pre','post','remaining','available')}
    if type(x) is list:return [strip(v) for v in x]
    return x
count=Counter()
for f in range(8):
    for x in (2,3,6):
        for y in (21,22,23,24):
            d=family(f,x,y)
            d['grant']={'W':5000,'C':500}
            s,a=result(d,'linked-exact')
            d['grant']={'W':5100,'C':520}
            t,b=result(d,'linked-exact')
            assert s['status']==t['status']=='equal',(f,x,y,s,t)
            assert s['terminal'] in ('returned','failure','guard-failure')
            for i in range(2):
                assert strip(a[i])==strip(b[i]),(f,x,y,i)
                assert [u-v for u,v in zip(b[i]['remaining'],a[i]['remaining'])]==[100,20]
            count[s['terminal']]+=1
print('sufficient grant +100W +20C, both models:',sum(count.values()),dict(count),'PASS')
