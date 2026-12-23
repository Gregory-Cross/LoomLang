"""Fixed cases and an independent exact dict/Fraction mathematical oracle."""
from library import *
from fractions import Fraction as Fq
import math,hashlib,sys
from itertools import product
def p(*terms):
    a={}
    for e,c in terms:
        a[e]=a.get(e,Fq(0))+Fq(c)
    return {e:c for e,c in a.items() if c}
def add(a,b):return p(*a.items(),*b.items())
def scale(a,c):return p(*[(e,v*c) for e,v in a.items()])
def mul(a,b):return p(*[(tuple(x+y for x,y in zip(i,j)),u*v) for i,u in a.items() for j,v in b.items()])
def sub(a,b):return add(a,scale(b,-1))
def ev(a,pt):return sum((c*math.prod(x**e for x,e in zip(pt,ex)) for ex,c in a.items()),Fq(0))
def mon(x,y,z=0,c=1):return p(((x,y,z),c))
unit=mon(0,0);x=mon(1,0);y=mon(0,1);zz=mon(0,0,1);zero={}
def q(x):
    r=Fq(x);return (z(r.numerator),r.denominator)
def lst(a):
    v=()
    for t in reversed(list(a)):v=(t,v)
    return v
def flat(a):return lst((e,q(c)) for e,c in sorted(a.items()))
def nest(a,d=3):
    if not d:return q(a.get((),0))
    groups={}
    for e,c in sorted(a.items()):groups.setdefault(e[0],{})[e[1:]]=c
    return lst((k,nest(v,d-1)) for k,v in groups.items())
def sos_payload(f,gs):return (flat(f),lst((q(w),flat(g)) for w,g in gs))
def ns_payload(fs):return lst((flat(f),flat(h)) for f,h in fs)
def sos_truth(f,gs):
    v={}
    for w,g in gs:
        if w<=0:return 0
        v=add(v,scale(mul(g,g),w))
    return int(f==v)
def ns_truth(fs):
    v={}
    for f,h in fs:v=add(v,mul(f,h))
    return int(v==unit)
def OK(v):return Case('pout',0,v)
BAD=Case('pout',1,())
# Source-selected polynomials and independent statement expansion.
m= p(((4,2,0),1),((2,4,0),1),((0,0,0),1),((2,2,0),-3))
motz=mul(m,add(unit,mon(2,0)))
certs=[
 ('lagrange',p(((2,0,0),1),((0,2,0),1),((1,1,0),-2),((0,0,2),2)),[(1,sub(x,y)),(2,zz)]),
 ('amgm4',p(((4,0,0),1),((0,4,0),1),((2,2,0),-2)),[(1,sub(mon(2,0),mon(0,2)))]),
 ('motzkin-multiple',motz,[(1,sub(unit,mon(2,2))),(1,sub(mon(1,1),mon(3,1))),(1,sub(x,mon(1,2)))]),
 ('weighted-rational',p(((2,0,0),Fq(1,2)),((1,1,0),Fq(-1,3)),((0,2,0),Fq(1,18))),[(Fq(1,2),sub(x,scale(y,Fq(1,3))))]),
]
ns=[('linear-inconsistent',[(x,unit),(sub(unit,x),unit)]),('quadratic-inconsistent',[(sub(mon(2,0),unit),scale(unit,-1)),(x,x)])]
def case(key,op,payload,expected,cohort):
    return (key,op,payload,expected,cohort)
def all_rows():
    for name,f,gs in certs:
        assert sos_truth(f,gs)==1
        yield case(name,'sos',sos_payload(f,gs),1,'certificate')
    for name,fs in ns:
        assert ns_truth(fs)==1
        yield case(name,'ns',ns_payload(fs),1,'certificate')
    # Propositions are held fixed, one certificate coordinate changes per wrong start.
    # Certificate for x^2 = w*(x^e)^2: w=e=1.
    f=mon(2,0)
    for w in list(range(2,20))+list(range(-18,0)):
        gs=[(w,x)];assert sos_truth(f,gs)==0
        yield case('sos-weight-'+str(w),'sos',sos_payload(f,gs),0,'wrong-coefficient')
    for e in [0]+list(range(2,19)):
        gs=[(1,mon(e,0))];assert sos_truth(f,gs)==0
        yield case('sos-exponent-'+str(e),'sos',sos_payload(f,gs),0,'wrong-exponent')
    # For fixed f1=x,f2=1-x, h1=h2=1, change only h1's single coefficient or exponent.
    for w in list(range(2,20))+list(range(-18,0)):
        fs=[(x,scale(unit,w)),(sub(unit,x),unit)];assert ns_truth(fs)==0
        yield case('ns-h1-coeff-'+str(w),'ns',ns_payload(fs),0,'wrong-coefficient')
    for e in range(1,19):
        fs=[(x,mon(e,0)),(sub(unit,x),unit)];assert ns_truth(fs)==0
        yield case('ns-h1-exponent-'+str(e),'ns',ns_payload(fs),0,'wrong-exponent')
    # One sign in g, not an entire square sign: old (x-y)^2 becomes (x+y)^2.
    name,f,gs=certs[0];badgs=[(1,add(x,y)),gs[1]]
    assert sos_truth(f,badgs)==0
    yield case('sos-g-sign','sos',sos_payload(f,badgs),0,'wrong-sign')
    # A specific incorrect Motzkin proof; modify one coefficient in g1 (constant +1 to +2).
    name,f,gs=certs[2];badgs=[(1,sub(scale(unit,2),mon(2,2))),*gs[1:]]
    assert sos_truth(f,badgs)==0
    yield case('motzkin-wrong-constant','sos',sos_payload(f,badgs),0,'wrong-coefficient')
    yield case('monomial-good','sos',sos_payload(mon(2,0),[(1,x)]),1,'certificate')
    yield case('empty-sos-zero','sos',((),()),1,'certificate')
    yield case('empty-ns','ns',(),0,'invalid')
    yield case('empty-sos-nonzero','sos',(flat(unit),()),0,'invalid')
    yield case('zero-weight','sos',sos_payload(zero,[(0,x)]),0,'invalid')
    yield case('negative-weight-algebraic-equality','sos',sos_payload(scale(mon(2,0),-1),[(-1,x)]),0,'invalid')
    yield case('malformed-list-tail','sos',(flat(unit),((q(1),flat(unit)),1)),0,'invalid')
    yield case('malformed-cert-item','sos',(flat(unit),lst([(q(1),)])),0,'invalid')
    yield case('malformed-ns-item','ns',lst([(flat(unit),)]),0,'invalid')
    # Shape and rational canonical controls.
    good=flat(x);badshapes=[
      1, (1,), (1,()), lst([((0,0,0),q(0))]),lst([((0,0,0),(z(2),2))]),
      lst([((0,0,0),(z(1),0))]),lst([((0,0),q(1))]),lst([((0,0,Case('zrow',1,0)),q(1))]),
      lst([((1,0,0),q(1)),((0,0,0),q(1))]),lst([((0,0,0),q(1)),((0,0,0),q(2))])]
    for i,v in enumerate(badshapes):
        yield case('shape-add-'+str(i),'add',(v,good),BAD,'invalid')
        yield case('shape-sos-'+str(i),'sos',(flat(zero),lst([(q(1),v)])),0,'invalid')
    for op in ['sub','mul','eq']:yield case('shape-'+op,op,(good,badshapes[4]),BAD,'invalid')
    yield case('shape-scale','scale',(good,(z(1),0)),BAD,'invalid')
    yield case('shape-eval','eval',(good,(q(1),q(2))),BAD,'invalid')
    yield case('shape-eval-frac','eval',(good,(q(1),(z(2),2),q(0))),BAD,'invalid')
    # Price of representation: same operands, both exact valid; compare sparse/disjoint and grouped cases.
    pairs=[
      ('mono',mon(2,0),mon(1,1)),
      ('shared-prefix',add(x,mon(1,1)),add(mon(1,0,c=-1),mon(1,2))),
      ('disjoint',add(unit,mon(2,1)),add(y,mon(3,0))),
      ('fraction',add(scale(x,Fq(1,2)),scale(y,Fq(1,3))),add(scale(x,Fq(-1,2)),zz)),
      ('zero',zero,x),('cancel',add(x,y),scale(add(x,y),-1))]
    for name,a,b in pairs:
        for op,fn in [('add',add),('mul',mul)]:
            v=fn(a,b)
            yield case('flat-'+name+'-'+op,op,(flat(a),flat(b)),OK(flat(v)),'representation')
            yield case('nested-'+name+'-'+op,'nested'+op,(nest(a),nest(b)),OK(nest(v)),'representation')
        yield case('sub-'+name,'sub',(flat(a),flat(b)),OK(flat(sub(a,b))),'library')
        yield case('eq-'+name,'eq',(flat(a),flat(b)),OK(int(a==b)),'library')
    yield case('equal','eq',(flat(add(x,y)),flat(add(y,x))),OK(1),'library')
    yield case('zero-equal','eq',((),()),OK(1),'library')
    a=add(add(scale(x,Fq(1,2)),scale(mon(0,2),Fq(-2,3))),zz)
    for c in [0,Fq(3,2),-1]:
        yield case('scale-'+str(c).replace('/','_'),'scale',(flat(a),q(c)),OK(flat(scale(a,c))),'library')
    for i,pt in enumerate([(0,0,0),(1,-1,2),(Fq(1,2),Fq(3,2),Fq(-1,3))]):
        yield case('eval-'+str(i),'eval',(flat(a),tuple(map(q,pt))),OK(q(ev(a,pt))),'library')
    yield case('eval-zero','eval',((),(q(0),q(0),q(0))),OK(q(0)),'library')
    yield case('eval-constant-zero-point','eval',(flat(unit),(q(0),q(0),q(0))),OK(q(1)),'library')
def sha(b):return hashlib.sha256(b).hexdigest()
def shown(v):return v if type(v)==int else display(v)
def main():
    doc=compile_defs()
    (D/'PROGRAM.json').write_bytes(encode(doc))
    allpred=[]
    keys=set()
    for key,op,payload,want,cohort in all_rows():
        assert key not in keys;keys.add(key)
        met=Meter(doc)
        try:
            got=met.run(op,payload)
            if got!=want:
                print('MODEL MISMATCH',key,display(got),display(want));raise SystemExit(1)
        except RuntimeError as e:
            print('MODEL CAP',key,e);raise
        raw=encode(make_start(doc,op,payload,met.W,met.C,key))
        row=dict(key=key,op=op,payload=pack(payload),cohort=cohort,W=met.W,C=met.C,E=met.E,shown=shown(want),model_rows=dict(met.rows),bytes=len(raw),sha256=sha(raw))
        allpred.append(row)
        if key in ['lagrange','amgm4','motzkin-multiple','weighted-rational','linear-inconsistent','quadratic-inconsistent','flat-fraction-mul','nested-fraction-mul','eval-2','sos-g-sign']:
            (D/f'EXAMPLE-{key}.json').write_bytes(raw)
        print(key,cohort,'W,C,E',met.W,met.C,met.E,'answer',shown(want),flush=True)
    # Linked-exact for each six positive exemplar; exact selection top entry.
    for key in ['lagrange','amgm4','motzkin-multiple','weighted-rational','linear-inconsistent','quadratic-inconsistent']:
        r=next(r for r in allpred if r['key']==key).copy()
        r['observer']='linked-exact';r['linked']=[[1,0],[r['W']-1,r['C']]]
        allpred.append(r)
    for i in range(0,len(allpred),75):
        (D/f'PREDICTIONS-{i//75+1:02}.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n' for r in allpred[i:i+75]))
    print('FROZEN native starts',len(allpred),'unique documents',len(keys))
if __name__=='__main__':main()
