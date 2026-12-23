"""The product along the smaller factor: value, symmetry of the price, and the author's price claims. usage: ladder.py [plant]"""
from oracle import *
import random, copy
from collections import Counter
from itertools import product
def main():
    I,O,U=(load("integer-%s.json"%x) for x in "FOU"); F=load("fraction-F.json"); plant=sys.argv[1:]
    print("nmul and ladder the same graph in both libraries:",all(I["program"]["definitions"][k]==F["program"]["definitions"][k] for k in("nmul","ladder")))
    if plant==["strict"]: # ladder: the equal case treated as if step were larger than the rest
        d=I["program"]["definitions"]["ladder"]["sites"]; d["s17"][3][1][1]=d["s17"][3][2][1]
    if plant==["noswap"]: I["program"]["definitions"]["nmul"]=O["program"]["definitions"]["nmul"]
    N=Machine(I,"nmul"); old=Machine(O,"nmul"); L=Machine(I,"ladder"); M=Machine(I); random.seed(7)
    bad=0; n=0
    for a in range(0,41):
        for s in range(1,42):
            for w in(0,1,3,7):
                n+=1; bad+=L.run(a,s,w)[0]!=(w*(a//s),a%s)
    print("ladder box n<=40, 1<=s<=41, w in 0,1,3,7:",n,"wrong",bad)
    s0=Machine(I,"ladder",cap=5000)
    try: print("ladder with s=0:",s0.run(3,0,1))
    except Stop as e: print("ladder with s=0 does not end; my bound of 5000 events:",e)
    bad=n=0; asym=Counter(); sizes=[1,2,8,31,64,200,600]
    pairs=list(product(range(0,97),repeat=2))+[(random.getrandbits(random.choice(sizes)),random.getrandbits(random.choice(sizes))) for _ in range(300)]+[(2**i+e,2**j+f) for i in(0,1,5,40) for j in(1,6,127) for e in(-1,0,1) for f in(-1,0,1)]
    for a,b in pairs:
        x,y=N.run(a,b),N.run(b,a); n+=1; bad+=x[0]!=a*b or y[0]!=a*b
        if x[1:]!=y[1:]: asym["one factor zero" if a*b==0 else "both positive",(x[1]>y[1])==(a>b)]+=1
    print("nmul pairs",n,"wrong",bad,"price differs between the orders:",{str(k):v for k,v in asym.items()})
    print("  nmul(9,0)-nmul(0,9) =",tuple(p-q for p,q in zip(N.run(9,0)[1:],N.run(0,9)[1:])),"(work, construction, events)")
    bad=n=0; asym=Counter(); sg=lambda x:"-" if x<0 else "0" if x==0 else "+"
    P=list(product(range(-14,15),repeat=2))+[(random.choice([-1,1])*random.getrandbits(random.choice(sizes)),random.choice([-1,1])*random.getrandbits(random.choice(sizes))) for _ in range(300)]
    for a,b in P:
        x,y=(M.run(cmd("mul",[z(p),z(q)])) for p,q in((a,b),(b,a))); n+=1; bad+=not(x[0]==y[0]==z(a*b))
        if x[1:]!=y[1:]: asym[sg(a)+sg(b)]+=1
    print("signed mul pairs",n,"wrong",bad,"price differs between the orders, by signs:",dict(asym))
    if plant: return
    t={}
    for v in "OUEF":
        m=Machine(load("integer-%s.json"%v)); t[v]=[m.run(cmd("mul",[z(a),z(b)]))[1:3] for a,b in((3,2**127),(2**127,3),(7,8))]
    print("3*2^127, 2^127*3, 7*8:",t)
    print("reference, F:",[reference(I,cmd("mul",[z(a),z(b)])) [1:4] for a,b in((3,2**127),(2**127,3))])
    c=Counter(); first=[]; tot=[0]*4
    for b in range(2,129):
        for a in range(1,b):
            o,q=old.run(a,b),N.run(a,b); assert o[0]==q[0]==a*b; dw,dc=q[1]-o[1],q[2]-o[2]; c["pairs"]+=1
            c["not better on both" if not(dw<0 and dc<0) else "better on both"]+=1
            c["work "+("less" if dw<0 else "equal" if dw==0 else "more")]+=1; c["construction "+("less" if dc<0 else "equal" if dc==0 else "more")]+=1
            if dw>=0 and dc>=0: c["better on neither"]+=1
            if a*2<=b: c["2a<=b"]+=1; c["2a<=b, not better on both"]+=not(dw<0 and dc<0); c["2a<=b, work not less"]+=dw>=0
            if a*4<=b: c["4a<=b"]+=1; c["4a<=b, not better on both"]+=not(dw<0 and dc<0); c["4a<=b, work not less"]+=dw>=0
            tot=[p+q for p,q in zip(tot,(o[1],o[2],q[1],q[2]))]
            if not(dw<0 and dc<0) and len(first)<2: first.append(((a,b),(o[1]-1,o[2]),(q[1]-1,q[2])))
    print("1<=a<b<=128:",dict(c),"first",first,"sums old W,C, new W,C",tot)
    c=Counter()
    for a in range(1,129):
        for b in range(1,a+1): o,q=old.run(a,b),N.run(a,b); c[q[1]-o[1]==2+kcompare(bits(a),bits(b)) and q[2]-o[2]==2]+=1
    print("a>=b: exactly one comparison dearer:",dict(c))
    for k in(3,4,5,128):
        a,b=3,2**(k-1); o,q=old.run(a,b),N.run(a,b); fo,ff=Machine(O).run(cmd("mul",[z(a),z(b)])),M.run(cmd("mul",[z(a),z(b)])); print("width",k,"body change",(q[1]-o[1],q[2]-o[2]),"public",fo[1:3],"->",ff[1:3])
big(main)
