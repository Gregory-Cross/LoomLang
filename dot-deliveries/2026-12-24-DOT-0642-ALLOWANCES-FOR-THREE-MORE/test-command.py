import json,pathlib,sys
from candidate import command
D=pathlib.Path(__file__).parent
main=json.loads((D/'PANEL.json').read_text());extra=json.loads((D/'EXTRA-PANEL.json').read_text())
prices={x['id']:x['paid']for f in ['MODEL.json','EXTRA-MODEL.json']for x in json.loads((D/f).read_text())}
for r in main+extra:
 a=command(r['number'],{'data':r['data']},True)
 assert a['status']=='no proved number' and list(a['count'])==prices[r['id']]
 if r['number']=='12'and r['data']['question']['claim']=='mod':assert a['draft'] is None
 else:assert all(x>=y for x,y in zip(a['draft'],a['count']))
print(len(main+extra),'command rows retain no proved number and exact model pair; both mod rows no draft')
# genuine malformed input rejected through adapter, no numeric grant
for num,data in [('08',dict(question=dict(n=1,claim='prime'),evidence=dict(proof={'leaf':True}))),('10',dict(question=dict(d=4,x=2,y=1,claim='plus'),evidence=dict(a0=2,period=[]))),('12',dict(question=dict(coefficients=[1,2],claim='eisenstein'),evidence=dict(prime=2,shift=0)))]:
 try:command(num,dict(data=data))
 except ValueError:pass
 else:raise AssertionError(num)
print('3 non-domain inputs refused by unchanged adapter')
