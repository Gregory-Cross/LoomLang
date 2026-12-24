"""Independent E3 quote sum for the bound Gcd program, with loop/price assertions."""
from math import gcd
def bits(x): return max(1,x.bit_length())
def p(a,b): return bits(2*(a+b+2))
def cmp(x,y):
    a,b=bits(x),bits(y)
    return a+b+4+4*p(a,b)+(2*a if a==b else 0),2
def sub(x,y):
    assert x>=y
    a,b=bits(x),bits(y)
    return a+b+a+4*p(a,b)+2*(max(a,b)+1),bits(x-y)
def exact(a,b):
    W,C=12,0
    while True:
        w,c=cmp(a,0); W+=w+2;C+=c
        if a==0:return b,W+1,C
        w,c=cmp(b,0); W+=w+2; C+=c
        if b==0:return a,W+1,C
        w,c=cmp(a,b); W+=w+2; C+=c
        if a==b:return a,W+1,C
        w,c=sub(max(a,b),min(a,b)); W+=w+4; C+=c
        if a<b:b-=a
        else:a-=b
def bound(a,b):
    n=a+b;m=bits(n);k=p(m,m)
    return 12+(n+1)*(17*m+16*k+25),(n+1)*(6+m)
if __name__=="__main__":
    for a,b in [(15,6),(0,0),(0,5),(5,0),(6,15),(1071,462)]:
        v,W,C=exact(a,b);print(a,b,"->",v,W,C,"upper",bound(a,b))
    assert exact(15,6)==(3,469,32)
    assert exact(0,0)==(0,39,2)
    assert exact(0,5)==(5,39,2)
    assert exact(5,0)==(5,65,4)
    for a in range(101):
        for b in range(101):
            z,w,c=exact(a,b);u,v=bound(a,b)
            assert z==gcd(a,b) and w<=u and c<=v
    print("10201 paper-model bounds and values agree")
