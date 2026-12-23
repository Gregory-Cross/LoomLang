"""limits.py REF : what a run does at the limits of the build. Each run has 6 GB of address space and 25 s."""
import sys,subprocess,resource,time,json; sys.path.insert(0,'.'); sys.argv=[sys.argv[0],'x','x','x','x','none']+sys.argv[1:]
src=open('blindcmp.py').read().rsplit("gen() if mode",1)[0]; exec(src.replace("blind,ref,batch,name,mode=sys.argv[1:6]; seed=int(sys.argv[6]) if len(sys.argv)>6 else 1","seed=1"))
from concurrent.futures import ThreadPoolExecutor
REF=sys.argv[6]
def lim(): resource.setrlimit(resource.RLIMIT_AS,(6<<30,6<<30))
def w_shl(a,y):
    b=y.bit_length(); r=a+2**b-1; p=(2*(r+2)).bit_length(); return a+b+r+4*p+b+1+r
def go(c):
    what,q=c; d=D(doc(q,0)).encode(); t=time.time()
    try: p=subprocess.run([REF,'R/q0','linked-exact','program-stdin',str(len(d))],input=d,capture_output=True,preexec_fn=lim,timeout=25); code=p.returncode; out=p.stdout; err=p.stderr[:90]
    except subprocess.TimeoutExpired as e: code='over 25 s'; out=e.stdout or b''; err=b''
    last=out.split(b'\n')[-2:-1]; ends=out[-1:]==b'\n' or not out
    kind=json.loads(last[0]).get('kind') if last and ends else None
    return f"{what:58} exit {code}  {out.count(10)} lines, last {kind}  {time.time()-t:.1f} s  {err.decode()}"
cases=[(f'1 << {n}, priced',Q('shl',1,y,w_shl(1,y),2**70)) for n,y in(('2^14',2**14),('2^17-1',2**17-1),('2^20-1',2**20-1),('2^24-1',2**24-1),('2^29-1',2**29-1),('2^31',2**31),('2^54',2**54),('2^61',2**61),('2^64',2**64),('2^200',2**200))]
cases+=[(f'0 << {n}, priced',Q('shl',0,y,w_shl(1,y),2**70)) for n,y in(('2^64',2**64),('2^200',2**200))]
cases+=[('1 << 2^64, W one short',Q('shl',1,2**64,w_shl(1,2**64)-1,2**70)),('1 << 2^64, paid, C = 5',Q('shl',1,2**64,w_shl(1,2**64),5))]
for k in(20000,60000,120000,250000): cases+=[(f'1 << 2^{k-1}, W = 2^{k-1}, C = 0: b = bits(W), no certificate',Q('shl',1,2**(k-1),2**(k-1),0)),(f'1 << 2^{k}, W = 2^10, C = 2^{k+5}: certified',Q('shl',1,2**k,2**10,2**(k+5)))]
cases+=[(f'{o} of two numbers of 4000 digits',Q(o,2**4000-1,2**4000-3,10**12,10**9)) for o in('mul',)]+[('divmod 2^3000-1 by 2^1500-1',Q('divmod',2**3000-1,2**1500-1,10**12,10**9))]
if __name__=='__main__':
    with ThreadPoolExecutor(3) as ex:
        for l in ex.map(go,cases): print(l,flush=True)
