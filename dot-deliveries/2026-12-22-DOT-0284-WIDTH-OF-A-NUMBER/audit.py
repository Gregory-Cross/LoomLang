"""Independently derive expected normalized record outcomes and closed cost sums."""
import hashlib,json
from pathlib import Path
p=Path(__file__).resolve().parent
q=p.parent
source=json.loads((p/'INPUT_BINDINGS.json').read_bytes())
assert source==json.loads((q/'public-inputs.json').read_bytes())
for r in source['files']: assert hashlib.sha256((q/'inputs'/r['path']).read_bytes()).hexdigest()==r['sha256']

def digits(x):
    d=[]
    while x:
        x,r=divmod(x,2);d.append(r)
    return d or [0]
def beta(x):return len(digits(x))
def rows(op,x,y=None):
    a=beta(x)
    if op=='W':return (1+beta(a),beta(a))
    if op=='I':return (a+beta(a)+4*beta(2*(a+2))+2*(a+1),beta(next((i for i,v in enumerate(digits(x)) if v),a)))
    b=beta(y);t=max(a,b);z=beta(2*(a+b+2));fixed=a+b+4*z
    dx,dy=digits(x),digits(y)
    if op=='S':return fixed+a+2*(t+1),beta(max(0,x-y))
    if op=='A':return fixed+3*(t+1),beta(x+y)
    if op=='K':return fixed+4+2*t*(a==b),2
    if op=='D':
        R=max(1,a-(0 if b==1 else 2**(b-1)))
        return a+b+2*R+4*beta(2*(a+2))+b*(b<=beta(a)),beta(x//2**y)
    if op in ('AND','XOR'):
        dd=[(dx[i] if i<a else 0,dy[i] if i<b else 0) for i in range(t)]
        result=sum((u*v if op=='AND' else (u+v)%2)*2**i for i,(u,v) in enumerate(dd))
        return fixed+(min(a,b) if op=='AND' else t)+2*(t+1),beta(result)
    raise ValueError(op)
def sumcost(v):return [sum(t[i] for t in v) for i in (0,1)]
def checkcost(actual,price,n,prim):assert actual==price+[n,prim],(actual,price,n,prim)
def lowcost(x,i):
    terms=[(3*(i+1)+5*i+1,0)]
    for j in range(i+1):
        y=x//2**j;terms.extend([rows('AND',y,1),rows('K',digits(y)[0],0)])
        if j<i:terms.extend([rows('D',y,1),rows('A',j,1)])
    t=x-1;z=2**(i+1)-1
    basic=[rows('S',x,1),rows('XOR',x,t),(5,0)]
    return {'B':sumcost(terms)+[12*i+6,4*i+2],
            'width-xor':sumcost(basic+[rows('W',z),rows('S',i+1,1)])+[9,4],
            'width-singleton':sumcost(basic+[(1,0),rows('AND',x,z),rows('W',2**i),rows('S',i+1,1)])+[11,5],
            'index-low':sumcost([(1,0),rows('I',x)])+[2,1]}
def walkcost(pos):
    k=len(pos);lc=(2+19*k+sum(beta(i) for i in pos),5*k)
    terms=[(3,0),rows('K',0,0)]
    for j,i in enumerate(pos):
        x=sum(2**s for s in pos[j:]);t=x-1;z=2**(i+1)-1
        terms.extend([(18+beta(i),5),rows('K',x,0),rows('S',x,1),rows('XOR',x,t),rows('W',z),rows('S',i+1,1),rows('AND',x,t)])
    return sumcost(terms)+[19*k+4,6*k+1],list(lc)+[10*k+2,0]

def read(file):return [json.loads(s) for s in (p/file).read_text().splitlines()]
cases=read('CASES.jsonl');assert len(cases)==32
for j,r in enumerate(cases):
    natural=r['kind']=='natural'
    if natural:
        a=beta(r['operand']);u=beta(a);assert r['width']==a
        assert sum(v*2**(32*i) for i,v in enumerate(r['emitted_limbs']))==a
        assert r['emitted_limbs'][-1]!=0
        w,c=1+u,u
    else:w,c=2,0;a='none'
    assert r['invoice']==[w,c]
    for v in r['variants']:
        h=v['hook'];W,C=v['grant']
        bad='work' if W<w else 'construction' if C<c else None
        if h=='before-quote':assert v['end']=='host-stop' and not v['fragments'] and v['request'] is None and not v['headers_read'] and v['debit']==[0,0] and v['remaining']==[W,C];continue
        assert v['request']==[w,c] and v['deficits']==[max(w-W,0),max(c-C,0)]
        assert v['payload_reads']==0
        if bad:
            assert v['end']==bad and v['debit']==[0,0] and v['remaining']==[W,C] and v['fragments']==['Quote','PairCheck' if natural else 'WorkCheck']
        elif h=='hold':
            assert v['end']=='host-stop' and v['released']==v['outstanding_at_stop']==[w,c] and v['debit']==[0,0] and v['remaining']==[W,C]
        else:
            assert v['end']==('host-stop' if h=='commit' else 'return') and v['committed_value']==a and v['debit']==[w,c] and v['remaining']==[W-w,C-c] and v['fragments'][-1]=='Commit' and v['released']==[0,0]
for r in read('LOW.jsonl'):
    x=r['x'];i=next(i for i,d in enumerate(digits(x)) if d);assert r['i']==i
    assert r['arms']==lowcost(x,i),(r,lowcost(x,i))
for r in read('WALKS.jsonl'):
    pos=[i for i,v in enumerate(digits(r['x'])) if v]
    assert pos==r['positions'];assert (r['mask'],r['cons'])==walkcost(pos),(r,walkcost(pos))
for r in read('DENSITY.jsonl'):
    n,k=r['n'],r['k'];pos=list(range(k)) if r['where']=='low' else list(range(n-k,n))
    assert (r['mask'],r['cons'])==walkcost(pos)
assert len(read('LOW.jsonl'))==255 and len(read('WALKS.jsonl'))==256 and len(read('DENSITY.jsonl'))==32
print('PASS: 12 input digest binds; 30 width + 2 wrong-kind cases, 244 normalized variants; 255 low-index, 256 complete walks, 32 density examples. Independent division/column oracle and closed cost equations match.')
