"""Arithmetic on header-width/count bounds only; n=134/344 are never graphs."""
import json
from pathlib import Path
def b(x):return max(1,x.bit_length())
def p(a,d):return 4*b(2*(a+d+2))
def fee(op,a,d):
    m=max(a,d)
    if op=='add':return a+d+3*(m+1)+p(a,d)
    if op=='sub':return a+d+a+2*(m+1)+p(a,d)
    if op=='cmp':return a+d+4+p(a,d)+2*m*(a==d)
    if op=='and':return a+d+min(a,d)+p(a,d)+2*(m+1)
    if op=='xor':return a+d+m+p(a,d)+2*(m+1)
    if op=='shl':
        R=a+(1<<d)-1
        return a+d+2*R+4*b(2*(R+2))+d+1
    if op=='shr':
        R=max(1,a-(0 if d==1 else 1<<(d-1)))
        return a+d+2*R+4*b(2*(a+2))+d*(d<=b(a))
    raise ValueError(op)
def box(op,A,D,cmin,cmax):
    vals=[fee(op,a,d) for a in A for d in D]
    return min(vals),max(vals),cmin,cmax
def fixed(w,c):return w,w,c,c
def combine(rows):
    total=[sum(k*r[i] for k,r in rows.values()) for i in range(4)]
    return {'total_Wlo_Whi_Clo_Chi':total,'rows':{name:{'count':k,'single_Wlo_Whi_Clo_Chi':r,'subtotal':[k*z for z in r]} for name,(k,r) in rows.items()}}
def raw(n,Q,L):
    X=Q-1;S=X-n;m=b(n);G=range(1,m+1)
    rows={'unit':(1+n+1+3*Q+2*X+2*L+5+2*n+5*X+3*L+S+6+5*n+10*Q+12*X+10*L+S,fixed(1,0)),
      'length':(1,fixed(1+m,m)),
      'cmp':(n+Q+L+2,box('cmp',G,G,2,2)),
      'sub':(n,box('sub',G,[1],1,m)),
      'add':(X,box('add',G,[1],1,m)),
      'tuple':(X,(5,m+4,3,3)),
      'case':(X,fixed(3,2)),
      'listget':(2*L+3*X+S,fixed(3,0)),
      'graphget':(2*L,(3,m+2,0,0))}
    return combine(rows)
def masks(n,Q,T,arm):
    m=b(n);X=Q-1;F=T-X
    G=range(1,m+1);M=range(1,n+1)
    unit=1+3*Q+2*X+F+5+Q+4*X+2*T+F+(F if arm=='B' else 0)+4+10*Q+15*X+2*F+(2*T if arm in 'AC' else T)
    rows={'unit':(unit,fixed(1,0)),
       'length':(1,fixed(1+m,m)),
       'rootcmp':(1,fixed(fee('cmp',m,m),2)),
       'maxcmp':(Q,box('cmp',G,G,2,2)),
       'emptycmp':(Q+X,box('cmp',M,[1],2,2)),
       'testcmp':(T,box('cmp',M if arm=='A' else [1],[1],2,2)),
       'rootshl':(1,fixed(fee('shl',1,m),n+1)),
       'rootsub':(1,fixed(fee('sub',n+1,1),n)),
       'add':(X+F,box('add',G,[1],1,m)),
       'branchshl':(X,box('shl',[1],G,1,n)),
       'xor':(X,box('xor',M,M,1,n)),
       'intersect':(X,box('and',M,M,1,n)),
       'get':(X,(3,m+2,0,0))}
    if arm=='A':
        rows['testshl']=(T,box('shl',[1],G,1,n));rows['testand']=(T,box('and',M,M,1,n))
    else:
        rows['testand']=(T,box('and',M,[1],1,1));rows['testshr']=(F if arm=='B' else T,box('shr',M,[1] if arm=='B' else G,1,n))
    return combine(rows)
out={}
for n,Q in [(134,2700000),(344,890000000)]:
    X=Q-1;S=X-n
    # Q supplied. L and T NOT supplied. Named scenario chosen before symbolic calculation.
    L=2*S; T=(n+1)*X//2
    assert S<=L<=(n-1)*X and X<=T<=n*X
    out[str(n)]={'Q_including_empty_assumption':Q,'assumed_L':L,'assumed_T':T,
                 'raw':raw(n,Q,L), **{a:masks(n,Q,T,a) for a in 'ABC'},
                 'raw_outer_Wlo_Whi_Clo_Chi':[raw(n,Q,S)['total_Wlo_Whi_Clo_Chi'][0],raw(n,Q,(n-1)*X)['total_Wlo_Whi_Clo_Chi'][1],raw(n,Q,S)['total_Wlo_Whi_Clo_Chi'][2],raw(n,Q,(n-1)*X)['total_Wlo_Whi_Clo_Chi'][3]],
                 'masks_outer':{a:[masks(n,Q,X,a)['total_Wlo_Whi_Clo_Chi'][0],masks(n,Q,n*X,a)['total_Wlo_Whi_Clo_Chi'][1],masks(n,Q,X,a)['total_Wlo_Whi_Clo_Chi'][2],masks(n,Q,n*X,a)['total_Wlo_Whi_Clo_Chi'][3]] for a in 'ABC'}}
Path('SYMBOLIC.json').write_text(json.dumps(out,indent=2)+'\n')
for n,v in out.items():
    print(n,'Q,L,T',v['Q_including_empty_assumption'],v['assumed_L'],v['assumed_T'])
    for a in ('raw','A','B','C'):
        print(a,*v[a]['total_Wlo_Whi_Clo_Chi'])
    print('outer',v['raw_outer_Wlo_Whi_Clo_Chi'],v['masks_outer'])
