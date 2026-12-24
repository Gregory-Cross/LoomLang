"""Deterministic final-series test corpus; imports exact bound 0589 generator."""
import sys,copy,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from fresh import named, opdoc, enc, basic, structured, OPS
out=Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True)
def write(path,rows):
    with (out/path).open('wb') as f:
        for i,(kind,d) in enumerate(rows):
            if path not in ('fresh.jsonl',):
                d['start']=str(path).split('.')[0]+str(i)
            f.write(enc(d)+b'\n')
            print(path,i,kind,file=sys.stderr)
write('fresh.jsonl',((k,d) for _,k,d in named()))
def new():
    for op in OPS:
        for w in (129,257):
            x=(1<<(w-1))+7
            for y in (0,1,13,x-1):
                if op=='shl' and y>13: continue
                d=opdoc(op,x,y,'natural',(10**7,2000))
                yield f'wide-{op}-{w}',d
        for side in ('wrong-left','wrong-right'):
            yield f'{op}-{side}',opdoc(op,0,7,side)
        d=opdoc(op,0,0,'wrong-right')
        d['pool']['x']=['tuple',[]]; del d['pool']['e'];d['pool']['t']=['case','leaf',1,0,'x']
        yield f'{op}-wrong-both',d
    for y in (0,1,1<<128,1<<256):
        yield 'shl-zero',opdoc('shl',0,y,'natural',(100000,2000))
        yield 'shr-wide-amount',opdoc('shr',17,y,'natural',(100000,2000))
        if y>10:
            yield 'shl-certified',opdoc('shl',17,y,'natural',(100000,2000))
    for n in (0,1,4,16,32,60):
        pool={'e':['tuple',[]]}
        for j in range(n):
            pool['t'+str(j)]=['tuple',['e' if j==0 else 't'+str(j-1)]]
        pool['z']=0
        d=basic(pool,{'a':['local','d.p'],'r':['length','a']},'r')
        d['admissions']['h']='e' if n==0 else 't'+str(n-1)
        yield 'nest-length',d
        d=basic(pool,{'a':['local','d.p'],'b':['literal','z'],'r':['get','a','b']},'r')
        d['admissions']['h']='e' if n==0 else 't'+str(n-1)
        yield 'nest-get',d
    for k in ('matched','unmatched','get-length','analysis-tail','call-chain','let'):
        yield 'near-'+k,structured(k,13,0)
write('new.jsonl',new())
def small():
    for op in OPS:
        for j in range(10):
            yield op,opdoc(op,(j*3)%11,(j*7)%9,'natural',(100000,10000))
write('small.jsonl',small())
