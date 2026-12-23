"""Frozen corpus and panel generator; source documents bound separately."""
from pathlib import Path
import sys,json,random,hashlib
from benchgen import SIZES,doc,enc
e3,out=map(Path,sys.argv[1:])
out.mkdir(exist_ok=True)
checks=json.loads((e3/'checks.json').read_bytes())
group={k:[v['file'] for _,v in sorted(checks['examples'].items()) if v['outcome']==k] for k in ('return','work','construction')}
r=random.Random(31520261222)
for f,ss in SIZES.items(): (out/(f'{f}-{ss[-1]}.json')).write_bytes(enc(doc(f,ss[-1])))
for i in range(2000):
    k=i%10
    if k<5:
        f=('chain','wide','live','equal','deep')[k]
        a,b=((1,12),(8,128),(1,8),(1,8),(2,8))[k]
        n=r.randint(a,b)
        d=doc(f,n)
        if (i//10)%2==1:d['grant']={'W':r.randrange(101),'C':r.randrange(51)}
    else:
        if k<=7: p=r.choice(group[('return','work','construction')[k-5]])
        elif k==8:p=('mixed/Fail.json','derived/N-x2.json')[(i//10)%2]
        else:p=('mixed/NoRules.json','mixed/NoAnalysis.json')[(i//10)%2]
        d=json.loads((e3/p).read_bytes())
    d['batch']='DOT0315'
    d['start']=f'D{i:04}'
    (out/(d['start']+'.json')).write_bytes(enc(d))
