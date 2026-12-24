"""The same questions put to the program of 0657: its form, and a best value as its two runs."""
from questions import *
from fractions import Fraction as F
from math import lcm
D7=json.load(open(S+'/in/0657/checker.json'))
def conv(v):
    n,A,RR,ev=v; rel=tuple(x[2] for x in RR)
    zz=lambda x:R.tag('signed',x[2],x[3])
    M=tuple(tuple(map(zz,r)) for r in A)
    if ev[2]==0: return [((n,M,1,rel,1,tuple(map(zz,ev[3][0])),ev[3][1]),1)]
    if ev[2]==1: return [((n,M,1,rel,2,tuple(map(zz,ev[3])),1),2)]
    g,k,y,w,d=ev[3]; neg=lambda x:R.tag('signed',1-x[2] if x[3] else 0,x[3])
    # one run says that the point solves and reaches (the goal as an equation), one that nothing is better
    return [((n,M+(g,),1,rel+(2,),1,w,d),1),((n,M+(tuple(map(neg,g)),),1,rel+(1,),2,y+(R.tag('signed',0,k),),1),2)]
if __name__=='__main__':
    bad=0; tot=[0,0];my=[0,0]
    for good,items in ((1,[(t,d) for t,d,_ in Q]),(0,W)):
        for t,d in items:
            v,_=R.adapt('inequalities',d); rs=[(raw(x,prog=D7),want) for x,want in conv(v)]
            yes=all(r[0]==want for r,want in rs); price=[sum(r[1][i] for r,_ in rs) for i in(0,1)]
            m=mine(d)[1]; ok=yes==bool(good); bad+=not ok
            if good: tot=[tot[i]+price[i] for i in(0,1)]; my=[my[i]+m[i] for i in (0,1)]
            print('ok   ' if ok else 'WRONG','' if good else 'refused:',t,price,'mine',m)
    print(len(Q)+len(W),'questions to 0657,',bad,'wrong; together',tot,'against',my,'here')
