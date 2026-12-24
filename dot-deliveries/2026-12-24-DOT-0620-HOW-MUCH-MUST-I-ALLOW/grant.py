#!/usr/bin/env python3
"""Proposed offline allowance calculator for selected exact shelf graphs.
No evaluation of submitted program, no searching for certificates.
Supports finite admitted user values on 01–07 and adapter-shaped 08 prime certificates
for the exact *joined E4 graph* only, not legacy E3 08.
"""
import argparse,json
from pathlib import Path
def need(p,msg):
    if not p: raise ValueError(msg)
def bits(n): return max(1,n.bit_length())
def natural(x):return type(x) is int and x>=0
def nat(x):
    need(natural(x),'expected natural')
    return x
def tag(n,j,p=()):return ('case',n,j,p)
def case(v):return type(v) is tuple and len(v)==4 and v[0]=='case'
def tup(v):return type(v) is tuple and not case(v)
def h(v):return bits(v) if natural(v) else 1
NONE=tag('option',0)
def value(v):
    if natural(v):return v
    if type(v) is list:return tuple(value(w) for w in v)
    need(type(v) is dict and set(v)=={'case','number','payload'} and type(v['case']) is str,'expected shelf value')
    return tag(v['case'],nat(v['number']),value(v['payload']))
def plus(*ps):return tuple(sum(p[k] for p in ps) for k in range(2))
def times(n,p):return n*p[0],n*p[1]
def pw(a,b):return bits(2*(a+b+2))
def prim(op,x,y):
    if not(natural(x) and natural(y)):return (h(x)+h(y)+1,0),NONE
    a,b=bits(x),bits(y);m=max(a,b);p=pw(a,b)
    if op=='add':
        z=x+y;return (a+b+3*(m+1)+4*p,bits(z)),z
    if op=='sub':
        z=max(0,x-y);return (2*a+b+2*(m+1)+4*p,bits(z)),z
    if op=='compare':return (a+b+4+4*p+(2*m if a==b else 0),2),tag('order',0 if x<y else 1 if x==y else 2)
    raise ValueError(op)
def cost(op,x,y):return prim(op,x,y)[0]
def length(x):
    return ((1+bits(len(x)),bits(len(x))),len(x)) if tup(x) else ((h(x)+1,0),NONE)
def get(x,i):
    return ((2+bits(i),0),x[i]) if tup(x) and i<len(x) else ((h(x)+bits(i)+1,0),NONE)
def small(k,x):
    if k==1:return plus((3,0),cost('add',x,2))
    if k==2:return plus((4 if natural(x) else 3,0),cost('compare',x,6))
    if k==3:
        if not natural(x):return plus((5,0),cost('compare',x,0))
        if x>1_000_000:raise ValueError('exact recurrence too long; choose smaller input or a proved size bound')
        s=0;p=plus((6,0),cost('compare',0,0))
        for i in range(1,x+1):
            p=plus(p,(6,0),cost('compare',i,0),cost('sub',i,1),cost('add',i,s))
            s+=i
        return p
    if k==4:
        q,l=length(x)
        def test(i):return plus((2,0),q,cost('compare',i,l))
        if not tup(x):return plus((4,0),test(0))
        p=plus((5,0),test(len(x)));s=0
        for i in reversed(range(len(x))):
            a,sn=prim('add',x[i],s)
            p=plus(p,test(i),(6,0),get(x,i)[0],cost('add',i,1),a);s=sn
        return p
    if k==5:return (4,0)
    g0,a=get(x,0);g1,b=get(x,1)
    if k==6:
        q,z=prim('add',b,b)
        return plus((8+(natural(a) and natural(b)),0),g0,g1,q,cost('compare',z,a))
    if k==7:
        tail=(0,0)
        if natural(a) and natural(b):
            if a==b:tail=(1,0)
            elif a>b:tail=plus((2,0),cost('sub',a,b))
        return plus((10,0),g0,g1,cost('compare',a,b),tail)
    raise ValueError('no small exact formula')
def prime_width(v):
    if natural(v):return bits(v)
    if case(v):return prime_width(v[3])
    if tup(v):return max([bits(len(v))]+[prime_width(w) for w in v])
    raise ValueError('not a finite Loom value')
def cert(p):
    if type(p) is dict and set(p)=={'leaf'}:
        need(p['leaf'] is True,'expected leaf true');return tag('pcert',0)
    need(type(p) is dict and set(p)=={'g','factors'} and type(p['factors']) is list,'expected prime certificate shape')
    out=[]
    for r in p['factors']:
        need(type(r) is dict and set(r)=={'q','k','t','proof'},'expected prime factor row')
        out.append((nat(r['q']),nat(r['k']),nat(r['t']),cert(r['proof'])))
    return tag('pcert',1,(nat(p['g']),tuple(out)))
def counts(v):
    if not(case(v) and v[1:3]==('pcert',1)):return 1,0,0
    p=v[3];l,i,r=0,1,0
    if tup(p) and len(p)==2 and tup(p[1]):
        r=len(p[1])
        for row in p[1]:
            if tup(row) and len(row)==4:
                a,b,c=counts(row[3]);l+=a;i+=b;r+=c
    return l,i,r
def prime_bound(data):
    need(type(data) is dict and set(data)=={'question','evidence'},'expected question/evidence')
    q,e=data['question'],data['evidence']
    need(type(q) is dict and set(q)=={'n','claim'} and q['claim']=='prime' and nat(q['n'])>=2 and type(e) is dict and set(e)=={'proof'},'expected shelf prime input')
    c0=cert(e['proof']);x=(q['n'],tag('claim',0,c0));D=max(3,prime_width(x));L,I,R=counts(c0)
    p=bits(4*D+4);q=bits(6*D+4)
    r=(1,0);g=(D+2,0);l=(D+1,D);c=(4*D+4+4*p,2)
    e=(max(c[0],3*D+4+4*q)-c[0],0)
    s=(5*D+2+4*p,D);a=(5*D+3+4*p,D);m=(D*D+10*D+8*p,2*D);v=(D*D+14*D+13+8*q,2*D+4)
    h0=(3*D+2+4*bits(2*D+4),D);b=(D+4+4*bits(2*D+6),1)
    M=plus(times(2,r),m);H=plus(times(4,r),m,v,g)
    P=plus(times(5,r),times(D,plus(times(20,r),times(3,c),b,h0,times(2,H))),times(3,r),c)
    T=plus(times(D,plus(times(15,r),times(2,c),e,s,M)),times(4,r),c)
    check0=plus(times(16,r),l,times(2,g),times(2,c),(1,0)) # joined e4/05 adds one W
    leaf=plus(times(13,r),times(4,c),l)
    internal=plus(times(50,r),times(10,c),times(2,g),s,times(2,l),times(5,r),times(2,c),P)
    row=plus(times(74,r),times(14,c),e,times(5,g),a,l,M,P,T)
    return plus(check0,times(L,leaf),times(I,internal),times(R,row))
def rows_bound(n,m):
    b=(n-1).bit_length() if n>0 else 0
    k=128*(n+m+10)*(4+(m+1)*(b+6));return k,k
def formula(k,data,edition='E4'):
    if k in range(1,8):
        need(edition=='E4' or (edition=='E3' and k<=5),'formula edition not established')
        return small(k,value(data))
    if k==8:
        need(edition=='E4-joined','08 grant only for exact joined E4 graph')
        return prime_bound(data)
    if k==17:
        need(edition=='E4-proposed17','17 grant only for named unmerged E4 graph')
        need(type(data) is list and len(data)==4,'expected [n,rows,mode,witness]')
        n,rows,mode,w=data;nat(n);nat(mode);nat(w)
        need(type(rows) is list and all(natural(r) and r.bit_length()<=n+1 for r in rows),'expected width-bounded natural rows')
        need(mode in (0,1) and w.bit_length()<=(n if mode==0 else len(rows)),'witness out of shape')
        return rows_bound(n,len(rows))
    raise ValueError('no established automatic formula for requested graph')
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('program',type=int);p.add_argument('input',type=Path)
    p.add_argument('--edition',choices=['E3','E4','E4-joined','E4-proposed17'],default='E4')
    a=p.parse_args(); raw=json.loads(a.input.read_text());need(type(raw) is dict and 'data' in raw,'expected shelf input data')
    W,C=formula(a.program,raw['data'],a.edition)
    print(json.dumps({'data':raw['data'],'grant':{'W':W,'C':C}},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
