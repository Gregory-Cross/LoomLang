"""Analytical checks on frozen measured tables. Never construct H10."""
from math import prod,comb,factorial
from pathlib import Path
import json
def counts(t):
    k=t//2
    e=[prod(range(t-1,t-1-2*l,-2)) for l in range(k+1)]
    n=e[-1];s=sum(e);p=s-n
    restore=sum(e[l]*(t-2*l)*(t-2*l-1)//2 for l in range(k))
    h=sum(r*comb(k-1,r-1)*2**(r-1)*factorial(r-1)*prod(range(2*(k-r)-1,0,-2)) for r in range(1,k+1))*n
    # Paid own-function contributions; nested calls counted in their callers.
    base=13*t+15+23*n+28*p+2+29*(s-1)+2*p+11*(restore-s+1)+2*(s-1)
    packed=base+n*(52+5*8+29*k+19*(k*(k-1)+(8-t)*k)+2*(8-t)) if t<=8 else None
    fallback=base+2*n
    return dict(t=t,n=n,partials=e,states=s,restore=restore,hops=h,pairs_packed=packed,pairs_fallback=fallback,clock=10*k-6)
def path_counts(mat):
    # Tally only the old stipulated fixed path, not an alternative rank algorithm.
    n=len(mat);assert n in (3,15,105)
    rows=mat;A=X=L=ones=rank=0;fold=eight=0
    for j in range(n):
        out=[];p=None
        for r in rows:
            A+=1;x=r[1:]
            if not r[0]:out.insert(0,x)
            elif p is None:p=x;rank+=1
            else:
                # the actual row-pair operation, in the old declared order
                ell=len(x);v=sum(x);X+=1;L+=ell;ones+=v
                g,b=divmod(ell,8);fold+=32*ell+v+7;eight+=125*g+(3 if not b else 15*b+1)+v
                out.insert(0,[a^b for a,b in zip(x,p)])
        rows=out
    workbase=21*A+rank+8*X+11*n+5
    cbase=5*A-3*rank+6*X+6*n+sum(i.bit_length() for i in range(1,rank+1))
    return dict(A=A,X=X,L=L,ones=ones,rank=rank,fold_paid=workbase+fold,eight_paid=workbase+eight,fold_C=cbase+10*L,eight_C=cbase+5*L)
out=[]
for t in (4,6,8):
    p=counts(t);n=p['n'];h=p['hops']
    bit_sum=n*n+(2*h-n*n)*sum(i.bit_length() for i in range(1,t))//(t-1)
    m=22*n*n+13*h+33*n+2
    matrix=[m,m+2*h+bit_sum+12*n*n+14*n,5*n*n+8*n]
    for arm in ('fold','eight'):
        d=json.loads(Path(f'COUNTS-{t}-{arm}.json').read_text())
        assert d['phases']['pairs'][0]==p['pairs_packed']
        assert d['phases']['clock'][0]==p['clock']
        assert d['calls']['walk']==h
        assert d['phases']['matrix']==matrix
        a=path_counts(d['tables']['table'])
        assert d['phases']['rank'][0]==a[arm+'_paid']
        assert d['phases']['rank'][2]==a[arm+'_C']
        assert d['calls']['eliminate']==a['A']+n+1
        assert d['xor_seq_cells']==a['L']
    p.update(matrix=matrix,rank_path=a,checked_arms=2)
    out.append(p)
p=counts(10);n=p['n'];h=p['hops'];k=5
p['matrix_fallback_paid_range']=[23*n*n+30*n+2+43*h,23*n*n+30*n+2+(19+2*(19*(k-1)+17))*h]
# Known first-column degree via alternating tours; no H10 generation.
x=2**(k-1)*factorial(k-1)-1
p['first_column_xor_applications']=x;p['first_column_xor_cells']=x*(n-1)
p['eight_first_xor_frames']=3+(n-1+7)//8
p['rank_paid_lower_conditional_rank16']=21*n*(n-16)+16+8*x+11*n+5+32*x*(n-1)+7*x
p['rank_paid_upper_fold']=21*n*n+n+8*n*n+11*n+5+33*(n-1)*n*n//2+7*n*n
# Not a confidence interval: scaling two observed densities only illustrates uncertainty.
p['fold_paid_density_scenarios']=[round(x['rank_path']['fold_paid']*(n/x['n'])**3) for x in out[1:]]
p['t10']='PAPER ONLY, no execution'
Path('PHASE-CHECKS.json').write_text(json.dumps(dict(checked=out,forecast=p),indent=2)+'\n')
print('Six phase cross-checks agree; t10 arithmetic only:',p)
