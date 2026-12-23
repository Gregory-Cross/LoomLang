"""Frozen exact mathematical oracle, source graph audit and pricing panel."""
from fractions import Fraction
from math import gcd
from itertools import product
from collections import Counter
from library import *
import sys,hashlib
sys.setrecursionlimit(18000)
def q(a,b=1):
    v=Fraction(a,b);return (z(v.numerator),v.denominator)
def good(v):return Case('qout',0,v)
def bad(k):return Case('qout',k,())
def isint(v):return isinstance(v,Case) and v.ch=='zrow' and v.j in (0,1) and type(v.v)==int and v.v>=0
def rawstatus(v):
    if type(v)!=tuple or len(v)!=2 or not isint(v[0]) or type(v[1])!=int or v[1]<0:return 2
    return 1 if v[1]==0 else 0
def status(v):
    s=rawstatus(v)
    return s if s else 0 if gcd(abs(unz(v[0])),v[1])==1 else 2
def val(v):return Fraction(unz(v[0]),v[1])
def oracle(op,p):
    if op=='fromint':return good((p,1)) if isint(p) else bad(2)
    if op=='read':
        s=rawstatus(p);return bad(s) if s else good(q(val(p)))
    if op in ('neg','inv'):
        s=status(p)
        if s:return bad(s)
        a=val(p)
        return good(q(-a)) if op=='neg' else good(q(1/a)) if a else bad(1)
    if op in ('add','sub','mul','cmp','div'):
        a,b=p;s=status(a) or status(b)
        if s:return bad(s)
        a,b=val(a),val(b)
        if op=='cmp':return good(Case('order',0 if a<b else 2 if a>b else 1,()))
        if op=='div' and not b:return bad(1)
        return good(q({'add':lambda:a+b,'sub':lambda:a-b,'mul':lambda:a*b,'div':lambda:a/b}[op]()))
    if op=='gcd':
        a,b=p
        return gcd(a,b) if type(a)==type(b)==int and min(a,b)>=0 else bad(2)
    if op in ('harmeach','harmfinal'):
        return good(q(sum((Fraction(1,k) for k in range(1,p+1)),Fraction(0)))) if type(p)==int else bad(2)
    if op in ('checkadd','checkmul'):
        a,b,c,u,v=p
        if status(a) or status(b) or rawstatus(c) or not isint(u) or not isint(v):return 0
        relation=val(a)+val(b) if op=='checkadd' else val(a)*val(b)
        identity=unz(u)*unz(c[0])+unz(v)*c[1]==1
        return int(identity and relation==val(c))
    if op=='solve':
        s=next((status(x) for x in p if status(x)),0)
        if s:return bad(s)
        a,b,c,d,e,f=map(val,p);det=a*d-b*c
        if not det:return bad(3)
        x=(e*d-b*f)/det;y=(a*f-e*c)/det
        assert a*x+b*y==e and c*x+d*y==f
        return good((q(x),q(y),1))
    raise ValueError(op)
def bezout(n,d):
    # independent signed extended Euclid for generating witness inputs only.
    a,b=abs(n),d;x,y=1,0;u,v=0,1
    while b:
        k,r=divmod(a,b);a,b=b,r;x,u=u,x-k*u;y,v=v,y-k*v
    assert a==1
    x=x if n>=0 else -x
    assert x*n+y*d==1
    return z(x),z(y)
def cases():
    vs=[q(x) for x in (Fraction(-2),Fraction(-1),Fraction(-1,2),Fraction(0),Fraction(1,3),Fraction(1,2),Fraction(2))]
    for a,b in product(vs,repeat=2):
        for op in ('add','sub','mul','cmp','div'):yield 'pair',op,(a,b)
        for op,rr in [('checkadd',val(a)+val(b)),('checkmul',val(a)*val(b))]:
            c=q(rr);u,v=bezout(unz(c[0]),c[1]);yield 'valid-check',op,(a,b,c,u,v)
    for a in vs:
        for op in ('neg','inv'):yield 'unary',op,a
    for n in range(-6,7):yield 'unary','fromint',z(n)
    for n,d in [(-12,18),(12,18),(0,12),(3,1),(6,9),(-2,2),(-1,1),(10,100),(0,1),(36,24),(2**30,2**20)]:
        yield 'raw','read',(z(n),d)
    malformed=[(z(0),0),(z(2),4),(Case('zsign',1,0),1),(Case('zrow',1,()),1),(z(1),z(-1)),7,(),(z(1),1,2)]
    for a in malformed:
        for op in ('read','neg','inv'):yield 'bad-input',op,a
        for op in ('add','sub','mul','cmp','div'):
            yield 'bad-input',op,(a,q(1,2));yield 'bad-input',op,(q(-1,3),a)
    for p in (Case('zsign',1,0),Case('zrow',0,()),0,(),Case('zrow',1,0)):
        yield 'bad-input','fromint',p
    for a,b in [(q(-1,2),q(1,3)),(q(0),q(1,3)),(q(2),q(1,2)),(q(-2),q(-1,2))]:
        for op,r in [('checkadd',val(a)+val(b)),('checkmul',val(a)*val(b))]:
            c=q(r);u,v=bezout(unz(c[0]),c[1])
            yield 'bad-check',op,(a,b,c,z(unz(u)+1),v) if unz(c[0]) else (a,b,c,u,z(unz(v)+1))
            wrong=q(r+1);U,V=bezout(unz(wrong[0]),wrong[1])
            yield 'bad-check',op,(a,b,wrong,U,V)
            yield 'bad-check',op,(a,b,(z(2*unz(c[0])),2*c[1]),u,v)
            yield 'bad-check',op,(a,b,c,Case('zsign',1,0),v)
    for a,b in product(range(7),repeat=2):yield 'gcd','gcd',(a,b)
    for a,b in [(1071,462),(144,89),(832040,514229),(2**40-1,2**20-1),(0,2**40-1),(2**40,1)]:
        yield 'gcd','gcd',(a,b)
    for n in list(range(21))+[24,28,32,40]:
        yield 'harmonic','harmeach',n;yield 'harmonic','harmfinal',n
    for p in [(q(2),q(3),q(5),q(-1),q(1),q(2)),
              (q(1),q(1,2),q(1,2),q(1,3),q(1,3),q(1,4)),
              (q(1),q(2),q(2),q(4),q(1),q(2)),
              ((z(2),4),q(2),q(1),q(1),q(3),q(4))]:
        yield 'linear','solve',p
# Separate direct recurrence for GCD and remainder price, independent of graph interpreter.
def R(n=1):return n,0
def plus(*p):return tuple(sum(x[i] for x in p) for i in (0,1))
def widths(x,y):
    a,b=bt(x),bt(y);return a,b,max(a,b),bt(2*(a+b+2))
def pa(x,y):
    a,b,m,p=widths(x,y);return a+b+3*(m+1)+4*p,bt(x+y)
def ps(x,y):
    a,b,m,p=widths(x,y);return a+b+a+4*p+2*(m+1),bt(max(x-y,0))
def pk(x,y):
    a,b,m,p=widths(x,y);return a+b+4+4*p+(2*m if a==b else 0),2
def prem(n,d):
    c=plus(R(2),pk(d,n))
    if d>n:return plus(c,R())
    r=n%(2*d)
    c=plus(c,R(6),pa(d,d),prem(n,2*d),pk(d,r))
    return plus(c,R()) if d>r else plus(c,R(2),ps(r,d))
def pgcd(a,b):
    c=plus(R(2),pk(b,0))
    if not b:return plus(c,R())
    return plus(c,R(5),prem(a,b),pgcd(b,a%b))
def pn(x):return plus(R(7),pk(x,x))
def pgcdentry(a,b):
    return plus(R(22),pn(a),pn(b),pk(1,1),pk(1,1),pgcd(a,b))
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
            if op=='let':walk(a[0],env);walk(a[1],env|{name+'.'+s});return
            if op=='case_of':
                walk(a[0],env);ch=a[1];cnt=dict(doc['declarations']).get(ch,{'order':3,'option':2,'truth':2}.get(ch))
                assert len(a[2])==cnt and {j for j,_ in a[2]}==set(range(cnt)) and a[3] is None
                for i,(j,b) in enumerate(a[2]):walk(b,env|{name+'.'+s+'.b'+str(i)})
                return
            if op=='call':
                cs=a[1];assert len(cs)==len(ds[a[0]]['parameters'])>0
                for ch in cs:
                    while ss[ch][0]=='let':ch=ss[ch][2]
                    assert ss[ch][0] in ('local','literal','call','prim','case','tuple','get','length')
                counter['call-positions']+=len(cs)
            elif op=='prim':assert a[0] in ('add','sub','compare');cs=a[1]
            elif op=='get':cs=a
            elif op=='length':cs=a
            elif op=='tuple':cs=a[0]
            elif op=='case':cs=[a[2]]
            else:raise ValueError(op)
            if op in ('prim','get','length'):
                for ch in cs:
                    while ss[ch][0]=='let':ch=ss[ch][2]
                    assert ss[ch][0]!='case_of'
            for ch in cs:walk(ch,env)
        if 'root' in f:walk(f['root'],set(name+'.'+p for p in ps))
        else:
            assert all(p[0]=='var' for p in f['rules'][-1]['patterns'])
            for i,rule in enumerate(f['rules']):
                assert len(rule['patterns'])==len(ps)
                def variables(pattern):
                    if pattern[0]=='var':return [pattern[1]]
                    return [v for p in pattern[3] for v in variables(p)]
                vs=[v for p in rule['patterns'] for v in variables(p)]
                assert len(vs)==len(set(vs))
                walk(rule['body'],{name+'.r'+str(i)+'.'+v for v in vs})
        assert len(seen)==len(ss)
    print('static syntax/B14 audit',len(ds),'definitions',dict(counter))
def write_chunks(name,rs):
    buf=b'';idx=0
    for r in rs:
        b=(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n').encode()
        if buf and len(buf)+len(b)>200000:
            idx+=1;(D/f'{name}-{idx:02}.jsonl').write_bytes(buf);buf=b''
        buf+=b
    if buf:idx+=1;(D/f'{name}-{idx:02}.jsonl').write_bytes(buf)
def main():
    doc=compile_defs();audit(doc);(D/'PROGRAM.json').write_bytes(encode(doc))
    rows=[];cap=[];seen=set()
    for i,(co,op,payload) in enumerate(cases(),1):
        assert i<=700
        key=f'{i:04d}-{op}'
        want=oracle(op,payload);m=Meter(doc)
        try:got=m.run(op,payload)
        except RuntimeError as e:
            assert str(e)=='CAP paid events';cap.append({'key':key,'cohort':co,'op':op,'payload':pack(payload),'expected':pack(want),'status':'CAPPED-model'});continue
        if want!=got:raise AssertionError(('VALUE',i,op,pack(payload),pack(want),pack(got)))
        if op=='gcd':assert pgcdentry(*payload)==(m.W,m.C),('GCD-PRICE',payload,pgcdentry(*payload),(m.W,m.C))
        start=make_start(doc,op,payload,m.W,m.C,key);raw=encode(start)
        row={'key':key,'cohort':co,'op':op,'payload':pack(payload),'expected':pack(want),'shown':want if type(want)==int else display(want),'W':m.W,'C':m.C,'E':m.E,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw)}
        rows.append(row)
        if op not in seen:(D/f'EXAMPLE-{op}.json').write_bytes(raw);seen.add(op)
    write_chunks('PREDICTIONS',rows);write_chunks('MODEL-CAPS',cap)
    print('model completed',len(rows),'cap',len(cap),'events',sum(r['E'] for r in rows),'max',max(r['E'] for r in rows))
    print('cohorts',dict(Counter(r['cohort'] for r in rows)))
if __name__=='__main__':main()
