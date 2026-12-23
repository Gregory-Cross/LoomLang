"""refusals.py ORIG NEW RUNTIME SCRATCH : what a caller is told, and what the split functions say to a wrong call. Ordinary calls only."""
import sys
from common import *
orig,new,runtime,scratch=sys.argv[1:5]
A=build(orig,runtime,scratch+'/ra','gcc','O2'); B=build(new,runtime,scratch+'/rb','gcc','O2')
name={0:'done',1:'size',2:'no room',3:'fault of the caller'}
for x,y in ((1,1<<62),(1,1<<64),(0,1<<62),(0,1<<64)):
    r=[]
    for L in (A,B):
        (X,k),(Y,j)=nat(x),nat(y); r.append(L.call('shl',X,Y))
    print(f'shl({x},2^{y.bit_length()-1}) delivered: {"false" if r[0] is None else r[0]}  patched: {name[B.why.value] if r[1] is None else r[1]}')
lib=B.lib; Z=C.c_size_t
class Shift(C.Structure): _fields_=[('width',Z),('amount',Z),('zero',C.c_bool)]
for f in ('n7_mul','n7_bits','n7_shl','n7_shr','n7_divmod','n7_short','n7_size_divmod','a1_reserve'): getattr(lib,f).restype=C.c_bool
r=C.byref; W=lambda v:max(1,v.bit_length())
def dest(w):
    z=Nat(); assert lib.a1_reserve(r(z),Z(w)); return z
bad=n=hidden=0
def expect(ok,right,what,z):
    global bad,n
    n+=1
    if ok!=right: bad+=1; print('WRONG',what,ok)
    for q in z: B.clear(r(q))
for x in list(range(9))+[2**31,2**32+9,2**64-1]:
    for y in list(range(9))+[33,2**32,2**40+1]:
        (X,k),(Y,j)=nat(x),nat(y); a,b=Z(W(x)),Z(W(y))
        for d in (-33,-1,0,1,32):
            c=W(x*y)+d
            if c>0: z=dest(c); expect(lib.n7_mul(r(z),Z(c),r(X),a,r(Y),b),d==0,('mul',x,y,d),[z])
            for i,v in enumerate((x&y,x|y,x^y)):
                c=W(v)+d
                if c>0: 
                    z=dest(c); ok=lib.n7_bits(i,r(z),Z(c),r(X),a,r(Y),b)
                    if d<0 and (i==0 and W(x)!=W(y) or i==2 and W(x)==W(y)) and (c==1 or v>>(c-1)&1): hidden+=ok; B.clear(r(z)) # said in nat7.c
                    else: expect(ok,d==0,('bits',i,x,y,d),[z])
            for f,v,t in ((lib.n7_shl,x<<y if y<99 else 0,x==0),(lib.n7_shr,0 if y>=W(x) else x>>y,y>=W(x))):
                if y>99: continue
                c=W(v)+d
                if c>0: z=dest(c); expect(f(r(z),r(Shift(c,y,t)),r(X),a),d==0,('shift',x,y,d),[z])
            if y and x>=0 and W(x)>=W(y):
                q,m=divmod(x,y)
                for e in (0,1,-1):
                    c1,c2=W(q)+d,W(m)+e
                    if c1>0 and c2>0:
                        z=[dest(c1),dest(c2),dest(W(y)+1)]
                        expect(lib.n7_divmod(r(z[0]),Z(c1),r(z[1]),Z(c2),r(z[2]),r(X),a,r(Y),b),d==0 and e==0,('divmod',x,y,d,e),z)
        if W(x)>=W(y) or not y:
            u,v,s=Z(),Z(),dest(W(y)+1); expect(lib.n7_size_divmod(r(u),r(v),r(s),r(X),a,r(Y),b),bool(y),('divisor 0',x,y),[s])
            z=[dest(1),dest(W(x))]; expect(lib.n7_short(r(z[0]),r(z[1]),r(X),a,b),W(x)<W(y),('short',x,y),z)
# a destination of the wrong count of words, with the right width told
X,k=nat(2**40); z=dest(70); expect(lib.n7_bits(1,r(z),Z(41),r(X),Z(41),r(X),Z(41)),False,'words',[z])
print('wrong calls and right ones',n,'not as expected',bad,'too small widths of and/xor that cannot be seen',hidden); sys.exit(bad>0)
