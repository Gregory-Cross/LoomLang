"""Exact independent rational arithmetic for producing/checking educational cases."""
from fractions import Fraction as F
from math import gcd,lcm
from functools import reduce
from copy import deepcopy
import json,sys,pathlib,hashlib
import sturm
from sturm import z,Case,pack,display
P=pathlib.Path
def trim(a):
    a=list(a)
    while a and not a[-1]:a.pop()
    return a
def deriv(a):return trim([i*c for i,c in enumerate(a)][1:])
def add(a,b):return trim([(a[i] if i<len(a) else 0)+(b[i] if i<len(b) else 0) for i in range(max(len(a),len(b)))])
def mul(a,b):
    c=[0]*(len(a)+len(b))
    for i,x in enumerate(a):
        for j,y in enumerate(b):c[i+j]+=x*y
    return trim(c)
def scale(a,k):return trim([k*i for i in a])
def division(a,b):
    a=list(map(F,a));b=list(map(F,b));q=[F(0)]*max(0,(len(a)-len(b)+1))
    while len(a)>=len(b):
        d=len(a)-len(b);x=a[-1]/b[-1];q[d]=x
        a=add(a,[0]*d+scale(b,-x))
    return trim(q),a
def chain(p,kind):
    if len(p)<=1:return []
    a,b=p,deriv(p);rows=[]
    while b:
        q,r=division(a,b)
        if kind=='primitive':
            A=lcm(*(x.denominator for x in q+r))
        else:A=abs(b[-1])**(len(a)-len(b)+1)
        Q=scale(q,A);R=scale(r,-A)
        assert all(x.denominator==1 for x in Q+R)
        Q=list(map(int,Q));R=list(map(int,R))
        B=reduce(gcd,map(abs,R),0) if kind=='primitive' and R else 1
        R=[x//B for x in R]
        assert scale(a,A)==add(mul(Q,b),scale(R,-B))
        rows.append([A,B,Q,R]);a,b=b,R
    return rows
def sign(v):return (v>0)-(v<0)
def evaluation(p,x):return sum(c*x**i for i,c in enumerate(p))
def right(p,x):
    while p:
        v=evaluation(p,x)
        if v:return sign(v)
        p=deriv(p)
    raise ValueError('zero polynomial')
def signs(p,ep):return sign(p[-1])*(-1 if ep[0]==1 and (len(p)-1)%2 else 1) if ep[0] else right(p,F(ep[1],ep[2]))
def variation(ps,ep):
    ss=[signs(p,ep) for p in ps if p]
    return sum(a!=b for a,b in zip(ss,ss[1:]))
def oracle(p,left,right):
    if not p:return None
    ps=[list(map(F,p))]
    if len(p)>1:
        ps.append(deriv(ps[0]))
        while True:
            q,r=division(ps[-2],ps[-1])
            if not r:break
            ps.append(scale(r,-1))
    return variation(ps,left)-variation(ps,right)
def interval(a,b):return ([0,a,1],[0,b,1])
whole=([1,0,1],[2,0,1])
cases=[
('constant',[7],whole,0),('linear',[0,1],interval(0,2),0),
('two',[-1,0,1],whole,2),('none',[1,0,1],whole,0),
('repeat',[1,-2,1],interval(0,1),1),('triple',[1,3,3,1],whole,1),
('cubic',[0,-1,0,1],interval(-1,1),2),('negative',[1,0,-1],whole,2),
('irrational',[-2,0,0,1],whole,1),('four',[4,0,-5,0,1],whole,4),
('quartic-none',[1,0,0,0,1],whole,0),('double-two',[1,0,-2,0,1],whole,2),
('sqrt2',[-2,0,1],([0,1,2],[0,3,2]),1),('rational',[1,-3,2],([0,1,2],[0,3,2]),1),
('double-cubic',[2,-3,0,1],whole,2),('fourfold',[16,-32,24,-8,1],whole,1),
('cubic-mixed',[1,-5,2,3],whole,3),('quintic',[0,-1,0,0,0,1],whole,3),
('rounding',[(2**53)**2-1,-2**54,1],whole,2),('zero',[],whole,None)]
def lst(xs):
    v=()
    for x in reversed(list(xs)):v=(x,v)
    return v
def poly(xs):return lst(map(z,xs))
def load(d):
    p,l,r,rows,claim=d
    return (poly(p),tuple((l[0],z(l[1]),l[2])),tuple((r[0],z(r[1]),r[2])),lst((A,B,poly(Q),poly(R)) for A,B,Q,R in rows),claim)
def build():
    out=[]
    for name,p,(a,b),want in cases:
        assert oracle(p,a,b)==want,(name,oracle(p,a,b),want)
        for kind in ('primitive','pseudo'):
            rows=chain(p,kind)
            data=[p,a,b,rows,0 if want is None else want]
            out.append(dict(id=name+'-'+kind,data=data,expected=want,group='good',form=kind))
            if kind!='primitive' or want is None:continue
            for j in range(1,8):
                d=deepcopy(data);d[4]+=j
                out.append(dict(id=name+'-count'+str(j),data=d,expected=None,group='false-count',form=kind))
            for op in ('A','B','Q','R','tail'):
                d=deepcopy(data)
                if not rows:
                    d[3]=[[1,1,[],[]]]
                elif op=='A':d[3][0][0]=0
                elif op=='B':d[3][0][1]=0
                elif op=='Q':d[3][0][2]=add(d[3][0][2],[1])
                elif op=='R':d[3][0][3]=add(d[3][0][3],[1])
                else:d[3]=d[3][:-1]
                # duplicate malformed constant patterns handled once.
                if not rows and op!='tail':continue
                out.append(dict(id=name+'-wrong-'+op,data=d,expected=None,group='wrong-chain',form=kind))
    return out
def main():
    rr=build();P('DATA.jsonl').write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in rr))
    P('PROGRAM.json').write_text(json.dumps(sturm.DOC,separators=(',',':'))+'\n')
    for r in rr:
        for fast in (False,True) if r['group']=='good' else (False,):
            m=sturm.Meter(sturm.DOC,fast=fast)
            try:
                v=m.run(load(r['data']));v=v.v if isinstance(v,Case) and v.ch=='sturm' and v.j==0 else None;state='complete'
            except (RuntimeError,RecursionError) as e:v=None;state='NOT RUN '+str(e)
            line=dict(id=r['id'],fast=fast,result=v,expected=r['expected'],status=state,W=m.W,C=m.C,E=m.E,match=state=='complete' and v==r['expected'])
            with P('MODEL.jsonl').open('a') as f:f.write(json.dumps(line,separators=(',',':'))+'\n')
            if not line['match']:print(line,flush=True)
    b=2**53
    assert (-2*b)**2-4*(b*b-1)==4 and float(-2*b)**2-4*float(b*b-1)==0
    print('rounding exact discriminant 4, binary64 0',flush=True)
if __name__=='__main__':main()
