"""Start documents round the delivered program.json, by this reader's own code. usage: docs.py program.json OUTDIR"""
import json,sys,copy
from pathlib import Path
P=json.loads(Path(sys.argv[1]).read_text());out=Path(sys.argv[2]);out.mkdir(exist_ok=True)
def doc(v,W=10**9,C=10**9,change=None):
    t=copy.deepcopy(P);change and change(t);pool=t['pool'];seen={json.dumps(x):k for k,x in pool.items()}
    def put(x):
        x=['tuple',[put(y) for y in x]] if type(x) is list else x;s=json.dumps(x)
        if s not in seen:seen[s]='q%d'%len(pool);pool[seen[s]]=x
        return seen[s]
    r=put(v)
    return dict(batch='b',start='s',context=dict(admission='a',admission_map='m',build='b',export='b',program='p',scope='serial-root',schedule='no-external-interruption',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair')),pool=pool,admissions={'i':r},offered=['i'],grant=dict(W=W,C=C),declarations=t['declarations'],program=t['program'],selection=['check','entry',1],builtin_pool=t['builtin_pool'])
good=[[0,1],[2,3],[0,2],[1,3],[1,2]]
def swap(t):   # one and for one or in the comparator
    s=next(x for x in t['program']['definitions']['step']['sites'].values() if x[:2]==['prim','and']);s[1]='or'
D={'yes4':doc([4,good]),'no4':doc([4,good[1:]]),'n0':doc([0,[]]),'n1':doc([1,[]]),'n2empty':doc([2,[]]),'reversed':doc([2,[[1,0]]]),'outside':doc([2,[[0,2]]]),'shape':doc([2,[[0,1]],7]),'nat':doc(5),'netnat':doc([2,3]),
   'short':doc([4,good],W=1000),'PLANTED-swap':doc([4,good],change=swap)}
for k,v in D.items():(out/(k+'.json')).write_text(json.dumps(v,separators=(',',':'),ensure_ascii=False))
