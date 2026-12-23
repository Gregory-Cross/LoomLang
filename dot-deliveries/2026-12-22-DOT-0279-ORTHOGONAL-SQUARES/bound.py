"""Symbolic order-six bound only: count activations by prefix sizes, not actual search."""
from math import factorial
from pathlib import Path
import json
import model
D=Path(__file__).parent
# Work, construction, paid steps, let records, analysis pairs (record count = 2 per).
Z=(0,0,0,0,0)
def plus(*v):return tuple(sum(x) for x in zip(*v))
def maxv(*v):return tuple(max(x) for x in zip(*v))
def times(k,v):return tuple(k*x for x in v)
def ev(w,c):return (w,c,1,0,0)
# Arithmetic natural operands and results in 0..n on this program (no large counters).
def local(e,B):
    op=e[0]
    if op in ('v','lit'):return ev(1,0)
    if op=='let':return plus(local(e[2],B),(0,0,0,1,0),local(e[3],B))
    if op=='case':return plus(local(e[1],B),(0,0,0,0,1),maxv(*(local(t[2],B) for t in e[3])))
    if op=='call':return plus(ev(1,0),*(local(x,B) for x in e[2]))
    if op=='tuple':
        j=len(e[1]);return plus(ev(j*B+j+1,j+1),*(local(x,B) for x in e[1]))
    if op=='tag':return plus(ev(B+2,2),local(e[3],B))
    if op=='get':return plus(ev(B+2,0),local(e[1],B),local(e[2],B))
    if op=='length':return plus(ev(1+B,B),local(e[1],B))
    if op=='prim':return plus(ev(5*B+4*(4*B+4).bit_length()+4,B+1),local(e[2],B),local(e[3],B))
    raise AssertionError(op)

def run(n):
    B=max(1,n.bit_length());M=factorial(n-1)
    P=lambda r:factorial(n)//factorial(n-r)
    counts=dict(main=1,rowsok=n+1,rowok=n*(n+1),earliercol=n*n*(n+1)//2,earlierrow=n*n*(n+1)//2,
       groups=n+1,gen=sum(P(r) for r in range(1,n+1)),
       scan=(n+1)*sum(P(r) for r in range(1,n)),
       fresh=n*sum((r+1)*P(r) for r in range(1,n)),
       cover=sum(M**d for d in range(n+1)),
       trygroup=(M+1)*sum(M**d for d in range(n)),
       allfree=M*sum((d+1)*M**d for d in range(n)),
       disjoint=(n+1)*M*sum(d*M**d for d in range(n)))
    assert set(counts)==set(model.P)
    local_table={f:local(body,B) for f,(pars,body) in model.P.items()}
    per=plus(ev(1,0),*(times(k,local_table[f]) for f,k in counts.items()))
    def pack(v):return dict(zip(('W','C','paid','lets','analyses','logical_lines'),(*v,v[2]+v[3]+2*v[4]+1)))
    return dict(n=n,width=B,group_cap=M,activation_bounds=counts,per_activation=local_table,per_table=pack(per),all_reduced=pack(times(9408,per))|{'logical_lines':9408*(per[2]+per[3]+2*per[4]+1)})
d=run(6);(D/'BOUND6.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d,indent=2))
