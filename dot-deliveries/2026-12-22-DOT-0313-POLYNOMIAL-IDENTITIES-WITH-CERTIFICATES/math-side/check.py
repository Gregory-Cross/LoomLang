from fractions import Fraction as Q
from collections import defaultdict
import hashlib,json,pathlib
D=pathlib.Path('../delivery')
def read_example(name):
    p=D/('EXAMPLE-'+name+'.json');b=p.read_bytes();d=json.loads(b);pool=d['pool'];cache={}
    def dec(k):
        if k in cache:return cache[k]
        v=pool[k]
        if type(v) is int:z=v
        elif v[0]=='tuple':z=tuple(dec(q) for q in v[1])
        elif v[0]=='case':z=('case',v[1],v[3],dec(v[4]))
        elif v[0]=='natural':
            assert len(v[2])==v[1] and v[1]>0 and (v[1]==1 or v[2][-1]=='1')
            z=int(v[2][::-1],2)
        else:raise AssertionError(v)
        cache[k]=z;return z
    v=dec(d['admissions'][d['offered'][0]])
    assert v[0:2]==('case','pcmd')
    print(name,hashlib.sha256(b).hexdigest(),'operand-tag',v[2])
    return v[2],v[3]
def rational(v):
    assert len(v)==2;z,d=v;assert z[0:2]==('case','zrow') and z[2] in (0,1) and type(z[3]) is int and z[3]>=0 and type(d) is int and d>0
    n=z[3] if z[2]==0 else -z[3]-1
    q=Q(n,d);assert q.denominator==d
    return q
def linked(v):
    while v:
        assert len(v)==2
        h,v=v
        yield h
def poly(v):
    out={};prev=None
    for e,c in linked(v):
        assert len(e)==3 and all(type(x) is int and x>=0 for x in e)
        assert prev is None or prev<e
        prev=e;q=rational(c);assert q
        out[e]=q
    return out
def ad(*ps):
    d=defaultdict(Q)
    for p in ps:
        for e,c in p.items():d[e]+=c
    return {e:c for e,c in d.items() if c}
def sc(p,c):return {e:v*c for e,v in p.items() if v*c}
def mu(p,q):
    a=defaultdict(Q)
    for e,c in p.items():
        for f,w in q.items():a[tuple(e[i]+f[i] for i in range(3))]+=c*w
    return {e:c for e,c in a.items() if c}
def pretty(p): return sorted((e,str(c)) for e,c in p.items())
def main():
    unit={(0,0,0):Q(1)};motz={(4,2,0):Q(1),(2,4,0):Q(1),(2,2,0):Q(-3),(0,0,0):Q(1)}
    for key in ('motzkin-multiple','lagrange','amgm4','weighted-rational','sos-g-sign'):
        tag,p=read_example(key);assert tag==6
        f=poly(p[0]);rhs={};weights=[]
        for weight,part in linked(p[1]):
            w=rational(weight);assert w>0;weights.append(str(w));g=poly(part)
            rhs=ad(rhs,sc(mu(g,g),w))
        delta=ad(rhs,sc(f,-1))
        if key=='motzkin-multiple':
            assert f==mu(motz,{(0,0,0):Q(1),(2,0,0):Q(1)})
        if key=='sos-g-sign':assert delta=={(1,1,0):Q(4)}
        else:assert not delta
        print('weights',weights,'lhs',pretty(f),'rhs-lhs',pretty(delta))
    for key in ('linear-inconsistent','quadratic-inconsistent'):
        tag,p=read_example(key);assert tag==7;fhs=[(poly(f),poly(h)) for f,h in linked(p)]
        v=ad(*(mu(f,h) for f,h in fhs));assert v==unit
        if key=='quadratic-inconsistent':
            assert fhs==[({(2,0,0):Q(1),(0,0,0):Q(-1)},{(0,0,0):Q(-1)}),({(1,0,0):Q(1)},{(1,0,0):Q(1)})]
        print('pairs',[(pretty(f),pretty(h)) for f,h in fhs],'sum',pretty(v))
    print('PASS six authored valid identities and one existing sign-refusal')
if __name__=='__main__':main()
