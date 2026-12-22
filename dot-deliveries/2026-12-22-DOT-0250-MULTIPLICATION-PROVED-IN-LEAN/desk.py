"""Finite independent numerical checks of the list equations, not Lean compilation."""
from pathlib import Path
from itertools import product as cartesian
from random import Random
from collections import Counter
import json,re,hashlib,sys
B=1<<32
M=B-1
D=Path(__file__).resolve().parent
P=D.parent
counts=Counter()
peak=0

def value(xs):
    return 0 if not xs else xs[0]+B*value(xs[1:])

# an independently calculated positional sum
def pos(xs):
    return sum(d*pow(B,i) for i,d in enumerate(xs))

def words(xs):
    return all(0<=d<B for d in xs)

def split(a,b,d,c):
    global peak
    assert words((a,b,d,c))
    v=a*b+d+c
    peak=max(peak,v)
    l,h=v%B,v//B
    assert l+B*h==v and words((l,h)) and v<=B*B-1
    counts['step_checks']+=1
    return l,h

def row(a,ys,zs,c):
    assert len(ys)==len(zs)
    if not ys:
        out=[c]
    else:
        l,h=split(a,ys[0],zs[0],c)
        out=[l]+row(a,ys[1:],zs[1:],h)
    assert len(out)==len(ys)+1
    assert words(out) and pos(out)==a*pos(ys)+pos(zs)+c
    counts['row_subproblem_checks']+=1
    return out

def overwrite(a,ys,zs,c):
    assert len(zs)>len(ys)
    if not ys:
        return [c]+zs[1:]
    v=a*ys[0]+zs[0]+c
    l,h=v%B,v//B
    return [l]+overwrite(a,ys[1:],zs[1:],h)

def rows(ys,xs,zs):
    assert len(ys)==len(zs) and words(xs+ys+zs)
    if not xs:
        out=zs[:]
    else:
        r=row(xs[0],ys,zs,0)
        out=[r[0]]+rows(ys,xs[1:],r[1:])
    assert len(out)==len(xs)+len(ys) and words(out)
    assert pos(out)==pos(xs)*pos(ys)+pos(zs)
    counts['rows_subproblem_checks']+=1
    return out

def buffer_rows(ys,xs,zs):
    assert len(zs)==len(xs)+len(ys)
    if not xs:
        return zs[:]
    k=len(ys)
    assert zs[k:]==[0]*len(xs)
    r=overwrite(xs[0],ys,zs,0)
    expected=row(xs[0],ys,zs[:k],0)+zs[k+1:]
    assert r==expected and r[k+1:]==[0]*(len(xs)-1)
    counts['overwrite_row_agreement_checks']+=1
    out=[r[0]]+buffer_rows(ys,xs[1:],r[1:])
    assert out==rows(ys,xs,zs[:k])
    counts['buffer_rows_agreement_checks']+=1
    return out

def trim_aux(xs):
    if not xs:
        out=[]
    else:
        z=trim_aux(xs[1:])
        out=[xs[0]]+z if z or xs[0] else []
    assert xs[:len(out)]==out and not any(xs[len(out):])
    assert not out or out[-1]!=0
    assert pos(out)==pos(xs)
    counts['trim_aux_checks']+=1
    return out

def trim(xs):
    out=trim_aux(xs) or [0]
    assert xs and 1<=len(out)<=len(xs)
    assert xs[:len(out)]==out and not any(xs[len(out):])
    assert out==[0] or out[-1]!=0
    assert words(out) and value(out)==pos(xs)
    counts['trim_checks']+=1
    return out

def direct(xs,ys):
    """Independent iterative indexed-array C 30–58 transcription."""
    nx,ny=len(xs),len(ys)
    z=[0]*(nx+ny)
    for i,x in enumerate(xs):
        c=0
        for j,y in enumerate(ys):
            v=x*y+z[i+j]+c
            z[i+j]=v&M
            c=v>>32
            counts['direct_inner_steps']+=1
        assert z[i+ny]==0
        z[i+ny]=c
    whole=z[:]
    while len(z)>1 and z[-1]==0:
        z.pop()
    return whole,z

def encode(n):
    ds=[]
    while n:
        n,d=divmod(n,B)
        ds.append(d)
    return ds or [0]

def canonical(xs):
    return bool(xs) and words(xs) and (len(xs)==1 or xs[-1]!=0)

def check(xs,ys,want=None):
    assert canonical(xs) and canonical(ys)
    n=len(xs)+len(ys)
    a=rows(ys,xs,[0]*len(ys))
    b=buffer_rows(ys,xs,[0]*n)
    c,d=direct(xs,ys)
    assert a==b==c and len(a)==n and words(a)
    res=trim(b)
    assert res==d==encode(pos(xs)*pos(ys))
    assert value(xs)==pos(xs) and value(ys)==pos(ys)
    assert pos(res)==pos(xs)*pos(ys)
    assert canonical(res)
    if want is not None:
        assert want==res
    counts['healthy_case_checks']+=1
    return res

def parse_list(v):
    return [int(x) for x in re.findall(r'\d+',v)]

def examples():
    lean=(D/'Multiplication.lean').read_text()
    expr=r'^example : cProduct (\[[^\]]+\]) (\[[^\]]+\]) = (\[[^\]]+\]) := by decide$'
    es=re.findall(expr,lean,re.M)
    assert len(es)==10
    return [{'xs':x,'ys':y,'want':r,'seen':check(x,y,r)} for x,y,r in
        (tuple(map(parse_list, t)) for t in es)]

def verify_inputs():
    data=json.loads((P/'public-inputs.json').read_text())
    for x in data['files']:
        b=(P/'inputs'/x['path']).read_bytes()
        assert hashlib.sha256(b).hexdigest()==x['sha256'],x['path']
    return len(data['files'])

def main():
    nfiles=verify_inputs()
    e=examples()
    alphabet=(0,1,2,B-2,B-1)
    corpus=[list(x) for n in range(1,4) for x in cartesian(alphabet,repeat=n)
            if canonical(x)]
    assert len(corpus)==125
    for x,y in cartesian(corpus,repeat=2):
        check(x,y)
    rng=Random(250)
    def random_words(n):
        return [rng.randrange(B) for _ in range(n-1)]+[
            rng.randrange(1 if n>1 else 0,B)]
    for nx,ny in cartesian(range(1,7),repeat=2):
        for _ in range(40):
            check(random_words(nx),random_words(ny))
    total=10+len(corpus)**2+6*6*40
    assert counts['healthy_case_checks']==total
    print(json.dumps({'status':'PASS on frozen finite desk panel only',
        'python':sys.version,'base':B,'inputs_verified':nfiles,
        'examples':e,'alphabet_arrays':len(corpus),'alphabet_pairs':len(corpus)**2,
        'random_pairs':6*6*40,'seed':250,'counts':dict(counts),
        'peak_model_accumulator':peak,'peak_bound':B*B-1,
        'lean_check':'NOT RUN (card explicitly forbids Lean compilation)',
        'native_c':'NOT RUN'},indent=2))

if __name__=='__main__':
    main()
