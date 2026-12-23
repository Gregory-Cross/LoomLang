"""Right calls against the Python answers: boxes and random values. usage: calls.py int|frac [plant-oracle]"""
from oracle import *
import random
from collections import Counter
from itertools import product
def main():
    random.seed(20261223); N=Counter(); bad=[]; plant=len(sys.argv)>2
    kind=sys.argv[1]; M=Machine(load("integer-F.json" if kind=="int" else "fraction-F.json"))
    def t(op,xs,why):
        e=right(op,xs)
        if plant and op=="div" and e[1]!=z(0) and unz(xs[0])<0 and unz(xs[1])!=0: a,b=unz(xs[0]),unz(xs[1]); q=int(Q(a,b)); e=(z(q),z(a-b*q))
        if plant and op=="q_harmfinal": e=ok((e.payload[0],e.payload[1]+(xs[0]==2)))
        v=M.run(cmd(op,xs))[0]; N[op,why]+=1; N[op,"answer "+show(e)[:6] if type(e) is Case and e.name=="qout" else "answer %s"%e if "check" in op else "answer"]+=1
        if v!=e or type(v) is not type(e): bad.append((op,[show(x) for x in xs],show(v),show(e)))
    big_=lambda:random.choice([1,-1])*random.getrandbits(random.choice([1,7,31,64,127,200]))
    if kind=="int":
        B=range(-9,10)
        for a in B: t("neg",[z(a)],"box"); t("size",[z(a)],"box")
        for n in range(20): t("fromnat",[n],"box")
        for a,b in product(B,B):
            for op in("add","sub","cmp","mul","div"): t(op,[z(a),z(b)],"box")
        for a,b,q,r in product(range(-5,6),range(-3,4),range(-5,6),range(-6,7)): t("check",list(map(z,(a,b,q,r))),"box")
        for _ in range(150):
            a,b=big_(),big_(); q,r=euclid(a,b)
            for op in("add","sub","cmp","mul","div"): t(op,[z(a),z(b)],"random")
            for c in((a,b,q,r),(a,b,q+1,r),(a,b,q+1,r-b),(a,b,-q,r),(b,a,q,r)): t("check",list(map(z,c)),"random")
    else:
        G=sorted({Q(n,d) for n in range(-4,5) for d in range(1,5)})
        for a in G:
            for op in("q_neg","q_inv"): t(op,[fr(a)],"box")
            for b in G:
                for op in("q_add","q_sub","q_mul","q_cmp","q_div"): t(op,[fr(a),fr(b)],"box")
                for op,c in(("q_checkadd",a+b),("q_checkmul",a*b)):
                    u,v=bez(c.numerator,c.denominator); n,d=c.numerator,c.denominator; xs=[fr(a),fr(b)]
                    t(op,xs+[fr(c),z(u),z(v)],"box true"); t(op,xs+[fr(c),z(u+d),z(v-n)],"box other certificate"); t(op,xs+[fr(c),z(u+1),z(v)],"box wrong certificate")
                    t(op,xs+[(z(2*n),2*d),z(u),z(v)],"box unreduced claim"); c2=c+1; u,v=bez(c2.numerator,c2.denominator); t(op,xs+[fr(c2),z(u),z(v)],"box false claim"); t(op,xs+[(z(-n),d),z(-u),z(bez(n,d)[1])],"box claim with other sign")
        for n in range(-12,13):
            t("q_fromint",[z(n)],"box")
            for d in range(1,13): t("q_read",[(z(n),d)],"box")
        for a,b in product(range(21),repeat=2): t("q_gcdpublic",[a,b],"box")
        for n in range(17): t("q_harmeach",[n],"box"); t("q_harmfinal",[n],"box")
        S=[Q(n,d) for n in(-1,0,1,2) for d in(1,2)]
        for _ in range(500): t("q_solve",[fr(random.choice(S)) for _ in range(6)],"random small")
        for _ in range(40):
            a,b=(Q(big_(),random.getrandbits(random.choice([3,31,64]))+1) for _ in "ab")
            for op in("q_add","q_sub","q_mul","q_cmp","q_div"): t(op,[fr(a),fr(b)],"random")
            t("q_neg",[fr(a)],"random"); t("q_inv",[fr(a)],"random"); g=random.getrandbits(40)+1; t("q_read",[(z(a.numerator*g),a.denominator*g)],"random"); t("q_gcdpublic",[g*random.getrandbits(9),g*random.getrandbits(50)],"random")
            for op,c in(("q_checkadd",a+b),("q_checkmul",a*b)):
                u,v=bez(c.numerator,c.denominator); t(op,[fr(a),fr(b),fr(c),z(u),z(v)],"random true"); t(op,[fr(a),fr(b),fr(c+Q(1,10**9)),z(u),z(v)],"random false")
    o={}
    for (op,why),k in N.items(): o.setdefault(op,[]).append(f"{why} {k}")
    for op in o: print(op+":","; ".join(o[op]))
    print("calls",sum(k for (o,w),k in N.items() if not w.startswith("answer")),"wrong",len(bad),bad[:3])
big(main)
