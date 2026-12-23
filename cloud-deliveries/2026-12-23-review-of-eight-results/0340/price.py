"""Hand formula for the constructor on 1+1+...+1 (n parts), added up from EDITION.md E3-b and the program's sites,
against measured runs; then grants of exactly the price, one work less, one construction less, on the real evaluator."""
import sys
from own import *
from native_word import word
co=load('CONSTRUCTOR.json');ck=load('CHECKER.json')
b=bl
def T(x,y):return 4*b(2*(b(x)+b(y)+2))
class P(tuple):
    def __add__(s,o): o=P((o,0)) if isn(o) else o;return P((s[0]+o[0],s[1]+o[1]))
    __radd__=__add__
    def __mul__(s,k): return P((s[0]*k,s[1]*k))
def add(x,y): m=max(b(x),b(y));return P((b(x)+b(y)+3*(m+1)+T(x,y),b(x+y)))
def cmp(x,y): return P((b(x)+b(y)+4+T(x,y)+(2*b(x) if b(x)==b(y) else 0),2))
def tup(*h): return P((sum(h)+len(h)+1,len(h)+1))
def ln(j): return P((1+b(j),b(j)))
def get(i): return P((2+b(i),0))
def ones(n):
    g=2+get(0);g1=2+get(1)                              # read tuple, read index, get
    t=1+(6+ln(n))+g1                                # entry; build(parts,0,length parts,e,0); let l
    t+=g+1+(2+add(0,1))+1                               # emit(get b 0, l, l+1)
    c11=2+cmp(1,1)
    pcmp=g+g+g1+g1+c11+c11
    for i in range(n):
        t+=2+cmp(i,n)+(2+get(i))+3+(c11+1)+(8+add(i,1)+add(0,0))            # build step
        t+=c11+3+tup(1,1,1)+2                                               # part(1): point, insert
        t+=(2+ln(0)+cmp(0,0)+2+tup(1,1)) if i==0 else (2+ln(2)+cmp(2,0)+g+g1+3+pcmp+2+tup(1,1))  # insert
        r=i+1
        t+=2+ln(2)+cmp(2,0)+g+g1+(2+get(2))+1+cmp(0,1)+1+(5+add(r,1))+tup(b(r),1)            # emit step
    return t+2+cmp(n,n)+2+tup(1,1)+(2+ln(0)+cmp(0,0)+1)                      # ends of build and emit
bad=0
for n in list(range(1,65))+[100,127,128,129,1024,18159]:
    m=run(co,(1,)*n);f=tuple(ones(n))
    if f!=m[2:4]: bad+=1;print('formula differs',n,f,m[2:4])
print('hand formula, constructor on ones: n=1',tuple(ones(1)),' n=14',tuple(ones(14)),' n=18159',tuple(ones(18159)),' n=18160 work',ones(18160)[0],' differences',bad)
cs=[(co,p) for p in((1,),(2,),(1,2,3),(3,5),(7,),(2,2,1))]+[(ck,(p,word(p))) for p in((1,),(1,2,3),(3,5),(7,),(2,2,1))]+[(ck,((1,2),(1,3,2))),(ck,((3,),(1,2,3))),(ck,5)]
print('program','input','W','C','exact grant','W-1','C-1',sep='\t')
for pr,v in cs:
    r=native(pr,v);w,c=r[2:4]
    a=native(pr,v,w,c);x=native(pr,v,w-1,c);y=native(pr,v,w,c-1) if c else ('no C',)*2
    lx=native(pr,v,w,c,'linked-exact')
    ok=a[:4]==r[:4]==lx[:4] and x[:2]==('stop','work') and (c==0 or y[:2]==('stop','construction')); bad+=not ok
    assert run(pr,v,w-1,c)[:2]==('stop','work')
    print('constructor' if pr is co else 'checker',text(v),w,c,a[1],x[0]+' '+x[1],str(y[0])+' '+str(y[1]),'ok' if ok else 'BAD',sep='\t')
print('bad',bad)
