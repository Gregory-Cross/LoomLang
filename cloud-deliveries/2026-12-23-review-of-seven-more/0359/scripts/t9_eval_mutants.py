"""Replay the smallest false acceptance of each lost check on the reference evaluator: original refuses, PROGRAM.json with that one test replaced by the literal true accepts."""
from common import *;import loomrun,copy
from collections import Counter
def mutate(n,s,arm):
    P=copy.deepcopy(PROG);S_=P['definitions'][n]['sites'];subj=S_[s][1]
    def kids(x): 
        o=x[0]
        return {'local':[],'literal':[]}.get(o) if o in('local','literal') else x[1:3] if o in('let','get') else x[2] if o in('call','prim') else x[1] if o=='tuple' else [x[3]] if o=='case' else [x[1]] if o=='length' else [x[1]]+[q for _,q in x[3]]
    def rm(q):
        for k in kids(S_[q]):rm(k)
        del S_[q]
    rm(subj);S_[subj]=['literal','true' if arm else 'false'];S_[subj]=S_.pop(subj)
    ids=sorted(S_);P['definitions'][n]['sites']={i:S_[i] for i in ids};return P
if __name__=='__main__':
    c=Counter()
    for q in json.load(open(WORK+'/EXTRA-REJECTS.json')):   # made by t10_extra.py from witness.json
        v=J(q['input']);a=loomrun.run(doc(v))
        for l in q['lost_checks']:
            n,s,arm=l.split(':')[0].split('/');b=loomrun.run(doc(v,prog=mutate(n,s,arm=='yes')))
            good=a['status']=='return' and not a['result'].startswith('planar') and b['status']=='return' and b['result'].startswith('planar')
            c['false claim' if q['claim_is_false'] else 'invalid, claim not false','original refuses, damaged program accepts' if good else 'NO']+=1
            if not good:print(l,a['status'],a.get('result'),b['status'],b.get('result'),b['stderr'][:200])
    print(c)
