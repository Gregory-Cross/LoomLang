"""Take every check away once in PROGRAM.json. A check = a truth analysis whose 'no' arm is the literal false (all gates), plus other analyses.
1. run the author's 310 inputs; 2. for the unnoticed ones search the smallest input that my validity judgement rejects and the mutant accepts."""
from common import *;from indep import *;from t5_concrete import valid,edits,put,honest,fakes;import random,time
from collections import Counter,defaultdict
panel=[json.loads(l) for l in open(WORK+'/arch/PREDICTIONS.jsonl')]
PI=[J(r['input']) for r in panel]
def exprs(n):
    S_=PROG['definitions'][n]['sites']
    def f(s):
        x=S_[s];o=x[0]
        if o=='local':return x[1].split('.')[1] if x[1].count('.')==1 else x[1][len(n)+1:]
        if o=='literal':return x[1]
        if o=='call':return x[1]+'('+','.join(map(f,x[2]))+')'
        if o=='get':return f(x[1])+'['+f(x[2])+']'
        if o=='length':return 'len '+f(x[1])
        if o=='prim':return f'{x[1]}('+','.join(map(f,x[2]))+')'
        return o+' '+s
    return f
def gates():
    out=[]
    for n,d in PROG['definitions'].items():
        for s,x in d['sites'].items():
            if x[0]=='case_of' and x[2]=='truth':
                no=[t for i,t in x[3] if i==0][0]; g=d['sites'][no]==['literal','false']
                out.append((n,s,exprs(n)(x[1]),'gate' if g else 'branch'))
    return out
if __name__=='__main__':
    e=Eng();rng=random.Random(6);G=gates();print(len(G),Counter(g[3] for g in G))
    BO=[r['out'] for r in e.many(PI)];base=[bool(ok(dict(out=o))) for o in BO];print('unmutated accepts',sum(base))
    e.cmd('steps 3000000')
    unnoticed=[]
    for n,s,x,k in G:
        for arm in ((1,) if k=='gate' else (1,0)):
            e.mut(n,s,arm);R=e.many(PI)
            fa=[panel[i]['key'] for i,r in enumerate(R) if ok(r) and not base[i]];fr=[panel[i]['key'] for i,r in enumerate(R) if base[i] and not ok(r)]
            lab=[panel[i]['key'] for i,r in enumerate(R) if ok(r) and base[i] and r['out']!=BO[i]];odd=Counter(r['st'] for r in R);st='noticed' if fa or fr or lab else 'UNNOTICED'
            if st!='noticed':unnoticed.append((n,s,x,k,arm))
            print(st,n,s,k,'arm',arm,'|',x,'| false accepts',len(fa),fa[:2],'lost accepts',len(fr),'other label',len(lab),dict(odd) if len(odd)>1 else '',flush=True)
    json.dump(unnoticed,open(WORK+'/unnoticed.json','w'));print('unnoticed',len(unnoticed))
