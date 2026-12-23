"""Every partition of n<=14 on my interpreter: constructor word = block map = accepted; per-n price range
against the author's PRICE-PANEL.tsv (arg 1); every ordering of the parts for n<=7."""
import sys,itertools
from own import *
from native_word import word
co=load('CONSTRUCTOR.json');ck=load('CHECKER.json');out=[];ev=[0,0];sh=0
def flat(x):
    r=()
    while x: r+=(x[0],);x=x[1]
    return r
for n in range(1,15):
    A=[];B_=[]
    for p in partitions(n):
        w=word(p);assert judge((p,w));q=p[::-1]
        r=run(co,q);assert flat(r[1])==w;A.append(r[2:]);s=run(ck,(q,w));assert s[1]==YES;B_.append(s[2:]);ev[0]+=r[4];ev[1]+=s[4]
        if n<8:
            for z in set(itertools.permutations(p)): assert flat(run(co,z)[1])==w and run(ck,(z,w))[1]==YES;sh+=1
    out.append([n,len(A)]+[f(x[i] for x in X) for X in(A,B_) for i in(0,1) for f in(min,max)])
T=[list(map(int,l.split('\t')))[:10] for l in open(sys.argv[1]).read().splitlines()[1:]]
print('partitions',sum(x[1] for x in out),'orderings n<=7',sh,'table equal',T==out,'events',ev)
