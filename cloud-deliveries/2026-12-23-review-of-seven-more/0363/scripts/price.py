"""Printed price bound of PRICE-PROOF.md / EXTENSION-PROOF.md, rewritten from the text, block sizes recomputed from the JSON graphs; compared with every accepted input available."""
import json,collections
from math import comb
from lib import *
from spec import *
def bits(x):return max(1,x.bit_length())
def K(P):
    D=P['definitions'];rec={n for n in D if any(s[0]=='call' and s[1]==n for s in D[n]['sites'].values())}
    def b(n):return len(D[n]['sites'])+sum(b(s[1]) for s in D[n]['sites'].values() if s[0]=='call' and s[1] not in rec)
    return {n:b(n) for n in rec|{'check'}}
KP,KX=K(PR['p']),K(PR['x'])
assert KP==json.load(open(A+'/BLOCKS.json')) and KX==json.load(open(A+'/EXTENSION-BLOCKS.json')),(KP,KX)
print('block sizes recomputed: equal to BLOCKS.json and EXTENSION-BLOCKS.json; largest',max(KP.values()),max(KX.values()))
def mx(o):return bits(o) if type(o)==int else max(map(mx,o),default=1)
def bound(o,k=KP):
    n,G,d,mo,w,ev=o;m=len(G);r=S=N=0
    E=1+k['check']+(m+1)*k['matrixScan']+m*(n+1)*k['vecScan']
    if mo==3:E+=(m+1)*k['zeroRows']+m*(n+1)*k['weight']
    else:E+=(m+n+2)*k['vecScan']+(n+1)*k['wordScan']+n*(m+1)*k['colParity']
    if mo==0:N=2**m;E+=(m+1)*k['pow2']+(n+1)*(k['vecScan']+k['weight'])+(m+1)*k['blocks']+(N-1+m)*k['pairLoop']+(N-1)*(n+1)*k['plainWord']
    if mo==2:
        H,q,t=ev[:3];r=len(H);S=sum(comb(n,j) for j in range(t+1))
        E+=(r+1)*k['matrixScan']+r*(n+1)*k['vecScan']+(m+1)*k['orth']+m*(r+1)*k['orthRow']+m*r*(n+1)*k['dot']
        if q>1:E+=(m+1)*k['resRows']+m*(n+1)*k['residue']
        if q==4:E+=(m+1)*k['orth']+m*(m+1)*k['orthRow']+m*m*(n+1)*k['dot']
        E+=(S+1)*k['setScan']+S*(t+1)*k['subsetLoop']+S*(r+1)*k['syndrome']+S*r*(t+1)*k['subsetParity']+(S-1)*(t+1)*k['pivot']+(S+1)*(t+1)*k['sequence']+S*(t+1)*k['sameSuccessor']+(S+1)*k['sortScan']
    Bw=max(mx(o),bits(n+m+r+S+N+10),r+1)+2;U=5*Bw+4+4*bits(4*Bw+4);return E,E*U,E*(Bw+1)
def boundx(o):
    n,G,d,mo,w,(X,ev)=o;m=len(G);E0,W0,_=bound((n+1,X,d+1,2,((0,)*m,(0,)*(n+1)),ev));H,q,t=ev[:3];S=len(ev[3])
    E=E0+1000*(1+(m+1)+(m+1)*(n+2)+(n+1)*(m+1)+m*(n+2));Bw=max(max(mx(o),bits(n+1+m+len(H)+S+10),len(H)+1)+2,bits(n+m+10)+2);U=5*Bw+4+4*bits(4*Bw+4);return E,E*U,E*(Bw+1)
def low23(o):return 23*o[0]*len(o[1])
def parse(s):
    out=[[]]
    for z in s.replace('(',' ( ').replace(')',' ) ').split():
        if z=='(':out.append([])
        elif z==')':a=tuple(out.pop());out[-1].append(a)
        else:out[-1].append(int(z))
    return out[0][0]
for w,bd in(('p',bound),('x',boundx)):
    ob=[]
    for l in open(B+'/bank_%s.txt'%w):
        if l[0]!='-':ob.append(parse(l.split(' ',2)[2]))
    nb=len(ob)
    for f,ww in ((B+'/arch/PREDICTIONS.jsonl','p'),(B+'/arch/SCALE-NATIVE.jsonl','p'),(A+'/EXTENSION-PREDICTIONS.jsonl','x')):
        if ww==w:ob+=[frz(r['input']) for r in map(json.loads,open(f)) if r['expected'] is not None]
    # my own larger ones: k=n, dependent rows, r=0, long codes
    if w=='p':
        for M,n in (([1<<i for i in range(8)],8),([255]*8,8),([1]*6,1),([3,3,0,0,3],6),([(1<<40)-1],40)):ob.append(plain(M,n,mind(M)))
        for M,n,q,t in (([(1<<i)|(1<<9) for i in range(9)],10,2,0),([(1<<31)-1],31,1,2),([(1<<64)-1],64,4,0)):ob.append((n,tuple(vec(g,n) for g in M),mind(M) if t==0 else 5,2,wit(M,n,mind(M)),strong(dual(M,n),n,q,t)))
    n=0;worst=[0,0,0];lo=9.9
    for o,a in zip(ob,fast(ob,w)):
        if not a[0].startswith('code'):continue
        n+=1;b=bd(o);v=[a[3]/b[0],a[1]/b[1],a[2]/b[2]];worst=list(map(max,worst,v));assert max(v)<=1,(o,a,b)
        if o[0]*len(o[1]):lo=min(lo,a[1]/low23(o))
    print(w,'accepted inputs checked',n,'(bank %d)'%nb,'largest used share of the bound: events %.3f, W %.3f, C %.3f; none above 1'%tuple(worst),'; least W/(23mn) %.2f'%lo)
