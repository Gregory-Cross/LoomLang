"""Frozen 5000 distinct drawn cases, four boundary starts each, seed 535."""
import random,json,hashlib
def bits(x):return max(1,x.bit_length())
def price(op,x,y):
 a,b=bits(x),bits(y);p=bits(2*(a+b+2))
 if op=='mul':
  R=a+b;T=R+8*p;g=a*b+2*R;c=bits(x*y)
 elif y==0:R,T,g,c=3,0,1,3
 elif a<b:R=a+4;T=8*p;g=R;c=R
 else:
  B=b+1;K=a-b+1;R=a+4;T=B+K+8*p;g=B+K*(B+1)+b+R;c=3+bits(x//y)+bits(x%y)
 return a+b+R+T+g,c
def document(op,x,y,arm,name,batch='gen535',work=None,construction=None):
 w,c=price(op,x,y)
 W=w+3-(arm in ('W-1','both-1'));C=c-(arm in ('C-1','both-1'))
 if work is not None:W=work+3
 if construction is not None:C=construction
 pool={'x':x}; label='x' if x==y else 'y'
 if label=='y':pool[label]=y
 return {'batch':batch,'start':name,'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':W,'C':C},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'n','sites':{'n':['prim',op,['a','b']],'a':['local','d.p'],'b':['literal',label]}}}},'selection':['d','n',1]}
def cases():
 rng=random.Random(535); seen=set()
 for i in range(5000):
  op=('mul','divmod')[i%2]
  retry=0
  while True:
   retry+=1
   a=rng.randrange(1,301);b=rng.randrange(1,301)
   x=(1<<(a-1))|rng.getrandbits(a-1);y=(1<<(b-1))|rng.getrandbits(b-1)
   if retry<=16 and i%17==0:x=0
   if retry<=16 and i%19==0:y=0
   if retry<=16 and i%23==0:y=x
   if (op,x,y) not in seen:
    seen.add((op,x,y));break
  yield i,op,x,y
def starts():
 for i,op,x,y in cases():
  for j,arm in enumerate(('exact','W-1','C-1','both-1')):
   name=f'{i}-{arm}';d=document(op,x,y,arm,name)
   yield 4*i+j,op,arm,('ordinary','linked-exact')[(i+j)%2],d
if __name__=='__main__':
 h=hashlib.sha256();cnt=0
 for *_,d in starts():
  h.update((json.dumps(d,separators=(',',':'))+'\n').encode());cnt+=1
 print(cnt,h.hexdigest())
