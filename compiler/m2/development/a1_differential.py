"""Offline development oracle. Input and output are bounded decimal pairs."""
from random import Random
from itertools import product
from pathlib import Path
import sys

SEED = 676
def pairs():
    s = {0}
    for k in range(97):
        s.update((2**k,2**k+1))
        if k:
            s.add(2**k-1)
    for w in range(1,98):
        s.update((2**(w-1),2**w-1))
    yield from product(sorted(s),repeat=2)
    rng=Random(SEED)
    def draw():
        width=rng.randint(1,512)
        return rng.randrange(1 << (width-1),1 << width)
    for _ in range(10000):
        yield draw(),draw()

def expected(x,y,add):
    a,b=max(1,x.bit_length()),max(1,y.bit_length())
    m=max(a,b)
    r=m+1 if add else a
    work=a+b+r+2*(m+1)+4*(2*(a+b+2)).bit_length()
    value=x+y if add else max(x-y,0)
    def bounds(w):
        return (0 if w==1 else 1<<(w-1)),(1<<w)-1
    l,u=bounds(a)
    v,t=bounds(b)
    lo,hi=(l+v,u+t) if add else (max(0,l-t),max(0,u-v))
    return max(1,value.bit_length()),value,work,r,max(1,lo.bit_length()),max(1,hi.bit_length()),int(not add and a<=b+1)

def verify(output):
    count=0
    with output.open("rb") as f:
        for x,y in pairs():
            for add in (True,False):
                row=tuple(map(int,f.readline(512).split()))
                want=expected(x,y,add)
                if row!=want:
                    raise ValueError((count,x,y,add,row,want))
                count+=1
        if f.read(1) or not count:
            raise ValueError("incorrect selection")
    return count

if __name__=="__main__":
    target=Path(sys.argv[2])
    if sys.argv[1]=="generate":
        with target.open("xb") as f:
            for x,y in pairs():
                f.write(f"{x} {y}\n".encode())
    elif sys.argv[1]=="verify":
        print(verify(target))
    else:
        raise ValueError("expected generate or verify")
