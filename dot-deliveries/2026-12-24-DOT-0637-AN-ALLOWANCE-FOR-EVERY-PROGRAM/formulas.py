"""Draft size-only allowances. Mathematical formulas, not an evaluator or a host resource guarantee."""
from collections import Counter
def bits(n):return max(1,n.bit_length())
cats=('unit','get','length','compare','add','sub','case','tuple3')
# Static tree counted upper vectors, row order above.
NINE={
'finite':[(796,62,11,59,14,19,1,1),(103,5,1,10,3,0,0,0),(275,26,2,21,6,10,0,0),(61,7,0,4,3,1,0,1)],
'noPath':[(393,21,6,30,3,4,0,0),(19,1,0,2,1,0,0,0),(169,11,2,14,2,2,0,0),(0,)*8],
'negative':[(659,43,12,47,10,5,0,3),(0,)*8,(129,6,2,11,1,0,0,0),(183,21,0,12,9,3,0,3)]}
ELEVEN=[(788,63,19,57,13,0,1,0),(335,28,2,26,7,0,0,0),(275,30,9,22,5,0,0,0),(131,13,2,9,6,0,0,0),(45,4,0,4,1,0,0,0),(98,12,1,7,5,0,0,0),(136,12,0,10,8,0,0,0),(23,2,0,2,2,0,0,0),(26,4,0,2,2,0,0,0),(29,6,0,2,2,0,0,0)]
def quote_vector(D):
 assert D>=1;P=bits(4*D+4)
 return [(1,0),(2*D+2,0),(D+1,D),(4*D+4+4*P,2),(5*D+3+4*P,D),(5*D+2+4*P,D),(D+2,2),(3*D+4,4)]
def bill(rows,scales,D):
 counts=[sum(r[j]*v for r,v in zip(rows,scales)) for j in range(8)]
 q=quote_vector(D)
 return tuple(sum(n*p[i]for n,p in zip(counts,q))for i in (0,1))
def walk(n,m,p,M,mode='finite'):
 if min(n,m,p,M)<0:raise ValueError('nonnegative sizes')
 D=bits(max(6,n+1,m+1,p+1,(p+3)*max(1,M)))
 return bill(NINE[mode],[1,n,m,p],D)
def planar(n,m,h,R,F,z,M):
 if min(n,m,h,R,F,z,M)<0 or z>n:raise ValueError('nonnegative sizes, z<=n')
 D=bits(8*max(5,n,m,h,R,F,M)+8)
 return bill(ELEVEN,[1,n,m,h,R,F,z,z*n,z*m,z*h],D)
def colouring(n,k):
 if not 0<=k<=n:raise ValueError('need 0<=k<=n')
 A=n*(n-1)//2;B=k*(k-1)//2;r=max(1,n);l=bits(max(n,5));p=bits(4*l+4);q=bits(4*r+4)
 counts=(115+105*n+42*k+66*A+33*B,5+5*n+k+5*A+3*B,4,31+21*n+9*k+9*A+5*B,n,4*n+2*k+2*A+B,2*n+3*A+B,n+3*A+B)
 tariffs=((1,0),(2+l,0),(1+l,l),(4*l+4+4*p,2),(4*r+4+4*q,2),(5*l+4*p+2,l),(3*r+2*l+4*bits(2*(r+2)),r),(r+4+4*bits(2*(r+3)),1))
 return tuple(sum(n*q[i]for n,q in zip(counts,tariffs))for i in (0,1))
