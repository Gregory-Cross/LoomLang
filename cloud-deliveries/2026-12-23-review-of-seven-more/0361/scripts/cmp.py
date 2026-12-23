"""Model comparisons. usage: cmp.py LIB seed; writes counts."""
import sys,json,collections
from interp import *;from oracle import *;from gen import G
def main():
    lib=json.load(open(sys.argv[1]));m=M(lib);g=G(int(sys.argv[2]));cnt=collections.Counter();bad=[];seen=set()
    plan=dict(small=140,edge=140,mid=140,bad=160,huge=16)
    for op in ARITY:
        for k,n in plan.items():
            if k=='huge' and op=='frac_solve': n=2
            for _ in range(n):
                x=g.args(op,k);seen.add((op,show(tuple(x))));e=expect(op,x)
                try: v=m.call(op,x)
                except Unmatched: v='unmatched'
                good=type(v) is not str and same(v,e)
                cnt[op,k,'refusal' if refused(op,e) else 'value',good]+=1
                if not good: bad.append((op,show(tuple(x))[:300],repr(v)[:200],repr(e)[:200]))
    tot=sum(cnt.values());print('comparisons',tot,'distinct',len(seen),'mismatch',len(bad));print(bad[:10])
    for op in ARITY:
        c=lambda **q:sum(v for (o,k,r,gd),v in cnt.items() if o==op and all(dict(k=k,r=r)[a]==b for a,b in q.items()))
        print(op,'values',c(r='value'),'refusals',c(r='refusal'),'huge',c(k='huge'),sep='\t')
    print({k:sum(v for (o,kk,r,gd),v in cnt.items() if kk==k) for k in plan})
big(main)
