"""Fixed 10,000 starts: independent deterministic arithmetic boundary generator."""
import json,random
r=random.Random(521)
ops=['mul','divmod','shl','shr','and','or','xor','add','sub','compare']
widths=[0,1,2,3,4,7,8,15,16,31,32,63,64,65,127,128,129,255,256]
def bits(x):return max(1,x.bit_length())
def price(op,x,y):
 a,b=bits(x),bits(y); m=max(a,b);p=bits(2*(a+b+2))
 if op=='mul':R=a+b;T=8*p;g=2*(a*b+R);c=bits(x*y)
 elif op=='divmod':
  if y==0:R,T,g,c=3,0,1,3
  elif a<b:R=a+4;T=8*p;g=R;c=R
  else:
   K=a-b+1;F=b+1;R=a+4;T=F+8*p;g=2*F+2*K*(3*F+1)+2*b+3;c=3+bits(x//y)+bits(x%y)
 elif op=='shl':R=a+(1<<b)-1;T=4*bits(2*(R+2));g=b+1+R;c=bits(x<<y)
 elif op=='shr':
  far=b>bits(a);R=1 if far else max(1,a-(0 if b==1 else 1<<(b-1)));T=4*bits(2*(a+2));g=1 if far else b+R;c=bits(x>>y)
 elif op in ['and','or','xor']:
  R=min(a,b) if op=='and' else m;T=4*p;g=R+1;c=bits({'and':x&y,'or':x|y,'xor':x^y}[op])
 elif op=='add':R=m+1;T=4*p;g=2*(m+1);c=bits(x+y)
 elif op=='sub':R=a;T=4*p;g=2*(m+1);c=bits(max(x-y,0))
 else:R=3;T=4*p;g=1+(2*m if a==b else 0);c=2
 return a+b+R+T+g,c
def starts():
 for i in range(10000):
  op=ops[i%10];a=widths[(i//10)%len(widths)];b=r.choice(widths)
  def val(a):
   if a==0:return 0
   return max(0,(1<<a)+r.choice([-1,0,1]))
  x=val(a);y=val(b)
  if op in ('shl','shr'):y=r.choice([0,1,2,3,7,8,15,16,31,32,63,64,127,128,255,256,257])
  elif i%13==0:y=x
  elif i%17==0:y=0
  W,C=price(op,x,y);W+=3
  arm=(i//10)%8
  if arm==1:W=max(0,W-1)
  elif arm==2:C=max(0,C-1)
  elif arm==3:W=max(0,W-1);C=max(0,C-1)
  elif arm==4:W=0
  elif arm==5:C=0
  elif arm in (6,7):W+=2;C+=2
  pool={'x':x}; label='x' if x==y else 'y'
  if label=='y':pool[label]=y
  d={'batch':'gen521','start':str(i),'context':{'admission':'A','admission_map':'M','build':'B','descriptors':{'canonical':'K0','hash':'H0','profile':'a4-pair'},'export':'b','program':'P','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'h':'x'},'offered':['h'],'builtin_pool':[],'grant':{'W':W,'C':C},'declarations':[],'program':{'entry':'d','definitions':{'d':{'parameters':['p'],'root':'n','sites':{'n':['prim',op,['a','b']],'a':['local','d.p'],'b':['literal',label]}}}},'selection':['d','n',1]}
  if arm in (6,7):
   sites=["entry","a","b","n"]
   site=sites[(i//80)%4]
   d["context"]["schedule"]={"selection":["d",site,1],"after":["before-quote","hold","commit"][(i//320)%3],"cause":"generated"}
  yield d
if __name__=='__main__':
 import hashlib
 h=hashlib.sha256()
 for d in starts():h.update((json.dumps(d,separators=(',',':'))+'\n').encode())
 print(h.hexdigest(),10000)
