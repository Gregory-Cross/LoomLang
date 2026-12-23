"""Which sizes fit the three caps (64 MiB record, 1 GiB, 5 seconds)? True claims with honest evidence, real evaluator.
usage: LOOM_EVAL=... python3 -B sizes.py GALLERY_FOLDER E3_FOLDER"""
import os,pathlib,tempfile
import boxes as B, boxes2 as Z
g=B.g;T=pathlib.Path(tempfile.mkdtemp())
def go(what,n,q,e):
    z=g.run(n,{'question':q,'evidence':e},os.environ['LOOM_EVAL'],T/'lock')
    print(what,'|',z['status'],z.get('price',''),'%.1f MiB'%(z.get('bytes',0)/2**20),'' if z['status']=='SHOWN' else z['message'],flush=True);return z['status']=='SHOWN'
for n in (13,31,61,97,127,251):
    if not go(f'prime {n}','prime',{'n':n,'claim':'prime'},{'proof':B.pr(n)}):break
for d in (5,7,13,14,19,31,46,61,94):
    a,p=B.cf(d);x=B.least(d,1,10**6)
    if x and not go(f'pell plus d {d}, period {len(p)}','pell',{'d':d,'claim':'plus','x':x[0],'y':x[1]},{'a0':a,'period':p}):break
for n in (1,2,3,4):
    I=B.eye(n)
    if not go(f'smith identity {n} by {n}','matrix',{'m':n,'n':n,'A':I,'D':I,'claim':'smith'},dict(U=I,Ui=I,V=I,Vi=I,B=I,q=[1]*(n-1))):break
for m in (1,2,3,4):
    n=m+2;G=[[int(i==j) for j in range(m)]+[1,1] for i in range(m)]
    w=min((sum(x),k,x) for k,x in enumerate(Z.span(G,n)) if any(x))
    if not go(f'code plain n {n}, {m} generators','code',{'n':n,'G':G,'d':w[0],'claim':'plain'},{'witness':[[w[1]>>i&1 for i in range(m)],w[2]],'lower':Z.span(G,n)}):break
for n in (2,3,4,5,6):
    C=[[(a+b)%n for b in range(n)] for a in range(n)]
    for me in ('full','generators'):
        E=Z.ev(C,[1] if me=='generators' else None);go(f'group C{n}, iso with itself, {me}','groups',{'A':C,'B':C,'claim':'iso','method':me},{'A':E,'B':E,'certificate':list(range(n))})
