"""frac_solve accepted and singular systems on the evaluator (small numbers)."""
import json,random
from interp import *;from oracle import *;from native import go
L=json.load(open('L.json'));R=random.Random(6)
def main():
    n=v=bad=0
    for _ in range(12):
        q=[]
        for _ in range(3):
            f=lambda:fr(F(R.randint(-4,4),R.randint(1,3)));x=[f() for _ in range(6)]
            if R.random()<.25:k=R.randint(-2,2);x[2]=fr(val(x[0])*k);x[3]=fr(val(x[1])*k)
            q.append(('frac_solve',x))
        r,mv,m=go(L,q);e=tuple(expect(o,x) for o,x in q);n+=3;v+=sum(y.j==0 for y in e)
        bad+=r['result']!=show(e) or r['paid']!=[m.W,m.C]
    print('solve calls',n,'solved',v,'singular',n-v,'bad starts',bad)
big(main)
