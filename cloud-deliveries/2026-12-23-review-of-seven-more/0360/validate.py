"""Validate graphrun against the reference evaluator: value, W, C, events; and one-short grants.
usage: validate.py LOOMRUN_DIR AUTHOR_DIR"""
import sys,json,random,collections
sys.path[:0]=[sys.argv[1]];import loomrun
from graphrun import *;import oracle
A=sys.argv[2];doc=json.load(open(A+'/PROGRAM.json'));fast=compile_fast(doc)
def rd(v): return str(v) if type(v) is int else v
def conv(c):
    f=c['f']
    return cert(f,'fac',c['a'],c['b']) if c['kind']=='factor' else cert(f,'eis',c['p'],c['shift']) if c['kind']=='eisenstein' else cert(f,'mod',[(r['p'],r['factors']) for r in c['rows']])
if __name__=='__main__':
    T=[]
    for x in json.load(open(A+'/POLYNOMIALS.json')): T.append((x['id'],conv(x['cert'])))
    for x in list(map(json.loads,open(A+'/WRONG.jsonl')))[:9]: T.append((x['id'],conv(x['cert'])))
    for x in list(map(json.loads,open(A+'/REDUCIBLE-WRONG.jsonl')))[4:44:9]: T.append((x['id'],conv(x['cert'])))
    R=random.Random(360);bad=[0,1,2,(),(0,),(0,()),(1,1,1),NONE,ORD[1],Case('zrow',0,0),Case('zrow',1,()),Case('claim',1,(2,0)),Case('answer',1,())]
    from attack import paths,put
    base=[v for _,v in T[:12]]
    for i in range(60):
        v=R.choice(base[:9]);p=R.choice(paths(v));T.append((f'kind{i}',put(v,p,R.choice(bad))))
    author={}
    for l in open(A+'/MODEL.jsonl'):
        j=json.loads(l);author[j['id']]=(j['W'],j['C'],j['E'])
    cnt=collections.Counter()
    for k,v in T:
        try: r,W,C,E=metered(doc,v,cap=100000)
        except (Budget,RecursionError):
            e=loomrun.run(start(doc,v,20000,20000));cnt['no end in model, evaluator '+e['status']]+=1;continue
        assert fast(v)==r
        e=loomrun.run(start(doc,v,W,C));ok=e['status']=='return' and rd(e['result'])==show(r) and e['paid']==[W,C] and e['commits']==E and (k not in author or author[k]==(W,C,E))
        cnt['agree '+('accept' if type(r) is Case and r.n=='answer' else 'refuse '+show(r)) if ok else 'DISAGREE']+=1
        if not ok: print(k,show(v),r,W,C,E,e['status'],e.get('result'),e['paid'],e['stderr'])
        if k[0]=='P' or k.startswith('kind') and R.random()<.2:
            for g in((W-1,C),(W,C-1)):
                if min(g)<0: continue
                e=loomrun.run(start(doc,v,*g));cnt['one short -> '+e['status']]+=1
    print(len(T),dict(cnt))
