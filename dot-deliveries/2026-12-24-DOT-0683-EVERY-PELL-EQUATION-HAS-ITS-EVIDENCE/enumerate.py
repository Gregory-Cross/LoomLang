"""Healthy mathematical whole-number tests only; no host evaluator probes."""
from math import isqrt
import json,hashlib,sys
from pathlib import Path

def by_rows(d):
    s=isqrt(d)
    assert s*s<d<(s+1)**2
    m,z,a=0,1,s
    p,q,r,t=s,1,1,0
    rows=[]
    while True:
        M=z*a-m
        assert 1<=M<=s and (d-M*M)%z==0
        Z=(d-M*M)//z
        A=(s+M)//Z
        assert 1<=Z<=s+M and M+Z>s
        assert 1<=A<=2*s and A*Z<=s+M<(A+1)*Z
        # Convergent at current index, not AFTER the final coefficient:
        assert p*p-d*q*q == (-1 if len(rows)%2==0 else 1)*Z
        rows.append((M,Z,A))
        assert len(rows)<=2*s*s
        if Z==1:
            assert M==s and A==2*s
            x,y=(p,q) if len(rows)%2==0 else (2*p*p+1,2*p*q)
            assert x>0 and y>0 and x*x-d*y*y==1
            return s,rows,x,y
        p,q,r,t=A*p+r,A*q+t,p,q
        m,z,a=M,Z,A

def via_cycle(d,s):
    # Different stopping rule: use the pair's explicit inverse to require
    # the first positive state to be the one repeated, and compute only
    # the list of rows (no convergents).
    def nxt(m,z):
        a=(s+m)//z
        M=z*a-m
        return M,(d-M*M)//z
    first=nxt(0,1)
    path=[];seen={};u=first
    while u not in seen:
        seen[u]=len(path);path.append(u)
        assert len(path)<=2*s*s
        v=nxt(*u)
        old_z=(d-v[0]*v[0])//v[1]
        old_a=(s+v[0])//old_z
        assert (old_z*old_a-v[0],old_z)==u
        u=v
    assert seen[u]==0 and u==first
    assert path[-1]==(s,1) and all(z>1 for m,z in path[:-1])
    return [(m,z,(s+m)//z) for m,z in path]

allrows=[]
for d in range(2,1001):
    s=isqrt(d)
    if s*s==d:continue
    s,r,x,y=by_rows(d)
    assert via_cycle(d,s)==r
    # Rebuild convergent independently from source a's, ending before final A.
    # Use 0/1 and 1/0 as the pre-convergent pair, and one period or two.
    coeffs=[row[2] for row in r]
    aa=[s]+(coeffs*(2 if len(r)%2 else 1))[:-1]
    p,prev_p,q,prev_q=1,0,0,1
    hit=[]
    for idx,a in enumerate(aa):
        p,prev_p,q,prev_q=a*p+prev_p,p,a*q+prev_q,q
        if p*p==d*q*q+1:hit.append(idx)
    assert [p,q]==[x,y] and hit==[len(aa)-1]
    allrows.append(dict(d=d,s=s,L=len(r),x=str(x),y=str(y),rows=r))
maximum=max(r['L'] for r in allrows)
largest=[r for r in allrows if r['L']==maximum]
xx=max(allrows,key=lambda r:int(r['x']))
print(json.dumps(dict(count=len(allrows),longest=maximum,longest_d=[r['d'] for r in largest],max_x_d=xx['d'],max_x=xx['x'],max_y=xx['y'],max_x_decimal_digits=len(xx['x']),select=[r for r in allrows if r['d'] in (7,13,661,991)],all=allrows),sort_keys=True))
