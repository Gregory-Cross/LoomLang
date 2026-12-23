"""Proposed independent digit-row model; W counts reference bit transitions/reservations, not Python instructions."""
def width(a):return max(1,a.bit_length())
def S(z):return 1+width(z[1])
def zint(x):return ('P',x) if x>=0 else ('N',-x-1)
def valid(z):return type(z)==tuple and len(z)==2 and z[0] in ('P','N') and type(z[1])==int and z[1]>=0
def bits(a,L):return [(a>>i)&1 for i in range(L)]
def word(z,L):return [b ^ (z[0]=='N') for b in bits(z[1],L)]
def nat(bs):return sum(b<<i for i,b in enumerate(bs))
def row(bs):
 s=bs[-1];return ('N' if s else 'P',nat([b^s for b in bs]))
def plus(a,b,carry=0):
 out=[]
 for x,y in zip(a,b):
  v=x+y+carry;out.append(v&1);carry=v>>1
 return out
def complement(bs):return [1-b for b in bs]
def neg(bs):return plus(complement(bs),[0]*len(bs),1)
def mag(z,L):return neg(word(z,L)) if z[0]=='N' else word(z,L)
def cmp(a,b):
 r=0
 for x,y in zip(a,b):
  if x!=y:r=1 if x else -1
 return r
def multiply(a,b):
 L=len(a);result=[0]*L
 # L columns of schoolbook additions; fixed L slots per round
 for j,y in enumerate(b):
  result=plus(result,[a[i-j]*y if i>=j else 0 for i in range(L)])
 return result
def divide(a,b):
 L=len(a);q=[0]*L;r=[0]*L
 for i in range(L-1,-1,-1):
  r=[a[i]]+r[:-1];d=plus(r,complement(b),1)
  if cmp(r,b)>=0:r=d;q[i]=1
 return q,r
def evaluate(op,*operands,grant=None):
 unary=op in ('fromNat','toNat','neg')
 good=len(operands)==(1 if unary else 2) and ((type(operands[0])==int and operands[0]>=0) if op=='fromNat' else all(valid(z) for z in operands))
 if not good:
  return {'status':'KindRefusal' if grant is None or grant[0]>=1 else 'WorkCheck','W':1,'C':0,'reads':[],'names':[]}
 ws=[width(z) if op=='fromNat' else width(z[1]) for z in operands]
 I=sum(ws)+(0 if op=='fromNat' else len(ws))
 L=sum(ws)+4 if op in ('mul','divmod') else max(ws)+2
 algorithm=L*L+4*L if op=='mul' else 3*L*L+8*L if op=='divmod' else 2*L
 E=2 if op=='compare' else 2*L+8 if op=='divmod' else L+4
 W=1+I+algorithm+E
 if grant is not None and grant[0]<W:
  return {'status':'WorkCheck','W':W,'C':None,'debit':[0,0],'deficit':[W-grant[0],None],'reads':[],'names':[]}
 if op=='fromNat':v=('P',operands[0]);C=S(v);names=['integer']
 elif op=='toNat':
  if operands[0][0]=='N':v=('Undefined',);C=1;names=['case']
  else:n=operands[0][1];v=('Defined',n);C=width(n)+2;names=['natural','case']
 elif op=='neg':v=row(neg(word(operands[0],L)));C=S(v);names=['integer']
 elif op in ('add','sub'):
  a,b=[word(z,L) for z in operands];v=row(plus(a,b) if op=='add' else plus(a,complement(b),1));C=S(v);names=['integer']
 elif op=='compare':
  a,b=operands
  if a[0]!=b[0]:v=-1 if a[0]=='N' else 1
  else:v=cmp(bits(a[1],L),bits(b[1],L))*(-1 if a[0]=='N' else 1)
  C=1;names=['case']
 elif op=='mul':
  a,b=operands;x=multiply(mag(a,L),mag(b,L));v=row(neg(x) if a[0]!=b[0] else x);C=S(v);names=['integer']
 elif op=='divmod':
  a,b=operands
  if b==('P',0):v=('Undefined',);C=1;names=['case']
  else:
   bb=mag(b,L);q,r=divide(mag(a,L),bb)
   if a[0]=='N' and any(r):
    q=plus(q,[0]*L,1);r=plus(bb,complement(r),1)
   vq=row(neg(q) if a[0]!=b[0] else q);nr=nat(r)
   v=('Defined',vq,nr);C=S(vq)+width(nr)+5;names=['integer','natural','pair','case']
 reads=[[0,w] for w in ws]
 return {'status':'ConstructionCheck' if grant is not None and grant[1]<C else 'Commit','W':W,'C':C,'value':v,'parts':[1,I,algorithm,E],'reads':reads,'names':[] if grant is not None and grant[1]<C else names,'debit':[0,0] if grant is not None and grant[1]<C else [W,C]}
