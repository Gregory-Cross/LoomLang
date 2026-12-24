"""The tables of `price` (quote) against what the evaluator charges, on drawn operands."""
from h import *
import random
r=random.Random(5); bad=n=0; over=0
seen={}
for i in range(700):
    op=r.choice('add sub compare mul divmod shl shr and or xor'.split()); a=r.getrandbits(r.choice([1,2,3,5,8,13,40])); b=r.getrandbits(r.choice([1,2,3,4])if op in('shl','shr') else r.choice([1,2,3,5,8,13,40]))
    if r.random()<.1: b=0
    e={'add':'x[0] + x[1]','sub':'x[0] - x[1]','mul':'x[0]*x[1]'}.get(op,f'{op}(x[0], x[1])')
    got=t(f'edition 4\nmain(x) = {e}\n',f'<{a}, {b}>')[1]
    base=1+2*(1+1)+2+2+(L.bits(1))-1   # entry; x read and position read twice; get 2+bits(i), bits(0)=bits(1)=1
    base=1+2*(1+1+3)
    w,c=L.quote(op,L.bits(a),L.bits(b),b==0)
    n+=1; ok=got[0]-base==w and got[1]<=c
    s=seen.setdefault(op,[0,0,None]); s[0]+=1
    if not ok: s[1]+=1; s[2]=s[2] or (a,b,got[0]-base,got[1],w,c)
print(n,'operations; op: tried, not as quoted, first of these (a, b, paid work, constr., quoted work, most constr.)')
for k,v in seen.items(): print(' ',k,*v)
