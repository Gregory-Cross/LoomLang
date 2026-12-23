# Additional algebra-only checks frozen in FREEZE.md; no runtime source execution.
import itertools
count=0
for a in range(1,42):
    ell=(a+31)//32
    assert 1<=ell<=a
for B0,Kt in itertools.product(range(1,41),range(41)):
    old=max(B0,2*(Kt+1))
    # Suppose B0 represents initial table and postinitial resize source
    # used B<=Kt+1 keys; compare symbolic upper, not actual allocation.
    for B in (1,max(1,Kt+1)):
        assert 2*B<=old
        assert 3*B<=B0+3*(Kt+1)
        count+=1
print('resize algebra',count)
count=0
for N,R,E in itertools.product(range(41),repeat=3):
    # Small abstract independent cap for root pushes instead of big walk.
    max_push=2*N
    outer_bound=max_push*(1+E)+R+1
    assert max_push+max_push*E+R<=outer_bound
    count+=1
print('root-walk bound substitutions',count)
count=0
for N,U in itertools.product(range(41),repeat=2):
    # Direct check of maximum over nonnegative nl,na with nl+na<=U(N+1).
    # No actual sequence; endpoints suffice for affine expression.
    total=U*(N+1)
    for nl,na in ((total,0),(0,total),(0,0),(total//2,total-total//2)):
        assert nl+na<=total
        assert (N+1+nl+2*na)*3+7<= (N+1+2*total)*3+7
        count+=1
print('stdout envelope substitutions',count)
count=0
for J in range(1,41):
    for k in range(1,J+1):
        assert 2*(k*(k-1)//2)<=(J-1)*k
        count+=1
print('call-pair amortization substitutions',count)
print('PASS, conditional algebra only')
