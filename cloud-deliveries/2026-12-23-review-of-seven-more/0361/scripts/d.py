"""Every public definition x every argument position x every listed bad value: does anything but the documented refusal come back?"""
import json,collections
from interp import *;from oracle import *;from gen import G,BAD
def main():
    m=M(json.load(open('L.json')));g=G(12);n=ref=0;odd=collections.defaultdict(list);wrong=[]
    for op in ARITY:
        for i in range(ARITY[op]):
            for b in BAD:
                for k in('small','edge'):
                    x=g.args(op,k);x[i]=b;v=m.call(op,x);e=expect(op,x);n+=1
                    if not same(v,e): wrong.append((op,x,v))
                    if refused(op,v): ref+=1
                    else: odd[op,i].append(show(b))
    print('calls',n,'refused',ref,'unlike the page',len(wrong));
    for k,v in odd.items(): print('answered',k,sorted(set(v)))
big(main)
