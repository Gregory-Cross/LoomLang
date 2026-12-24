"""Input-size bound for exact E4 0568 program08, bound 0572 P08.
Input content: int, tuple, or ('case',name,count,ordinal,payload).
No evaluator; only structural inspection and binary widths. See PROOF.md.
"""
from pathlib import Path
import json
COUNTS=json.loads(Path(__file__).with_name('STATIC-COUNTS.json').read_text())
def bits(n): return max(1,n.bit_length())
def iscase(v):return type(v)==tuple and len(v)==5 and v[0]=='case'
def istuple(v):return type(v)==tuple and not iscase(v)
def is_tag(v,name,count,j):return iscase(v) and v[1:4]==(name,count,j)
def width(v):
    if type(v)==int and v>=0:return bits(v)
    if iscase(v):return width(v[4])
    if istuple(v):return max([bits(len(v))]+[width(x) for x in v])
    raise ValueError('not a finite content value')
def plus(*ps):return tuple(sum(p[k] for p in ps) for k in range(2))
def times(k,p):return (k*p[0],k*p[1])
def mx(*ps):return tuple(max(p[k] for p in ps) for k in range(2))
def tariffs(D):
    P=bits(2*(2*D+2))
    # ordinary operands at most D digits; product compare can use one 2D-digit operand.
    cmp=(4*D+4+4*P,2)
    cmp2=mx(cmp,(3*D+4+4*bits(2*(3*D+2)),2))
    return {'read':(1,0),'call':(1,0),'get':(D+2,0),'length':(D+1,D),
        'compare':cmp,'cmp-product':cmp2,
        'sub':(5*D+2+4*P,D),'add':(5*D+3+4*P,D),
        'mul':(D*D+10*D+8*P,2*D),
        'divmod':(D*D+14*D+13+8*bits(2*(3*D+2)),2*D+4),
        'shr':(3*D+2+4*bits(2*(D+2)),D),
        'band':(D+4+4*bits(2*(D+3)),1)}
def local(name,T):
    cs=COUNTS[name]
    out=plus(*(times(n,T[k]) for k,n in cs.items() if k in T))
    if name in ('rows','check1','prod'):
        # one special comparison observes q*t, factor product, or acc*q
        out=plus(out,(T['cmp-product'][0]-T['compare'][0],0))
    return out
def components(D):
    T=tariffs(D)
    L=lambda n:local(n,T)
    mul=L('mul')
    mmul=plus(L('mmul'),(0,0)) # mul here is a primitive, not a call
    pow=plus(L('pow'),times(D,plus(L('powbin'),times(2,mmul))),L('powbin_end'))
    prod=plus(times(D,plus(L('prod'),mul)),L('prod_end'))
    return dict(check0=plus((1,0),L('check0')),check1=plus((1,0),L('check1'),mul),
                check2=plus((1,0),L('check2')),leaf=L('prime0'),
                internal=plus(L('prime1'),L('rows_end'),pow),
                row=plus(L('rows'),mul,pow,prod))
def cert_size(c):
    """Count potential internal/leaf accesses and rows; never test numerical validity."""
    if not is_tag(c,'pcert',2,1):return (1,0,0)
    p=c[4];l,i,r=0,1,0
    if istuple(p) and len(p)==2 and istuple(p[1]):
        r=len(p[1])
        for row in p[1]:
            if istuple(row) and len(row)==4:
                ll,ii,rr=cert_size(row[3]);l+=ll;i+=ii;r+=rr
    return l,i,r
def size(v):
    D=max(3,width(v))
    if istuple(v) and len(v)==2 and is_tag(v[1],'claim',3,0):
        return D,0,*cert_size(v[1][4])
    if istuple(v) and len(v)==2 and is_tag(v[1],'claim',3,1):return D,1,0,0,0
    return D,2,0,0,0
def bound(v):
    D,route,l,i,r=size(v)
    c=components(D)
    return plus(c['check'+str(route)],times(l,c['leaf']),times(i,c['internal']),times(r,c['row']))
if __name__=='__main__':
    for D in (3,4,8,16):
        print(D,components(D))
