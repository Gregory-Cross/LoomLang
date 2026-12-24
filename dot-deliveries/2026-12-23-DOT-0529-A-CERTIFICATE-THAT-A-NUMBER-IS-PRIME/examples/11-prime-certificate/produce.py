"""Untrusted Python producer. Complete recursive checks belong in Loom."""
import hashlib,json,math,random,sys
from functools import lru_cache
from pathlib import Path
from make_program import build
def probable_prime(n):
    if n<2:return False
    for q in (2,3,5,7,11,13,17,19,23,29,31,37):
        if n%q==0:return n==q
    d=n-1;s=0
    while d%2==0:d//=2;s+=1
    for a in (2,3,5,7,11,13,17,19,23,29,31,37):
        x=pow(a,d,n)
        if x in (1,n-1):continue
        for _ in range(s-1):
            x=x*x%n
            if x==n-1:break
        else:return False
    return True
def rho(n):
    r=random.Random(n)
    for c in range(1,16):
        x=y=r.randrange(2,n-1)
        for _ in range(250000):
            x=(x*x+c)%n;y=(y*y+c)%n;y=(y*y+c)%n
            d=math.gcd(abs(x-y),n)
            if 1<d<n:return d
            if d==n:break
    raise ValueError('factor incomplete '+str(n))
@lru_cache(None)
def factors(n):
    if n==1:return ()
    if n<1:raise ValueError(n)
    for q in range(2,min(math.isqrt(n),10000)+1):
        if n%q==0:return tuple(sorted((q,)+factors(n//q)))
    if probable_prime(n):return (n,)
    q=rho(n);return tuple(sorted(factors(q)+factors(n//q)))
def cert(n,wrong=False):
    pool=[];idx={}
    def put(n,is_wrong=False):
        if n in idx:return idx[n]
        if n==2:g=1;rows=[]
        elif n<2:g=1;rows=[]
        else:
            fs=factors(n-1)
            qs=sorted(set(fs));rows=[[put(q),fs.count(q)] for q in qs]
            def score(g):return (pow(g,n-1,n)==1,sum(pow(g,(n-1)//q,n)!=1 for q in qs))
            if is_wrong:g=max(range(1,n),key=score)
            else:
                g=next((g for g in range(2,min(n,1000000)) if score(g)==(True,len(qs))),None)
                if g is None:raise ValueError('generator not found '+str(n))
        idx[n]=len(pool);pool.append([n,g,rows]);return idx[n]
    put(n,wrong);return [n,pool]
def raw(x):return (json.dumps(x,separators=(',',':'))+'\n').encode()
def make_start(x,program=None,key='case'):
    t=program or build();pool=t['pool'].copy();by={v:k for k,v in pool.items() if isinstance(v,int)};by[()]= 'empty'
    def key(v):return tuple(map(key,v)) if isinstance(v,(tuple,list)) else v
    def install(v):
        k=key(v)
        if k in by:return by[k]
        node=v if type(v) is int else ['tuple',[install(a) for a in v]]
        label='input_'+str(len(pool));pool[label]=node;by[k]=label;return label
    root=install(x['data'])
    identity=hashlib.sha256(raw([t,x])).hexdigest()
    return {'batch':'prime0529','start':identity,'context':{'admission':'prime0529','admission_map':'pool','build':'E4-draft','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':identity,'schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':root},'offered':['input'],'grant':x['grant'],'declarations':t['declarations'],'program':t['program'],'selection':['check','entry',1],'builtin_pool':t['builtin_pool']}
def input_of(data):return {'data':data,'grant':{'W':10**10,'C':10**8}}
if __name__=='__main__':
    n=int(sys.argv[1]); x=input_of(cert(n,not probable_prime(n)))
    sys.stdout.buffer.write(raw(make_start(x) if '--start' in sys.argv else x))
