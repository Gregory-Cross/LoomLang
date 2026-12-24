"""Pre-frozen shelf inputs and 200 deliberately invalid certificates."""
import pathlib,json,sys,copy,math
q=pathlib.Path(sys.argv[1]);out=q/'delivery/CASES.json'
grant={'W':10_000_000,'C':10_000_000}
def obj(data):return dict(data=data,grant=grant.copy())
def factor(n):
 ans=[];q=2
 while q*q<=n:
  k=0
  while n%q==0:n//=q;k+=1
  if k:ans.append((q,k))
  q+=1
 if n>1:ans.append((n,1))
 return ans
def proof(n):
 if n==2:return {'leaf':True}
 f=factor(n-1)
 g=next(g for g in range(2,n) if pow(g,n-1,n)==1 and all(pow(g,(n-1)//p,n)!=1 for p,k in f))
 return {'g':g,'factors':[dict(q=p,k=k,t=(n-1)//p,proof=proof(p)) for p,k in f]}
def prime(n):return obj(dict(question=dict(n=n,claim='prime'),evidence=dict(proof=proof(n))))
def pell(d):
 a0=math.isqrt(d);m=0;q=1;a=a0;period=[]
 while True:
  m=q*a-m;q=(d-m*m)//q;a=(a0+m)//q;period.append([m,q,a])
  if a==2*a0:break
 p0,p1=0,1;q0,q1=1,0
 for a in [a0,*[x[2] for x in period[:-1]]]:p0,p1=p1,a*p1+p0;q0,q1=q1,a*q1+q0
 x,y=(p1,q1) if len(period)%2==0 else (2*p1*p1+1,2*p1*q1)
 assert x*x-d*y*y==1
 return obj(dict(question=dict(d=d,claim='plus',x=x,y=y),evidence=dict(a0=a0,period=period)))
def walk(n,w):
 p=[0]
 for x in w:p.append(p[-1]+x)
 return obj(dict(question=dict(n=n,s=1,t=n,edges=[[i+1,i+2,c] for i,c in enumerate(w)],claim='distance',distance=p[-1]),evidence=dict(S=[1]*n,T=[1]*n,P=p,path=list(range(1,n)))))
def poly(coeff,p=2,s=0):return obj(dict(question=dict(coefficients=coeff,claim='eisenstein'),evidence=dict(prime=p,shift=s)))
def mod(coeff,rows):return obj(dict(question=dict(coefficients=coeff,claim='mod'),evidence=dict(rows=rows)))
# Primary pairs retain exact original inputs including grants.
rows=[]
for k in ('08','09','10','12'):
 f=next((q/'tree/examples').glob(k+'*/input-1.json')).parent
 for j in (1,2):
  inp=json.loads((f/f'input-{j}.json').read_bytes())
  rows.append(dict(program=k,id=f'example-{j}',input=inp,expected='yes' if j==1 or k=='12' else 'no',cohort='primary'))
extra={'08':[(f'prime-{n}',prime(n),'yes') for n in (13,31,101,1009)],
       '10':[(f'd-{d}',pell(d),'yes') for d in (3,5,13,61)],
       '09':[(f'chain-{n}',walk(n,[(-1 if i%2 else 2) for i in range(n-1)]),'yes') for n in (3,8,20,100)],
       '12':[('eisenstein-shift1',poly([3,-2,1],2,1),'yes'),('eisenstein-degree6',poly([2,0,0,0,0,0,1]),'yes'),('mod-q2',mod([1,1,1],[dict(prime=2,factors=[[1,1,1]])]),'yes'),('mod-quartic-hard',mod([2,1,0,0,1],[dict(prime=3,factors=[[2,1,0,0,1]])]),'yes')]}
# quartic irreducible mod3: no root; check monic quadratic divisors independently.
def rem(f,g,p):
 r=f[:]
 for k in range(len(f)-len(g),-1,-1):
  t=r[k+len(g)-1]%p
  for j,x in enumerate(g):r[k+j]=(r[k+j]-t*x)%p
 return r[:len(g)-1]
assert all(any(rem([2,1,0,0,1],[a,1],3)) for a in range(3))
assert all(any(rem([2,1,0,0,1],[a,b,1],3)) for a in range(3) for b in range(3))
for k,items in extra.items():
 for name,inp,expect in items:rows.append(dict(program=k,id=name,input=inp,expected=expect,cohort='primary'))
for k in ('08','09','10','12'):
 base=next(x['input'] for x in rows if x['program']==k and x['id']=='example-1')
 for i in range(50):
  x=copy.deepcopy(base);q0=x['data']['question'];e=x['data']['evidence'];delta=i//5+1;mode=i%5
  if k=='08':
   p=e['proof'];f=p['factors'][0]
   if mode==0:p['g']=q0['n']+delta
   elif mode==1:f['t']+=delta
   elif mode==2:f['k']+=delta
   elif mode==3:f['q']=q0['n']+delta
   else:p['factors'][1]['t']+=delta
  elif k=='10':
   if mode==0:e['a0']+=delta
   elif mode==1:e['period'][0][0]+=delta
   elif mode==2:e['period'][0][1]+=delta
   elif mode==3:e['period'][0][2]+=delta
   else:e['period'].append([1,1,2+delta])
  elif k=='09':
   if mode==0:e['S'][0]=2+delta
   elif mode==1:e['T'][1]=2+delta
   elif mode==2:e['P'][0]+=delta
   elif mode==3:e['path'][0]=1+delta
   else:e['P'][1]=2+delta
  else:
   # 25 Eisenstein faults, 25 modular certificate faults with definite bad field.
   if i<25:
    if i%2:e['shift']=2+i
    else:e['prime']=10+i*2
   else:
    x=mod([1,1,1],[dict(prime=2,factors=[[1,1,1]])]);e=x['data']['evidence']['rows'][0]
    if i%2:e['prime']=10+2*i
    else:e['factors'][0][0]=2+i
  rows.append(dict(program=k,id=f'changed-{i:02}',input=x,expected='no',cohort='changed'))
for k in ('08','09','10','12'):
 a=[json.dumps(x['input'],sort_keys=True) for x in rows if x['program']==k and x['cohort']=='changed'];assert len(a)==len(set(a))==50
out.write_text(json.dumps(rows,ensure_ascii=False,separators=(',',':'))+'\n')
print(len(rows),'primary',sum(x['cohort']=='primary' for x in rows),'changed',sum(x['cohort']=='changed' for x in rows))
