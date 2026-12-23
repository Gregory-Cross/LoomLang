# Independent mathematical oracle, not an interpreter and no imports of generator.
import pathlib,json,math
D=pathlib.Path(__file__).parent
def check(name,row):
 if name=='gcd':
  a,b,g,u,v,s,t=row
  return g==math.gcd(a,b) and g>0 and a*(u-v)+b*(s-t)==g
 if name=='crt':
  m,n,r,s,x=row
  return m>0 and n>0 and 0<=r<m and 0<=s<n and x%m==r and x%n==s
 if name=='four':return row[0]==sum(i**2 for i in row[1:])
 if name=='partition':
  k,x,y,mask=row
  # independent digit scan, not using bitwise boolean operations
  return mask==2**k-1 and all((x//2**j)%2+(y//2**j)%2==1 for j in range(k)) and max(x,y)<2**k
 if name=='pell':
  d,a0,x,y,k=row
  if a0!=math.isqrt(d) or a0*a0==d:return False
  # Search y for small target; for D=61 use independent standard period-index theorem,
  # rational convergents formed by backwards recursion, not loop's p/q recurrence.
  if y<=10000:return y>0 and x>0 and x*x-d*y*y==1 and all(math.isqrt(d*j*j+1)**2!=d*j*j+1 for j in range(1,y))
  m,z,a=0,1,a0;terms=[a0];period=[]
  while True:
   m=z*a-m;z=(d-m*m)//z;a=(a0+m)//z;period.append(a)
   if a==2*a0:break
  count=len(period)*(1 if len(period)%2==0 else 2)
  terms=(terms+period*2)[:count]
  u,v=1,0
  for a in terms[::-1]:u,v=a*u+v,u
  return (x,y)==(u,v) and count-1<=k
if __name__=='__main__':
 for folder in sorted(p for p in D.iterdir() if p.is_dir()):
  for f in sorted(folder.glob('*-data.json')):
   print(folder.name,f.name,check(folder.name,json.loads(f.read_text())))
