"""usage: test_interp.py DELIVERY : author's 307 starts: priced and fast evaluators and my spec, against his frozen predictions (all fields)."""
import json,sys,collections
from interp import *; import spec
d=sys.argv[1];rows=[json.loads(l) for l in open(d+'/CERTIFICATES-01.jsonl')]
P={(p['id'],p['edition']):p for p in json.load(open(d+'/PREDICTIONS.json'))}
cnt=collections.Counter()
for ed in (3,4):
    pr=json.load(open(f'{d}/PROGRAM-E{ed}.json'));f=Fast(pr)
    for r in rows:
        x=val(r['input']);v,w,c,e=priced(pr,x);p=P[r['id'],ed]
        a=v.ch if v.ch in('prime','composite','unknown') else 'no'
        cnt[ed,'answer '+a]+=1
        for name,good in (('fast=priced',f(x)==v),('spec',spec.answer(x)==a),('answer',a==p['status'].replace('refused','no')),('W,C',[w,c]==p['paid']),('events',e==p['events'])):
            cnt[ed,name,good]+=1
        if a=='prime': assert spec.is_prime(x[0])
print('n, statements about composite n among the wrong rows:',sum(1 for r in rows if r['expected']=='refused' and not spec.is_prime(r['n'])),[r['id'] for r in rows if r['expected']=='refused' and not spec.is_prime(r['n'])])
for k,v in sorted(cnt.items(),key=str): print(*k,v)
