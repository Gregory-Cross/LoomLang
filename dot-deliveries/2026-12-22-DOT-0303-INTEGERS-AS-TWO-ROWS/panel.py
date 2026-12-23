import json,sys,hashlib
from pathlib import Path
from itertools import product
from library import *
from formulas import price
sys.setrecursionlimit(12000)
D=Path(__file__).resolve().parent
def ediv(a,b):
    if not b:return [0,a]
    r=a%abs(b);return [(a-r)//b,r]
def oracle(op,args):
    a=args[0];b=args[1] if len(args)>1 else None
    if op=='fromnat':return a
    if op=='size':return abs(a)
    if op=='neg':return -a
    if op=='add':return a+b
    if op=='sub':return a-b
    if op=='cmp':return 0 if a<b else 2 if a>b else 1
    if op=='mul':return a*b
    if op=='div':return ediv(a,b)
    q,r=args[2:]
    return int((q==0 and r==a) if b==0 else (a==q*b+r and 0<=r<abs(b)))
def cases():
    for x in range(7):yield 'small','fromnat',[x]
    for x in range(-6,7):
        for op in ('neg','size'):yield 'small',op,[x]
    for a,b in product(range(-6,7),repeat=2):
        for op in ('add','sub','cmp','mul','div'):yield 'small',op,[a,b]
        q,r=ediv(a,b)
        yield 'small','check',[a,b,q,r]
    A=10**39+123456789012345678901234567890123456789
    B=10**39+987654321098765432109876543210987654321
    # both exactly 40 decimal digits; A/B, A/short, short/B, equal cases
    assert len(str(A))==40 and len(str(B))==40
    pairs=set()
    for a,b in ((A,B),(B,A),(A,17),(17,B),(A,A),(A,0),(0,B)):
        for s,t in product((-1,1),repeat=2):pairs.add((s*a,t*b))
    # one very long quotient and one substantial quotient-plus-divisor for cost comparison
    C=10**19+1234567890123456789
    for s,t in product((-1,1),repeat=2):pairs.add((s*B,t*C))
    for x in (A,-A,B,-B):
        for op in ('neg','size'):yield 'long',op,[x]
    for x in (A,B):yield 'long','fromnat',[x]
    for a,b in sorted(pairs):
        for op in ('add','sub','cmp','mul','div'):yield 'long',op,[a,b]
        q,r=ediv(a,b);yield 'long','check',[a,b,q,r]
    # Distinct negative controls; signed rows always valid, claim invalid.
    for a,b in [(-6,-4),(-6,4),(6,-4),(6,4),(-6,0),(6,0),(0,0),(-A,-B),(B,17)]:
        q,r=ediv(a,b)
        changes={(q+1,r),(q-1,r),(q,r+1)}
        if b:
            changes|={(q,-1),(q,abs(b)),(q-1,r+b)} # equation-only false control when b positive
        for q1,r1 in sorted(changes):
            args=[a,b,q1,r1]
            if oracle('check',args)==0:yield 'bad-claim','check',args
def audit(doc):
    ds=doc['program']['definitions'];counter=Counter()
    for name,f in ds.items():
        ps=f['parameters'];ss=f['sites'];seen=set()
        assert len(set(ps))==len(ps) and not set(ps)&set(ss)
        def walk(s,env):
            assert s in ss and s not in seen
            seen.add(s);op,*a=ss[s];counter[op]+=1
            if op=='local':assert a[0] in env;return
            if op=='literal':assert a[0] in doc['pool'];return
            if op=='let':
                walk(a[0],env);walk(a[1],env|{name+'.'+s});return
            if op=='case_of':
                walk(a[0],env)
                n={'order':3,'zrow':2,'zcmd':len(ops)}[a[1]]
                assert len(a[2])==n and {j for j,b in a[2]}==set(range(n)) and a[3] is None
                for i,(j,b) in enumerate(a[2]):walk(b,env|{name+'.'+s+'.b'+str(i)})
                return
            if op=='call':
                assert len(a[1])==len(ds[a[0]]['parameters'])>0;cs=a[1]
                for c in cs:
                    while ss[c][0]=='let':c=ss[c][2]
                    assert ss[c][0] in ('local','literal','call','prim','case','tuple','get')
                counter['arg-pos']+=len(cs)
            elif op=='prim':assert a[0] in ('add','sub','compare');cs=a[1]
            elif op=='get':cs=a
            elif op=='tuple':cs=a[0]
            elif op=='case':cs=[a[2]]
            else:raise ValueError(op)
            if op in ('prim','get'):
                for c in cs:
                    while ss[c][0]=='let':c=ss[c][2]
                    assert ss[c][0]!='case_of'
            for c in cs:walk(c,env)
        if 'root' in f:walk(f['root'],set(name+'.'+p for p in ps))
        else:
            assert len(f['rules'])==17 and all(p[0]=='var' for p in f['rules'][-1]['patterns'])
            for i,rule in enumerate(f['rules']):
                assert len(rule['patterns'])==len(ps)
                pats=rule['patterns']
                vs=[p[1] if p[0]=='var' else p[3][0][1] for p in pats]
                assert len(set(vs))==len(vs)
                walk(rule['body'],{name+'.r'+str(i)+'.'+p for p in vs})
        assert len(seen)==len(ss)
    print('Static graph',len(ds),'defs',dict(counter))
def main():
    doc=compile_defs();audit(doc);(D/'PROGRAM.json').write_bytes(encode(doc))
    records=[]
    for i,(co,op,args) in enumerate(cases(),1):
        key=f'{i:04d}-{op}'
        assert i<=2000
        want=oracle(op,args);m=Meter(doc);raw=m.run(op,args);got=decode(op,raw)
        if want!=got:raise AssertionError(('VALUE',i,op,args,want,got))
        pp=price(op,args)
        if pp!=(m.W,m.C):raise AssertionError(('PRICE',i,op,args,pp,(m.W,m.C)))
        start=make_start(doc,op,args,m.W,m.C,key)
        b=encode(start)
        row={'key':key,'cohort':co,'op':op,'args':args,'value':want,'shown':display(raw),'W':m.W,'C':m.C,'E':m.E,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)}
        records.append(row)
        if i==1 or (op not in {t['op'] for t in records[:-1]}):
            (D/('EXAMPLE-'+op+'.json')).write_bytes(b)
    for k in range(0,len(records),400):
        with (D/f'PREDICTIONS-{k//400+1:02}.jsonl').open('w') as f:
            for row in records[k:k+400]:f.write(json.dumps(row,separators=(',',':'))+'\n')
    print('MODELED',len(records), 'cases',dict(Counter((r['cohort'],r['op']) for r in records)))
    print('EVENTS',sum(r['E'] for r in records),'MAX',max(r['E'] for r in records))
if __name__=='__main__':main()
