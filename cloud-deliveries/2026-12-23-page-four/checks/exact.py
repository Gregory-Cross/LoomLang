"""exact.py [LOWER] : for which widths is S of divmod.funded exact? LOWER is an expression in a and b; default max(5,a-b+4)"""
import sys
from collections import defaultdict
low=sys.argv[1] if len(sys.argv)>1 else 'max(5,a-b+4)'; bits=lambda n:max(1,n.bit_length()); s=defaultdict(set)
for n in range(1<<10):
    for d in range(1,1<<8):
        a,b=bits(n),bits(d)
        if a>=b: q,r=divmod(n,d); s[a,b].add(3+bits(q)+bits(r))
bad=[(a,b,'never',sorted(S-v),'missing',sorted(v-S)) for (a,b),v in sorted(s.items()) for S in [{a+4} if b==1 else set(range(eval(low),a+5))] if S!=v]
print(len(s),'pairs of widths,',len(bad),'not exact',bad[:3])
