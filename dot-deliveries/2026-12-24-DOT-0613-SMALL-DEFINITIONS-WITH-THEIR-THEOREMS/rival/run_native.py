#!/usr/bin/env python3
"""Post-freeze only: same-input E3 measurement, no E4 comparison inspection."""
import sys,json,pathlib,time
P=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'delivery'))
from native import cases,run
from generate import OPS,document,expected
EV='/tmp/loom-q0595-native/evaluator';LOCK='loom-workshop-r5/build.lock'
def norm(x):
    if x==('tuple',):return ()
    return x
out=P/'MEASUREMENTS.jsonl'; seen=set()
if out.exists():seen={json.loads(l)['id'] for l in out.read_text().splitlines()}
for k in OPS:
    for i,raw in enumerate(cases(k)):
        a=[norm(x) for x in raw];id=f'e3-{k}-{i:02d}'
        if id in seen:continue
        d=document(k,a,id,10**8,10**8)
        r=run(d,EV,LOCK); want=expected(k,a)
        row={'id':id,'op':k,'args':a,'expected':want,**r,'matches':r.get('result')==want and r.get('complete') is True}
        with out.open('a') as f:f.write(json.dumps(row,ensure_ascii=False)+'\n')
        print(id,row['matches'],row.get('paid'),row.get('reason'),flush=True)
