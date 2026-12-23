"""steps.py SRC RUNTIME SCRATCH : counts the steps of each function against the prices, and the digits of the operands that are read.
A step is one turn of a loop over places, as in DIVISION-PRICE.md. The counters go into a copy; each place must be found exactly once."""
import os,sys,random,collections
from common import *
src,runtime,scratch=sys.argv[1:4]; new=split(src); PLANT=os.environ.get('PLANT')
S='steps++;'
OLD=[('size_t sum=carry,lo=',S),('sum+=get(x,i,a)*get(y,k-i,b);',S),('unsigned d=logic(k,get(x,w-1,a),get(y,w-1,b));',S),
 ('for(size_t i=0;i<w;i++)set(&tmp,i,logic(',None),('unsigned d=get(y,i,b);',S),('unsigned d=left?',S),
 ('for(size_t i=B;i--;)set(s,i,i<b-1',None),('for(size_t i=B;i--;)set(s,i,i?',None),('unsigned u=get(s,i,B),v=get(y,i,b);',S),
 ('unsigned u=get(s,i,B),v=get(y,i,b)+borrow;',S),('if(q && k<*qw)set(q,k,take);',S),('unsigned d=get(s,i,B);',S)]
NEW=[('size_t sum=carry,lo=',S),('sum+=get(x,i,a)*get(y,k-i,b);',None),('unsigned d=get(y,i,b);',S),
 ('for (size_t i=B;i--;) set(s,i,i<b-1',None),('for (size_t i=B;i--;) set(s,i,i ?',None),('unsigned u=get(s,i,B),v=get(y,i,b);',S),
 ('unsigned u=get(s,i,B),v=get(y,i,b)+borrow;',S),('if (q && k<*qw) set(q,k,take);',S),('unsigned d=get(s,i,B);',S),
 ('while (!logic(op,',None),('for (size_t i=0;i<width;++i) set(z,i,v=logic(',None),
 ('set(z,i,v=!s->zero && i>=s->amount',S),('set(z,i,v=s->zero ? 0u',S),('bool zero=a==1 && !get(x,0,a);','ZT')]
def edit(t):
    for old,how in (NEW if new else OLD):
        assert t.count(old)==1,(old,t.count(old))
        if how=='ZT': rep='steps+=a==1;'+old
        elif how: rep=how+old
        elif 'set(' in old and old.startswith('for'):
            i=old.index('set('); rep=old[:i]+'steps++,'+old[i:]
        elif old.startswith('while'): rep='while (steps++, '+old[len('while ('):]
        else: rep='steps++,'+old
        t=t.replace(old,rep)
    # an expression statement in a for without braces becomes one with a comma, so it stays one statement
    for nested in ('steps++;set(z,i,v=!s','steps++;set(z,i,v=s->zero'): t=t.replace(nested,nested.replace('++;','++,'))
    if not new: t=t.replace('steps++;sum+=','steps++,sum+=')
    g='return i<w ? (x->limbs'
    assert t.count(g)==1; t=t.replace(g,'if (i<w) see(x,i);\n    '+g)
    if PLANT=='fullscan': # one more sweep for each round of a division
        k='int rel=0;'; assert t.count(k)==1; t=t.replace(k,'int rel=0;for(size_t i=B;i--;)steps++;')
    if PLANT=='readmore': # one digit of x read for a shift whose result is 0
        k='s->zero ? 0u : get(x,i+s->amount,a)'; assert t.count(k)==1; t=t.replace(k,'s->zero ? get(x,0,a)&0u : get(x,i+s->amount,a)')
    return '#include <stddef.h>\nextern unsigned long long steps; void see(const void *,size_t);\n'+t
L=build(src,runtime,scratch+'/steps','gcc','O2',edit)
steps=C.c_ulonglong.in_dll(L.lib,'steps'); seen=(C.c_ulonglong*2).in_dll(L.lib,'seen'); who=(C.c_void_p*2).in_dll(L.lib,'who')
W=lambda v:max(1,v.bit_length())
def gamma(op,a,b):
    """The step part of the price: draft E4-b; and/or/xor also R+1 of the review 0389."""
    if op=='mul': return 2*(a*b+a+b)
    if op in('and','or','xor'): return (min if op=='and' else max)(a,b)+1
    if op=='shl': return b+1+a+2**b-1
    if op=='shr':
        if b>W(a): return 1
        return b+max(1,a-(2**(b-1) if b>1 else 0))
    if b>a: return 2*(a+4)
    B,K=b+1,a-b+1; return 2*B+2*K*(3*B+1)+2*b+3
def exact(op,x,y,a,b,z):
    if op=='divmod':
        if not y or a<b: return 0 # copied by whole words, not counted here
        return gamma(op,a,b)-3-2*(b+1)*(a-b+1-z[0].bit_count())
    if op=='shl': return b+(a==1)+W(z)
    if op=='shr': return 1 if b>W(a) else b+W(z)
    if op=='mul' and new: # the emission writes only the columns of the result
        c=W(z); return a*b+a+b+c+sum(1 for i in range(a) for j in range(b) if i+j<c)
    return gamma(op,a,b)
def ranges(op,x,y,a,b,z):
    """Digits read by both passes together, as the draft's table lists them. A digit read by the wrong pass alone is not seen."""
    full=lambda n:(1<<n)-1
    if op=='mul': return full(a),full(b)
    if op in('and','or','xor'):
        s=(min if op=='and' else max)(a,b); return full(min(a,s)),full(min(b,s))
    if op=='shl': return full(a) if x or a==1 else 0,full(b)
    if op=='shr':
        if b>W(a): return 0,0
        return (full(a)>>y<<y if y<a else 0),full(b)
    if not y or a<b: return None
    return full(a),full(b)
top=collections.defaultdict(float); n=collections.Counter(); wrong=collections.OrderedDict(); reads=collections.OrderedDict()
def test(op,x,y,cap=True):
    a,b=W(x),W(y); (X,k1),(Y,k2)=nat(x),nat(y)
    steps.value=0; seen[0]=seen[1]=0; who[0],who[1]=C.addressof(X),C.addressof(Y)
    z=L.call(op,X,Y); assert z==want(op,x,y)
    e,g,s=exact(op,x,y,a,b,z),gamma(op,a,b),steps.value; n[op]+=1
    top[op]=max(top[op],s/g)
    if s>g: wrong.setdefault((op,'above the price'),(x,y,s,g))
    if s!=e: wrong.setdefault((op,'not the exact count'),(x,y,s,e))
    r=ranges(op,x,y,a,b,z)
    if a<=64 and b<=64 and r and r!=(seen[0],seen[1]): reads.setdefault(op,(x,y,bin(seen[0]),bin(seen[1]),bin(r[0]),bin(r[1])))
for x in range(128):
    for y in range(128):
        for op in OPS:
            if op!='shl' or y<20: test(op,x,y)
rng=random.Random(4072)
for _ in range(1200):
    x,y=rng.getrandbits(rng.randint(1,300)),rng.getrandbits(rng.randint(1,300))
    for op in ('mul','divmod','and','or','xor'): test(op,x,y)
    for op in ('shl','shr'): test(op,x,rng.choice([y%400,W(x)-1,W(x)]))
for op in OPS: print(op,'calls',n[op],'most steps/price',round(top[op],4))
for k,v in wrong.items(): print('STEPS',*k,'x,y,counted,expected',*v)
for k,v in reads.items(): print('READS',k,'x,y,read 1,read 2,listed 1,listed 2',*v)
sys.exit(bool(wrong or reads))
