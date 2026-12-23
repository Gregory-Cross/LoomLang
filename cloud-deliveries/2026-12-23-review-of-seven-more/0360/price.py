"""Price claims of PRICE.md on the metered graph. usage: price.py AUTHOR_DIR"""
import sys,json,random,math,itertools
import graphrun as g;from graphrun import *;from oracle import *
A=sys.argv[1];doc=json.load(open(A+'/PROGRAM.json'));D=doc['program']['definitions'];S=sum(len(v['sites']) for v in D.values());J=len(D)
top=[0];raw=g.bits
def wb(x):
    b=raw(x);top[0]=max(top[0],b);return b
g.bits=wb;g.h=lambda v:wb(v) if type(v) is int else 1
def bound(B,Dg,r):
    H=2*B+2*Dg+Dg*math.ceil(math.log2(7*(Dg+1)))+20
    E=1000*(r+1)*(Dg+2)**4*(7**(Dg+1)+2**(Dg+1))*(H+3)*(S+1)**(J+2);return H,E
print('sites',S,'definitions',J)
R=random.Random(5);n=0;worst=0;T=[]
for i in range(400):
    B0=R.choice([1,2,8,40]);k=R.choice('fem');n1=R.randint(1,6 if k!='m' else 4);rp=lambda d:tuple(R.randint(-2**B0,2**B0) for _ in range(d))+(1,)
    f=rp(n1)
    if k=='f': a,b=rp(R.randint(1,3)),rp(R.randint(1,3));f=mul(a,b);c=('fac',a,b);r=0
    elif k=='e': p=R.choice([2,3,5,7]);f=tuple(p*c for c in f[:-1])+(1,);c=('eis',p,R.randint(0,1));r=0
    else: ps=R.sample([2,3,5,7],R.randint(1,2));c=('mod',[(p,factor_mod(p,tuple(x%p for x in f))) for p in ps]);r=len(ps)
    B=max(raw(abs(x)) for x in f+(sum(c[1:],()) if k=='f' else ()));Dg=len(f)-1;H,Eb=bound(B,Dg,r);top[0]=0
    v,W,C,E=metered(doc,cert(f,*c),cap=600000);n+=1;worst=max(worst,top[0]/H);assert top[0]<=H and E<=Eb and W<=30*(H+2)*E and C<=(H+2)*E,(f,c)
    T.append((math.log10(30*(H+2)*Eb/W)))
print('sample',n,'widest/H at most %.2f'%worst,'work bound is larger than the work by 10^%.0f to 10^%.0f'%(min(T),max(T)))
H,_=bound(1,1,0);top[0]=0;p=1<<999;v,W,C,E=metered(doc,cert((0,1),'eis',p,0));print('p=2^999 on x: H',H,'widest natural',top[0],'per-event limit',30*(H+2),'one comparison of p with 2 costs',1000+2+4+4*raw(2*1004),'result',show(v),W,C,E)
for b in(2,1024,4096,416392,416393): print('family',b,metered(doc,cert((0,1<<b-1,1),'fac',(0,1),(1<<b-1,1)))[1:])
prev=0
for b in range(2,3000):
    w=metered(doc,cert((0,1<<b-1,1),'fac',(0,1),(1<<b-1,1)))[1]
    assert w>=prev,b
    prev=w
print('family work never falls for b=2..2999')
g0=(1,0,-7,3,1);print('replacement example',{p:factor_mod(p,tuple(c%p for c in g0)) for p in(2,3,5,7)},'irreducible',irreducible(g0),'certificates of the program',best(g0))
f0=(1,0,5,3,1);print('page example',{p:factor_mod(p,tuple(c%p for c in f0)) for p in(2,3,5,7)},best(f0)[:2])
q=[f for f in itertools.product(range(-20,21),repeat=2) if irreducible(f+(1,)) and not best(f+(1,))];print('irreducible quadratics |c|<=20 without certificate',len(q),'of',sum(irreducible(f+(1,)) for f in itertools.product(range(-20,21),repeat=2)),sorted(q,key=lambda f:sum(map(abs,f)))[:4])
