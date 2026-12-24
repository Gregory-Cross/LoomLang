"""Deterministic small-factor Proth family for a mathematics experiment."""
import json,sys,time
def witness(n):
 if n<3 or n%2==0:return None
 for a in range(2,min(n,257)):
  if pow(a,(n-1)//2,n)==n-1:return a
 return None
def check(n,k,e,a):
 return all(type(x)==int for x in (n,k,e,a)) and e>=1 and k>0 and k%2==1 and k<2**e and n==k*2**e+1 and 1<=a<n and pow(a,(n-1)//2,n)==n-1
def own(n):
 k=n-1;e=0
 if k<=0:return None
 while k%2==0:k//=2;e+=1
 if not(e>=1 and k<2**e):return None
 a=witness(n)
 if a is None:return None
 assert check(n,k,e,a)
 return {'n':n,'k':k,'e':e,'a':a}
def find(digits):
 e=(10**(digits-1)).bit_length()-10;t=time.monotonic();count=0
 for k in range(1,4096,2):
  n=k*2**e+1
  if len(str(n))!=digits:continue
  count+=1
  if pow(2,n-1,n)!=1:continue
  a=witness(n)
  if a is not None:
   assert check(n,k,e,a)
   return dict(digits=digits,n=n,k=k,e=e,a=a,attempts=count,find_seconds=round(time.monotonic()-t,6))
 return dict(digits=digits,not_found=True,attempts=count)
if __name__=='__main__':
 for d in map(int,sys.argv[1:] or ['50','100','200','300']):print(json.dumps(find(d)),flush=True)
