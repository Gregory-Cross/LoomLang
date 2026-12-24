"""Independent finite Dijkstra controls over subsets for targets 2..20; literal costs."""
import heapq,sys
def bits(n):return max(1,n.bit_length())
def cost(m,a,b,z):return bits(max(a,b)) if m==3 else bits(z)+(0 if m==4 else m)
def brute(mode,limit):
    start=frozenset((0,1)); Q=[(0,0,start)];D={start:0};ans={0:0,1:0};n=0
    while Q and len(ans)<limit+1:
        c,_,s=heapq.heappop(Q)
        if D[s]!=c:continue
        for z in s:
            if z<=limit:ans.setdefault(z,c)
        for a in s:
            for b in s:
                for z in ((a+b,) if mode==4 else (a+b,max(0,a-b))):
                    if z in s:continue
                    cc=c+cost(mode,a,b,z);t=s|{z}
                    if cc<D.get(t,10**9):
                        n+=1;D[t]=cc;heapq.heappush(Q,(cc,n,t))
        if len(D)>2000000:raise RuntimeError('independent state cap')
    return ans
def read(lines):
    out={}
    for l in lines:
        f=l.split()
        if len(f)<5 or f[2]!='EXACT':continue
        m,n,C=map(int,(f[0],f[1],f[3]));s={0,1};sC=0
        for e in f[5:]:
            op='+' if '+' in e else '-'
            z,c=e.split(':');a,b=map(int,z.split(op));assert a in s and b in s
            x=a+b if op=='+' else max(0,a-b)
            assert x not in s and int(c)==cost(m,a,b,x)
            s.add(x);sC+=int(c)
        assert n in s and C==sC,(n,C,sC)
        assert out.setdefault((m,n),C)==C
    return out
if __name__=='__main__':
    out=read(l for f in sys.argv[1:] for l in open(f))
    for m in sorted({k[0] for k in out}):
        print('mode',m,'witness count',sum(a==m for a,_ in out))
        try:
            a=brute(m,20); assert all(out[m,n]==a[n] for n in range(2,21))
            print('independent 19/19')
        except RuntimeError as e:print('UNKNOWN',e)
        bad=[(n,out[m,n],out[m,2*n],cost(m,n,n,2*n)) for k,n in out if k==m and (m,2*n) in out and out[m,2*n]!=out[m,n]+cost(m,n,n,2*n)]
        print('first counterexample in available pairs',min(bad) if bad else None)
