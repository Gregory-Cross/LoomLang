"""answers.py SRC RUNTIME SCRATCH PART/OF : all seven operations against Python's integers. PLANT=name in the environment plants a fault."""
import os,random,sys,collections
from common import *
src,runtime,scratch,part=sys.argv[1:5]; part,of=map(int,part.split('/'))
BUILDS=[(c,o) for c in ('gcc','clang') for o in ('O0','O1','O2','O3')]
PLANTS={ # each must occur exactly once; made in a copy, all in ordinary arithmetic
 'carry':('carry=sum>>1','carry=(sum>>1)&3u'),'ge':('take=rel>=0','take=rel>0'),'borrow':('borrow=u<v','borrow=u<v && u==0 && v<2'),
 'qwidth':('if(k+1>qwidth)qwidth=k+1','if(k>qwidth)qwidth=k'),'qwidth2':('if (k+1>qwidth) qwidth=k+1','if (k>qwidth) qwidth=k'),
 'amount':('v=2*v+d','v=2*v+(b>8?0:d)'),}
edit=None
if os.environ.get('PLANT'):
    old,new=PLANTS[os.environ['PLANT']]
    def edit(t):
        assert t.count(old)==1,(old,t.count(old)); return t.replace(old,new)
B=1<<32
edge=sorted({v for w in (1,2,3,8,31,32,33,63,64,65,95,96,97,128,160,161) for v in (0,1,2,3,(1<<w)-1,1<<w,(1<<w)+1,(1<<w)-2 if w>1 else 0)})
def hard(rng):
    """Division where an estimate from the top words is too large: top half of the divisor small above, large below, quotient words at the ends."""
    n=rng.randint(2,5); top=rng.choice([B//2,B//2+1,B-1,rng.randrange(B//2,B)]); second=rng.choice([B-1,B-2,0,1,rng.randrange(B)])
    d=top<<32|second
    for _ in range(n-2): d=d<<32|rng.choice([0,B-1,rng.randrange(B)])
    q=0
    for _ in range(rng.randint(1,3)): q=q<<32|rng.choice([B-1,B-2,1,0,rng.randrange(B)])
    r=rng.choice([0,d-1,d-2,rng.randrange(d)])
    return (d*q+r)>>(s:=rng.choice([0,0,1,7,31])),max(1,d>>s)
def pairs():
    for x in range(48):
        for y in range(48): yield x,y
    for x in edge:
        for y in edge: yield x,y
    yield 0x7fffffff_80000000_00000000_00000000,0x80000000_00000000_00000001 # classical add-back
    yield 0x7fffffff_80000000_00000000,0x80000000_00000001
    rng=random.Random(4070)
    for _ in range(3000): yield hard(rng)
    for _ in range(6000): yield rng.getrandbits(rng.randint(1,140)),rng.getrandbits(rng.randint(1,140))
    for _ in range(150): # very unequal
        l,s=rng.getrandbits(rng.randint(1500,2500)),rng.getrandbits(rng.randint(1,40)); yield l,s; yield s,l
    for _ in range(100):
        w=rng.randint(1,900); x=rng.getrandbits(w)|1<<w; yield x,x; yield x,x^1; yield x,x+1; yield x*(x+1),x
def amounts():
    rng=random.Random(4071)
    xs=[0,1,2,3,B-1,B,B+1,(1<<96)-1,1<<95]+[rng.getrandbits(rng.randint(1,300)) for _ in range(120)]
    for x in xs:
        a=max(1,x.bit_length())
        for y in {0,1,2,31,32,33,63,64,65,96,128,a-1,a,a+1,2*a,4095,4096}: yield x,y
FAR=[(x,y) for x in (0,1,5,B,(1<<200)-1) for y in ((1<<64)-1,1<<64,(1<<64)+1,1<<70,(1<<128)+3,1<<2000)]
def main():
    kinds=collections.Counter()
    for k,(cc,o) in enumerate(BUILDS):
        if k%of!=part: continue
        L=build(src,runtime,f'{scratch}/b-{cc}-{o}',cc,o,edit)
        def test(op,x,y,refuse=False,same=False):
            (X,kx),(Y,ky)=nat(x),nat(y)
            if same: Y,ky=X,kx
            got=L.call(op,X,Y); exp=None if refuse else want(op,x,y)
            if got!=exp: print('WRONG',cc,o,op,hex(x),hex(y),got,exp); sys.exit(1)
            assert value(X)==x and value(Y)==y,'operand changed'
            kinds[op,'refused' if refuse else 'zero' if exp in (0,(0,0)) else 'equal operands' if x==y else 'other']+=1
        for x,y in pairs():
            for op in ('mul','divmod','and','or','xor'):
                if op=='mul' and x.bit_length()*y.bit_length()>250000: continue
                test(op,x,y)
                if x==y: test(op,x,x,same=True)
        for x,y in amounts(): test('shl',x,y); test('shr',x,y)
        for x,y in FAR:
            test('shr',x,y)
            if y>=1<<64: test('shl',x,y,refuse=x!=0 or (L.why is not None))
        print('ok',cc,o,flush=True)
    for k in sorted(kinds): print(*k,kinds[k])
main()
