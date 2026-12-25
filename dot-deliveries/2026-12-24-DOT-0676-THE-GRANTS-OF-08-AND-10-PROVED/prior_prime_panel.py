"""Healthy mathematical prime proof tree construction and allowance arithmetic.
No Loom runtime or evaluator. Inputs have explicit verified Lucas certificates."""
import json,sys,math,random
from pathlib import Path
from collections import Counter
from hashlib import sha256
rng=random.Random(673)
def factor_small(n):
    ans=Counter();p=2
    while p*p<=n:
        while n%p==0: ans[p]+=1;n//=p
        p+=1
    if n>1: ans[n]+=1
    return ans
def witness(n,fs):
    if n==2:return 1
    for g in range(2,min(n,64)):
        if pow(g,n-1,n)==1 and all(pow(g,(n-1)//q,n)!=1 for q in fs):return g
    return None
small={}
def small_cert(n):
    if n==2:return {'leaf':True}
    if n in small:return small[n]
    fs=factor_small(n-1);g=witness(n,fs)
    assert g is not None
    c={'g':g,'factors':[{'q':q,'k':k,'t':(n-1)//q,'proof':small_cert(q)} for q,k in sorted(fs.items())]}
    small[n]=c;return c
def verify(n,c):
    if c=={'leaf':True}:return n==2
    g=c['g']; rows=c['factors']; qs=[r['q'] for r in rows]
    if not n>2 or not 1<g<n or qs!=sorted(set(qs)) or not rows:return False
    prod=1
    for row in rows:
        q,k,t=row['q'],row['k'],row['t']
        if not 2<=q<n or not k>0 or q*t!=n-1:return False
        if not verify(q,row['proof']) or pow(g,t,n)==1:return False
        prod*=q**k
    return prod==n-1 and pow(g,n-1,n)==1
def encoded(n,c):
    if c=={'leaf':True}:return (n,('case',0,()))
    return (n,('case',1,(c['g'],tuple((r['q'],r['k'],r['t'],encoded(r['q'],r['proof'])[1]) for r in c['factors']))))
def width(v):
    if type(v)==int:return max(1,v.bit_length())
    if len(v)==3 and v[0]=='case':return width(v[2])
    return max([max(1,len(v).bit_length()),1]+[width(x) for x in v])
def counts(c):
    if c=={'leaf':True}:return (1,0,0)
    a=[0,1,len(c['factors'])]
    for r in c['factors']:
        for j,v in enumerate(counts(r['proof'])):a[j]+=v
    return tuple(a)
def dimensions(n,c):
    v=encoded(n,c);x=(v[0],('case',0,v[1]))
    return (max(3,width(x)),*counts(c))
def condensed(d,L,I,R):
    bits=lambda x:max(1,x.bit_length())
    a,b,c,e=map(bits,(4*d+4,6*d+4,2*d+4,2*d+6));z=max(4*d+4+4*a,3*d+4+4*b)-(4*d+4+4*a)
    terms=[(1,(8*a+11*d+29,d+4)),(L,(16*a+17*d+30,d+8)),
       (I,(4*d**3+66*d*d+d*(28*a+16*b+4*c+4*e+137)+56*a+123,9*d*d+18*d+26)),
       (R,(5*d**3+90*d*d+d*(48*a+16*b+4*c+4*e+z+188)+76*a+z+166,12*d*d+23*d+32))]
    return tuple(sum(k*v[j] for k,v in terms) for j in (0,1))
# Deliberately separate direct expression of old Cost.Size.components.
def old_bound(d,L,I,R):
    bits=lambda x:max(1,x.bit_length())
    plus=lambda *ps:tuple(sum(p[j] for p in ps) for j in (0,1))
    scale=lambda n,p:tuple(n*x for x in p)
    a=bits(2*(2*d+2));b=bits(2*(3*d+2))
    r=(1,0);g=(d+2,0);l=(d+1,d);c=(4*d+4+4*a,2)
    e=(max(c[0],3*d+4+4*b)-c[0],0)
    sub=(5*d+2+4*a,d);add=(5*d+3+4*a,d);mul=(d*d+10*d+8*a,2*d);divmod=(d*d+14*d+13+8*b,2*d+4)
    shr=(3*d+2+4*bits(2*(d+2)),d);band=(d+4+4*bits(2*(d+3)),1)
    m=plus(scale(2,r),mul);mm=plus(scale(4,r),mul,divmod,g)
    pb=plus(scale(20,r),scale(3,c),band,shr);pe=plus(scale(3,r),c)
    p=plus(scale(5,r),scale(d,plus(pb,scale(2,mm))),pe)
    tb=plus(scale(15,r),scale(2,c),e,sub);te=plus(scale(4,r),c)
    q=plus(scale(d,plus(tb,m)),te)
    rb=plus(scale(74,r),scale(14,c),e,scale(5,g),add,l);re=plus(scale(5,r),scale(2,c))
    pl=plus(scale(13,r),scale(4,c),l)
    pi=plus(scale(50,r),scale(10,c),scale(2,g),sub,scale(2,l))
    root=plus(scale(16,r),l,scale(2,g),scale(2,c))
    return plus(root,scale(L,pl),scale(I,plus(pi,re,p)),scale(R,plus(rb,m,p,q)))

def generate():
    prev={}
    out=[]
    for b in range(2,201):
        if b<=12:
            n=next(x for x in range(2**(b-1),2**b) if factor_small(x)=={x:1});cert=small_cert(n);attempts=1
        else:
            # A bounded constructive family p=1+kq with known factorization
            # of p-1, q a previously certified smaller prime.
            n=None;attempts=0
            for off in (11,12,13,14):
                if b-off not in prev:continue
                q,qcert=prev[b-off]
                lo=max(2,(2**(b-1)-1+q-1)//q);hi=(2**b-2)//q
                ks=list(range(lo+(lo%2),hi+1,2));rng.shuffle(ks)
                for k in ks[:2048]:
                    candidate=1+k*q;attempts+=1
                    fs=factor_small(k);fs[q]+=1;g=witness(candidate,fs)
                    if g is not None:
                        n=candidate
                        cert={'g':g,'factors':[{'q':f,'k':v,'t':(n-1)//f,'proof':qcert if f==q else small_cert(f)} for f,v in sorted(fs.items())]}
                        break
                if n is not None:break
            if n is None:
                out.append({'width':b,'status':'NO CERTIFICATE FOUND under finite search','attempts':attempts});continue
        assert n.bit_length()==b and verify(n,cert)
        prev[b]=(n,cert)
        dd=dimensions(n,cert)
        W,C=condensed(*dd);assert (W,C)==old_bound(*dd)
        data={'question':{'n':n,'claim':'prime'},'evidence':{'proof':cert}}
        raw=json.dumps(data,sort_keys=True,separators=(',',':')).encode()
        out.append({'width':b,'n':n,'digits':len(str(n)),'D':dd[0],'L':dd[1],'I':dd[2],'R':dd[3],'allowance':[W,C],'certificate_sha256':sha256(raw).hexdigest(),'certificate':data,'attempts':attempts,'status':'verified mathematical certificate; not a Loom run'})
    return out
if __name__=='__main__':
    out=generate()
    dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True,parents=True)
    chunks=[];current=[];sz=0
    for r in out:
        line=json.dumps(r,sort_keys=True,separators=(',',':'))+'\n'
        if sz+len(line)>75000 and current:chunks.append(current);current=[];sz=0
        current.append(line);sz+=len(line)
    if current:chunks.append(current)
    for i,ch in enumerate(chunks,1):(dest/f'certificates-{i:02}.jsonl').write_text(''.join(ch))
    basic=[{k:v for k,v in row.items() if k!='certificate'} for row in out]
    (dest/'PANEL-SUMMARY.json').write_text(json.dumps(basic,separators=(',',':'))+'\n')
    print('widths',len(out),'verified',sum('certificate' in row for row in out),'max input digits',max(row.get('digits',0) for row in out))
    print('40 digit widths',[(r['width'],r['n'],r['D'],r['L'],r['I'],r['R'],r['allowance']) for r in out if r.get('digits')==40])
    print('TOTAL candidate attempts',sum(r['attempts'] for r in out),'old/new allowance equal on each verified certificate; no paid observations')
