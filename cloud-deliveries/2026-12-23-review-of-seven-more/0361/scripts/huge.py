"""Integers of 400 to 3300 bits (up to about 990 digits) and two large fraction calls on the evaluator."""
import json,random
from interp import *;from oracle import *;from native import batch
from lite import run
L=json.load(open('L.json'))
def main():
    R=random.Random(2);n=bad=0
    for b in(400,1000,3300):
        for sg in((1,1),(1,-1),(-1,1),(-1,-1)):
            x=sg[0]*(R.getrandbits(b)|1<<(b-1));y=sg[1]*(R.getrandbits(b//2)|1);t=[Z(x),Z(y)]
            cs=[(o,t) for o in('add','sub','cmp')]+([('mul',t),('div',t)] if b<3300 else [])+[('neg',t[:1]),('size',t[:1]),('add',[t[0],Z(-x)]),('cmp',[t[0],t[0]])]
            r=run(batch(L,cs)[0]);n+=len(cs);print(b,sg,r['status'],r['bytes']>>20,'MB',flush=True);bad+=r['result']!=show(tuple(expect(o,v) for o,v in cs))
    q=[('frac_read',[(Z(6*(2**400+7)),4*(2**399+3))]),('frac_cmp',[(Z(2**330+1),2**329+3),(Z(2**330+3),2**329+3)])]
    print('integers',n,bad,flush=True);r=run(batch(L,q)[0]);n+=2;print('huge calls',n,'bad batches',bad,'fractions',r['status'],r['result']==show(tuple(expect(o,v) for o,v in q)))
big(main)
