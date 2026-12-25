import json,sys,hashlib
from pathlib import Path
def bits(x):return max(1,x.bit_length())
def budget(P,W):
    k=len(W);ps=[P]+[q for w,q in W]
    m=sum(len(p) for p in ps);V=sum(len(e) for p in ps for c,e in p)
    N=max([len(e) for p in ps for c,e in p]+[0])
    top=lambda p:max([z for c,e in p for z in e]+[0])
    size=lambda p:sum(abs(c) for c,e in p)
    A=size(P);G=[size(q) for w,q in W];ww=[abs(w) for w,q in W]
    S=A+sum(w*g*g for w,g in zip(ww,G))
    K=max([1,S,A]+[g*g for g in G]+ww)
    h=1+max([(top(P)+1)//2]+[top(q) for w,q in W]+[0])
    t=2*h-1;sig=S.bit_length();I=t**N-1;E=sig*I
    b0=bits(max(4,2*h,sig,I,E,m,k,N,V,K));B=b0+2*E;p=bits(4*B+4);d=bits(E);U=2**d-1
    SH=3*b0+2*d+2*U+4*bits(2*(b0+U+2))
    F0=B*B+29*B+24*p+31;F1=B*B+53*B+36*p+74+2*SH
    F2=7*B*B+127*B+96*p+99;F3=30*B+16*p+71
    capW=(V+m)*F0+(m+k+1)*F1+(k+1)*F2+F3
    capC=(V+m)*(3*B+4)+(m+k+1)*(10*B+8)+(k+1)*(16*B+6)+5*B+4
    return dict(k=k,m=m,V=V,N=N,A=A,G=G,w=ww,S=S,K=K,h=h,t=t,sigma=sig,I=I,E=E,b0=b0,B=B,p=p,d=d,U=U,SH=SH,F0=F0,F1=F1,F2=F2,F3=F3,W=capW,C=capC)
s=Path(sys.argv[1]);o=s/'panel';o.mkdir();rows=[]
def write(P,W,label,expected):
    g=budget(P,W)
    # Healthy small mathematical samples, no launch if formula is beyond the ordinary shelf ceiling.
    assert max(g['W'],g['C'])<10_000_000
    name=f'{len(rows):02}-{label}'
    x=dict(data=dict(question=dict(polynomial=P),evidence=dict(squares=W)),grant=dict(W=g['W'],C=g['C']))
    p=o/(name+'.json');p.write_text(json.dumps(x,sort_keys=True)+'\n')
    rows.append(dict(name=name,expected=expected,offer_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),**g))
write([[1,[2]],[1,[0]]],[[1,[[1,[1]]]],[1,[[1,[0]]]]],'reader',1)
for j in range(1,15):
    a=1+j%3;b=j%5-2;c=1+j%3
    P=[[a*a,[2]],[2*a*b,[1]],[b*b+c,[0]]];W=[[1,[[a,[1]],[b,[0]]]],[c,[[1,[0]]]]]
    write(P,W,'one-variable',1)
for j in range(1,8):
    a=1+j%2;b=j%3-1;c=1
    P=[[a*a,[2,0]],[2*a*b,[1,1]],[b*b,[0,2]],[c,[0,0]]]
    W=[[1,[[a,[1,0]],[b,[0,1]]]],[c,[[1,[0,0]]]]]
    write(P,W,'two-variable',1)
for j in range(1,6):
    P=[[1,[2]],[j+1,[0]]];W=[[1,[[1,[1]]]],[j,[[1,[0]]]]]
    write(P,W,'inexact-identity',0)
for j in range(1,4):
    P=[[1,[2]],[-j,[0]]];W=[[1,[[1,[1]]] ],[-j,[[1,[0]]]]]
    write(P,W,'negative-weight',2)
assert len(rows)==30
(s/'delivery/PANEL-FREEZE.json').write_text(json.dumps(rows,indent=2)+'\n')
