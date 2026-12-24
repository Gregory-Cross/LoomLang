import sys,json,random,re;sys.path.insert(0,'.')
from common import *
from math import lcm
from fractions import Fraction as F
def solve(rows):
    n=len(rows);M=[[F(a) for a in r] for r in rows]
    for j in range(n):
        p=next((i for i in range(j,n) if M[i][j]),None)
        if p is None:return None
        M[j],M[p]=M[p],M[j];q=M[j][j];M[j]=[a/q for a in M[j]]
        for i in range(n):
            if i!=j and M[i][j]:
                c=M[i][j];M[i]=[a-c*b for a,b in zip(M[i],M[j])]
    return [r[n] for r in M]
def linked(xs):
    r=()
    for x in reversed(xs):r=(x,r)
    return r
def system(kind,n,seed=1):
    g=random.Random(seed)
    if kind=='dense':return [[g.randint(-9,9) for _ in range(n+1)] for _ in range(n)]
    if kind=='band':return [[(4 if i==j else -1 if abs(i-j)==1 else 0) for j in range(n)]+[g.randint(-9,9)] for i in range(n)]
    if kind=='hilbert':
        return [[lcm(*range(i+1,i+n+1))//(i+j+1) for j in range(n)]+[lcm(*range(i+1,i+n+1))] for i in range(n)]
if __name__=='__main__':
    import gen,rival;t=gen.program();r=rival.program()
    for kind in sys.argv[1].split(','):
        for n in map(int,sys.argv[2].split(',')):
            A=system(kind,n);x=solve(A);d=lcm(*(v.denominator for v in x));w=[int(v*d) for v in x]
            a=run(start(t,value(n,A,'solution',(w,d))));print(kind,n,'digits of d',len(str(d)),'| check',a[0],a[1],a[2],'lines',a[3]>>20,'MiB %.1f s'%a[4],end=' ',flush=True)
            if len(sys.argv)<4:
                b=run(start(r,linked([linked([z(v) for v in q]) for q in A])));
                if isinstance(b[0],str):
                    nums=[(-1 if s=='1' else 1)*int(v) for s,v in re.findall(r'signed\.([01])\((\d+)\)',b[0])]
                    ok=len(nums)==n+1 and all(F(v,nums[0])==y for v,y in zip(nums[1:],x))
                else: ok=b[0]
                print('| solve right',ok,b[1],b[2],'lines %.1f s'%b[4],'| ratio %.1f %.1f'%(b[1][0]/a[1][0],b[1][1]/a[1][1]) if b[1] else '')
            else:print()
