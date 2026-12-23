"""usage: search.py counts|rows1|rows2|odd|big [plant]     plant: the test b > 0 of a row is taken away"""
from corpora import *
import time
from collections import Counter
mode=sys.argv[1];cnt=Counter();bad=[];t0=time.time()
run=compiled(passing(PROG,'s_verify','s55',1) if len(sys.argv)>2 else PROG)
def proves(x):
    """does the certificate prove the claim, by my own reading: rows are identities with a,b>0, degrees fall, last remainder 0, ends in the agreed form"""
    try:
        p=[unz(c) for c in unlist(x[0])]
        if len(x)!=5 or not p or p[-1]==0: return False
        for e in x[1:3]:
            if not(len(e)==3 and type(e[0]) is int and e[0]<3 and type(e[2]) is int and e[2]>0): return False
            unz(e[1])
        if x[1][0]==0==x[2][0]:
            if not Q(unz(x[1][1]),x[1][2])<Q(unz(x[2][1]),x[2][2]): return False
        elif (x[1][0],x[2][0])!=(1,2): return False
        a,b=p,trim(dif(p))
        for r in unlist(x[3]):
            if not b: return False
            s,B,q,w=r;q=[unz(c) for c in unlist(q)];w=[unz(c) for c in unlist(w)]
            if not(type(s) is int and type(B) is int and s>0 and B>0) or (q and q[-1]==0) or (w and w[-1]==0) or len(w)>=len(b): return False
            v=[0]*(len(q)+len(b)+len(a)+1)
            for i,c in enumerate(q):
                for j,e in enumerate(b): v[i+j]+=c*e
            for i,c in enumerate(w): v[i]-=B*c
            for i,c in enumerate(a): v[i]-=s*c
            if any(v): return False
            a,b=b,w
        return not b and type(x[4]) is int and truth(x)=='T'
    except (AssertionError,ValueError,TypeError,IndexError): return False
def one(x,tag=''):
    k=accepted(run,x);t=truth(x);g=proves(x);cnt['runs']+=1
    cnt[tag+('accepted' if k else 'refused')+', claim '+{'T':'true','F':'false','M':'not in the agreed form'}[t]+(', certificate good' if g else '')]+=1
    if k and t!='T':
        cnt['FALSE ACCEPT']+=1
        if len(bad)<2: bad.append(show(x))
    if k!=g: cnt['DIFFERS FROM MY OWN CERTIFICATE TEST']+=1
if mode=='counts':
    for x in counts(): one(x)
elif mode[:4]=='rows':
    ps=[trim(p) for n in(2,3) for p in itertools.product(range(-1,2),repeat=n) if p[-1]]
    if mode=='rows1': gen=rows(run,ps,stat=cnt)                       # degree 1,2, height 1; box q,r height 2, a,b<3
    else: gen=rows(run,[[-2,0,1],[1,-2,1],[1,2,1],[0,-2,1],[2,-3,1],[0,0,-2]],h=2,ab=4,stat=cnt)
    for x in gen: one(x)
elif mode=='odd':
    for x in odd(): one(x)
elif mode=='big':
    for tag,x in big(5000): one(x,tag+': ')
print(mode,'planted' if len(sys.argv)>2 else 'as delivered');[print(f'  {k}: {v}') for k,v in sorted(cnt.items())]
print('  false accepts:',bad or 'none');print('seconds',round(time.time()-t0),file=sys.stderr)
