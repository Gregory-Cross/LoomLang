"""Frozen independent generator and page price oracle; no author evaluator."""
import random,json,hashlib
def bits(n):return max(1,n.bit_length())
def draw(r,w):return r.getrandbits(w-1)|(1<<(w-1))
def tariff(op,x,y):
 a,b=bits(x),bits(y)
 if op=='shl':
  if not x:return b+15,1,0
  R=a+(1<<b)-1;p=bits(2*(R+2));return a+b+R+4*p+b+R,bits(x<<y),x<<y
 p=bits(2*(a+b+2))
 if op=='mul':
  R=a+b;return a+b+R+R+8*p+a*b+2*R,bits(x*y),x*y
 if y==0:return a+b+4,3,(0,x)
 R=a+4
 if a<b:return a+b+R+8*p+R,R,(0,x)
 q,z=divmod(x,y);B=b+1;K=a-b+1
 return a+b+R+B+K+8*p+B+K*(B+1)+b+R,3+bits(q)+bits(z),(q,z)
def starts():
 r=random.Random(552)
 for i in range(20000):
  op=('shl','divmod','mul')[i%3]
  j=i//3;arm=('exact','short','ample')[j%3]
  if op=='shl':
   x=0 if j%4!=3 else draw(r,r.randrange(1,65))
   if not x:y=0 if j%11==0 else draw(r,r.randrange(1,513))
   else:y=0 if j%11==0 else r.randrange(0,128)
  else:
   x=0 if j%13==0 else draw(r,r.randrange(1,129))
   y=0 if j%11==0 else draw(r,r.randrange(1,129))
  W,C,result=tariff(op,x,y)
  boundary='exact'
  if arm=='short':
   if j%2:W-=1;boundary='W-1'
   else:C-=1;boundary='C-1'
  elif arm=='ample':W+=7;C+=5;boundary='ample'
  d={'batch':'dot552','start':str(i),'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':{'x':x,'y':y},'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':W+3,'C':C},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'r','sites':{'a':['local','d.p'],'b':['literal','y'],'r':['prim',op,['a','b']]}}}},'selection':['d','r',1]}
  yield i,op,boundary,'ordinary' if i%2==0 else 'linked-exact',d
if __name__=='__main__':
 h=hashlib.sha256();counts={}
 for i,op,arm,o,d in starts():
  b=(json.dumps(d,separators=(',',':'))+'\n').encode();h.update(b)
  k=(op,arm,'zero-left' if d['pool']['x']==0 else 'positive-left');counts[k]=counts.get(k,0)+1
 print('corpus SHA',h.hexdigest(),'starts',sum(counts.values()))
 print('counts',counts)
