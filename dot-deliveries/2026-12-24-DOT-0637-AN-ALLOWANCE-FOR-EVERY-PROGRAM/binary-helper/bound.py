"""Hand static upper bound for source 13, plain canonical shape only."""
import math
def bits(x): return max(1,x.bit_length())
# Columns: read/call, natural compare, natural add, get, length, case form.
C={
 'check': (104,0,0,6,5,2),
 'matrix': (9,0,0,0,1,0),
 'matrixScan': (15,1,1,1,0,0),
 'vec': (8,0,0,0,1,0),
 'vecScan': (14,1,1,1,0,0),
 'wordProof': (24,0,0,2,1,0),
 'wordScan': (26,1,2,1,0,0),
 'colParity': (21,1,1,3,0,0),
 'plain': (32,0,0,2,1,1),
 'pow2': (10,1,2,0,0,0),
 'weight': (12,1,2,1,0,0),
 'blocks': (26,1,2,1,1,0),
 'pairLoop': (23,1,2,2,0,0),
 'plainPair': (24,0,0,0,1,0),
 'plainWord': (23,1,2,3,0,0),
 'xor': (5,0,0,0,0,0),
 'eq-le-lt': (5,1,0,0,0,0),
}
def counts(n,m,P_override=None):
    P=(1<<m)-1 if P_override is None else P_override
    vt=m*n+m+2*n  # vecScan nonterminal
    # eq: check 9, matrix 1, vec(m+3), wordProof 1, wordScan n,
    # colParity nm, plainWord Pn, xor nm+Pn, plainPair 2P, blocks 1, plain 2.
    eq=9+1+(m+3)+1+n+n*m+P*n+(n*m+P*n)+2*P+1+2
    le=4+vt+2*P
    lt=3
    A={
      'check':1,'matrix':1,'matrixScan':m+1,'vec':m+3,'vecScan':vt+m+3,
      'wordProof':1,'wordScan':n+1,'colParity':n*(m+1),
      'plain':1,'pow2':m+1,'weight':n+1,'blocks':m+1,
      'pairLoop':P+m,'plainPair':P,'plainWord':P*(n+1),'xor':n*m+P*n,
      'eq-le-lt':eq+le+lt,
    }
    return tuple(sum(C[f][j]*A[f] for f in C) for j in range(6))
def allowance(n,m,d,P_override=None,B_override=None):
    B=bits(max(6,n,m,1<<m,d)) if B_override is None else B_override
    p=bits(4*B+4)
    reads,compare,add,get,length,case=counts(n,m,P_override)
    return (1+reads+compare*(4*B+4+4*p)+add*(5*B+3+4*p)+get*(B+2)+length*(B+1)+3*case,
            2*compare+B*(add+length)+2*case)
def right(x):
    # Source input [n,G,d,claim ordinal=0,witness=[coef,word],lower].
    def nat(t): return type(t) is int and t>=0
    def vec(t,l): return type(t) is tuple and len(t)==l and all(type(b) is int and b in (0,1) for b in t)
    if type(x) is not tuple or len(x)!=6: return False
    n,G,d,claim,witness,W=x
    if not nat(n) or not nat(d) or claim!=0 or type(G) is not tuple: return False
    m=len(G)
    return (all(vec(v,n) for v in G) and type(witness) is tuple and len(witness)==2
            and vec(witness[0],m) and vec(witness[1],n) and type(W) is tuple
            and len(W)==1<<m and all(vec(v,n) for v in W))
def formula(x):
    assert right(x)
    return allowance(x[0],len(x[1]),x[2])
