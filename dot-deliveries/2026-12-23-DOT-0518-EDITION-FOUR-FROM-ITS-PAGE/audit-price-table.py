#!/usr/bin/env python3
"""Post-reveal, independent audit of the E4-b price table against the bound archive.
Only aggregate totals are emitted. This is not a reference evaluator."""
import collections, json, lzma, sys
bits=lambda x:max(1,x.bit_length())
counts=collections.Counter();differences=collections.Counter()
def check(key,expected,actual):
    counts[key]+=1
    if expected!=actual:differences[key]+=1
for line in lzma.open(sys.argv[1],'rt'):
    name,observer,record=json.loads(line)
    for row in map(json.loads,record.splitlines()):
        for frag in row.get('fragments',[]):
            if 'e4_price' not in frag:continue
            e=frag['e4_price']; route=e['route']; a=e.get('a'); b=e.get('b')
            if route.endswith('.wrong-kind'):
                w=sum(e['contributions'])+1
                check('wrong kind quote',[w,0],frag['requested']); continue
            W,C=row['balances_before'];m=max(a,b);p=bits(2*(a+b+2));B=b+1;K=max(1,a-b+1)
            if route=='shl.natural' and b>=bits(W)+2:
                check('certified stop keys',{'a','alpha','b','route'},set(e))
                check('certified stop quote',[None,None],frag['requested']);continue
            if route=='mul.natural':R=a+b;T=8*p;g=2*(a*b+R)
            elif route=='divmod.zero':R=3;T=0;g=1
            elif route=='divmod.short':R=a+4;T=8*p;g=R
            elif route=='divmod.funded':R=a+4;T=B+8*p;g=2*B+2*K*(3*B+1)+2*b+3
            elif route=='shl.natural':
                R=a+(1<<b)-1;p=bits(2*(R+2));T=4*p;g=b+1+R
            elif route=='shr.natural':
                p=bits(2*(a+2));T=4*p
                if b>bits(a):R=g=1
                else:R=max(1,a-(0 if b==1 else 1<<(b-1)));g=b+R
            elif route in ('and.natural','or.natural','xor.natural'):
                R=min(a,b) if route=='and.natural' else m;T=4*p;g=R+1
            else:raise ValueError(route)
            w=a+b+R+T+g
            for key,val in {'alpha':a+b,'R':R,'p':p,'T':T,'gamma':g}.items():check(route+' '+key,val,e.get(key))
            if route in ('divmod.short','divmod.funded'):
                check(route+' K',K,e.get('K'));check(route+' L',min(a,b),e.get('L'))
            c=3 if route=='divmod.zero' else a+4 if route=='divmod.short' else None
            check(route+' quote',[w,c],frag.get('requested'))
print(json.dumps({'checked':dict(sorted(counts.items())),'differences':dict(sorted(differences.items())),'total':sum(counts.values())},indent=2))
