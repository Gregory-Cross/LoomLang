"""Runs the author left incomplete (128 MiB output cap): start built by my own code, evaluator output streamed and counted.  big.py name..."""
import sys,time,resource,json
from lib import *
g=sum(1<<i for i in(0,1,5,6,7,9,11));G23=[g<<j for j in range(12)];G24=extm(G23,23)
def ham(s):
    n=2**s-1;return [sum(1<<(i-1) for i in range(1,n+1) if i==j or (i&(i-1)==0 and i&j)) for j in range(1,n+1) if j&(j-1)],n
H4,n4=ham(4);sx=[sum((i>>b&1)<<(i-1) for i in range(1,16)) for b in range(4)];rm=[2**16-1]+[sum((i>>b&1)<<i for i in range(16)) for b in range(4)]
J={'golay24-strong':('p',lambda:st(G24,24,8,4)),'golay23-ext':('x',lambda:ex(G23,23,7,4)),'golay23-plain':('p',lambda:plain(G23,23,7)),'golay24-plain':('p',lambda:plain(G24,24,8)),'golay23-strong':('p',lambda:st(G23,23,7,1)),
 'hamming15-plain':('p',lambda:plain(H4,15,3)),'simplex15-strong':('p',lambda:st(sx,15,8,4)),'rm14-strong':('p',lambda:st(rm,16,8,4)),
 'golay24-strong-false-9':('p',lambda:st(G24,24,12,4))}
def st(M,n,d,q):return (n,tuple(vec(x,n) for x in M),d,2,wit(M,n,d),strong(dual(M,n),n,q,(d-q)//2 if d<12 else 2))
def ex(M,n,d,q):X=extm(M,n);return (n,tuple(vec(x,n) for x in M),d,4,wit(M,n,d),(tuple(vec(x,n+1) for x in X),strong(dual(X,n+1),n+1,q,(d+1-q)//2)))
for a in sys.argv[1:] if __name__=="__main__" else []:
    w,f=J[a];o=f();r=fast([o],w)[0];t=time.time();e=evaluate(start(o,r[1],r[2],w),None);u=resource.getrusage(resource.RUSAGE_CHILDREN)
    print(json.dumps(dict(run=a,reader=[r[4],r[1],r[2],r[3]],evaluator=[e['out'],*e['paid'],e['E']],same=[e['out'],*e['paid'],e['E']]==[r[4],r[1],r[2],r[3]],exit=e['exit'],stderr=e['err'],bytes=e['bytes'],seconds=round(time.time()-t),peak_child_MB=u.ru_maxrss//1024),ensure_ascii=False),flush=True)
