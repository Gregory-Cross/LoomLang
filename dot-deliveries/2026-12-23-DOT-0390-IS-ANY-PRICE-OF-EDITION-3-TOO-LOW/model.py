"""Independent E3 reference schedule worksheet (not an evaluator)."""
def bits(n):return max(1,n.bit_length())
def widthset(op,a,b):
 m=max(a,b)
 if op=='add':return {a+1} if a==b and a>=2 else {m,m+1}
 if a<b:return {1}
 if a==b:return set(range(1,max(1,a-1)+1))
 if a==b+1:return set(range(1,a+1))
 return {a-1,a}
def arithmetic(op,x,y):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2));R=m+1 if op=='add' else a;T=4*p;gamma=2*(m+1)
 def scan(emit=False,width=0,negative=False):
  state=0;c=1;v=0;steps=0;reads=0
  # fixed m+1 range including sentinel. Read actual bits only.
  for i in range(m+1):
   l=(x>>i)&1 if i<a else 0;r=(y>>i)&1 if i<b else 0;reads+=int(i<a)+int(i<b);steps+=1
   if op=='add':
    z=l+r+state;digit=z&1;state=z>>1
   else:
    z=l-r-state;digit=z&1;state=int(z<0)
   if digit:c=i+1
   if emit and i<width and digit and not negative:v|=1<<i
  negative=bool(state) if op=='sub' else False
  return (1 if negative else c),negative,v,steps,reads
 c,negative,_,g1,r1=scan();c2,neg2,v,g2,r2=scan(True,c,negative);assert c==c2 and negative==neg2
 # for negative, output zero at slot0 as part of replay, never form intermediate negative.
 assert v==(x+y if op=='add' else max(0,x-y)) and c==bits(v) and c<=R and c in widthset(op,a,b)
 assert g1+g2==gamma
 # Four p-bit scalar fields: cursor, exact c, carry/borrow state, temporary current result bit/state.
 assert bits(m+1)<=p and bits(c)<=p
 return dict(row=op+'.natural',W=a+b+R+T+gamma,C=c,actions=g1+g2,alpha=a+b,R=R,T=T,gamma=gamma,reserve=a+b+R+T+g1+g2,value=v,size_actions=g1,emission_actions=g2,reads=r1+r2)
def compare(x,y):
 a,b=bits(x),bits(y);m=max(a,b);p=bits(2*(a+b+2));k=0
 if a!=b:v=0 if a<b else 2
 else:
  v=1
  for i in range(m-1,-1,-1):
   k+=1;l=(x>>i)&1;r=(y>>i)&1
   if l!=r:v=0 if l<r else 2;break
 # one header classification and formation two slot actions covered by R=3.
 assert v==(0 if x<y else 2 if x>y else 1)
 gamma=1+2*m if a==b else 1;alpha=a+b;R=3;T=4*p
 # conservative comparable reserve retains argument policy and R/T, exact grouped max or actual k.
 return dict(row='compare.same-width' if a==b else 'compare.different-width',W=alpha+R+T+gamma,C=2,actions=1+k+2,reserve=alpha+R+T+(1+k),value=v,raw_reads=2*k,columns=k)
def get(j,i):
 a=bits(i);W=2+a;scan=0;ret=None
 if j==0 or a>bits(j):pass
 else:
  v=0;cmp=0
  # metadata arity's normalized width known. Compare aligned bits, collect index by direct bit placements.
  if a<bits(j):cmp=-1
  for b in range(a-1,-1,-1):
   digit=(i>>b)&1;v|=digit<<b;scan+=1
   if a==bits(j) and cmp==0:
    z=(j>>b)&1
    if digit!=z:cmp=-1 if digit<z else 1
  if cmp<0:ret=v
 assert ret==(i if i<j else None)
 # position decision + select existing field or none (one each) plus at most width bit actions.
 return dict(row='get.inside' if ret is not None else 'get.outside',W=W,C=0,actions=2+scan,reserve=2+scan,value=ret,scanned=scan)
def length(j):
 v=0;k=bits(j)
 for i in range(k):v|=((j>>i)&1)<<i
 assert v==j
 return dict(row='length.tuple',W=1+k,C=k,actions=1+k,reserve=1+k,value=v)
def tuple_row(hs):
 j=len(hs);s=sum(hs)
 # one contribution acquisition action each and j slots + header; no second duplicate emission fee.
 return dict(row='tuple.form',W=s+j+1,C=j+1,actions=2*j+1,reserve=2*j+1)
def case_row(h):
 return dict(row='case.form',W=h+2,C=2,actions=3,reserve=3)
def wrong(op,h1,h2=None):
 W=h1+1 if h2 is None else h1+h2+1
 # kinds determined by headers at quote; one retain none action; no digit reads.
 return dict(row=op+'.wrong-kind',W=W,C=0,actions=1,reserve=1)
def unit(row):
 return dict(row=row,W=1,C=0,actions=1,reserve=1)
