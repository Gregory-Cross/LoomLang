import extension
from checker import *
from fixtures import info,extend,standard,hamming,replace,strong_evidence,independent,bitsvec
from pathlib import Path
P=Path(__file__).resolve().parent
def make(name,n,G):
 k,d,h,W,w,H=info(G,n);X=extend(G)
 x= (n,G,d,4,w,(X,strong_evidence(n+1,X,d+1,4)))
 return x
def audit(obj):
 try:
  n,G,d,mode,w,(X,ev)=obj;assert mode==4 and X==extend(G)
  k,d0,h,W,Wit,H=info(G,n);assert w[1] in W and W[sum(z<<i for i,z in enumerate(w[0]))]==w[1] and sum(w[1])==d>0
  k2,d2,h2,W2,w2,H2=info(X,n+1)
  assert d2==d+1 and independent((n+1,X,d+1,2,w2,ev))==2
  return 4
 except (AssertionError,ValueError,IndexError,TypeError,KeyError):return None
rows=[]
def add(k,x,expected):
 assert audit(x)==expected,(k,audit(x),expected)
 rows.append(dict(key=k,input=pack(x),expected=expected,cohort='extension',code=k))
for name in ('Golay23','Hamming7'):
 n,G=next((n,G) for x,n,G,k,d,q in standard() if x==name)
 add(name+'-extension',make(name,n,G),4)
add('dependent-extension',make('dependent',3,((1,1,1),(1,1,1),(0,0,0))),4)
x=rows[1];obj=unpack(x['input']);n,G,d,mode,w,(X,ev)=obj
bad=[]
bad.append(('parity-bit',replace(obj,5,(replace(X,0,replace(X[0],n,1-X[0][n])),ev))))
bad.append(('row-prefix',replace(obj,5,(replace(X,0,replace(X[0],0,1-X[0][0])),ev))))
bad.append(('missing-row',replace(obj,5,(X[:-1],ev))))
bad.append(('extra-row',replace(obj,5,(X+(X[0],),ev))))
bad.append(('row-order',replace(obj,5,(X[1:]+X[:1],ev))))
bad.append(('short-row',replace(obj,5,(replace(X,0,X[0][:-1]),ev))))
bad.append(('witness-bit',replace(obj,4,(w[0],replace(w[1],0,1-w[1][0])))))
bad.append(('syndrome',replace(obj,5,(X,replace(ev,3,replace(ev[3],0,replace(ev[3][0],1,1)))))))
k,d,h,W,wi,H=info(G,n);j=next(j for j,z in enumerate(W) if sum(z)==4);w4=(bitsvec(j,len(G)),W[j])
bad.append(('false-distance-four',(n,G,4,4,w4,(X,strong_evidence(n+1,X,5,1)))))
for k,x in bad:add('extension-bad-'+k,x,None)
(P/'EXTENSION-PANEL.json').write_bytes(encode(rows))
print('extension panel',len(rows))
