from pathlib import Path
import hashlib,json,sys,runpy
sys.set_int_max_str_digits(0)
w=Path(sys.argv[1]);o=w/'proth';o.mkdir();(o/'starts').mkdir()
tree=w/'tree';mk=runpy.run_path(str(tree/'examples/run.py'))['make_start'];p=json.loads((tree/'examples/16-proth-prime/program.json').read_text())
plan=[]
def add(name,n,k,e,a,d):
 assert 0<k<2**e and k%2==1 and 0<a<n and n==k*2**e+1 and pow(a,(n-1)//2,n)==n-1 and len(str(n))==d
 _,b,_=mk(p,'value',dict(data=[n,k,e,a],grant={'W':10**7,'C':10**7}),'a4-pair');doc=json.loads(b);doc['batch']='proth643';doc['start']=name;doc['selection']=[doc['program']['entry'],'entry',1];b=json.dumps(doc,separators=(',',':')).encode();(o/'starts'/(name+'.json')).write_bytes(b)
 plan.append(dict(name=name,pair=name,group='proth',size=d,arm='E4',expected=1,drawn=False,start_sha=hashlib.sha256(b).hexdigest(),start_bytes=len(b),n=n,k=k,e=e,a=a))
for d,need in [(10,34),(50,33),(100,33)]:
 lo=10**(d-1);hi=10**d;e=lo.bit_length()-9;step=1<<e;k=((lo-1+step-1)//step)|1;j=0
 for i in range(20000):
  n=k*step+1
  if n>=hi or k>=step:break
  a=next((a for a in range(2,13)if pow(a,(n-1)//2,n)==n-1),None)
  if a is not None:
   add(f'proth-{d}-{j}',n,k,e,a,d);j+=1
   if j>=need:break
  k+=2
 print(d,j,need)
x=json.loads((tree/'examples/16-proth-prime/input-1.json').read_text())['data'];add('proth-shelf-50',*x,len(str(x[0])))
(o/'PLAN.json').write_text(json.dumps(plan,separators=(',',':'))+'\n')
