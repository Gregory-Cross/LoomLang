"""Exact recursive wire-length identity for already enumerated ASCII JSON members.
Not an independent predictor of an unseen run. Ten frozen ordinary records."""
import gzip,json,sys,resource
resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
def size(x):
 if isinstance(x,dict):return 2+max(0,len(x)-1)+sum(size(k)+1+size(v) for k,v in x.items())
 if isinstance(x,list):return 2+max(0,len(x)-1)+sum(map(size,x))
 if x is None:return 4
 if isinstance(x,bool):return 4 if x else 5
 if isinstance(x,int):return len(str(x))
 if isinstance(x,str):return len(json.dumps(x,ensure_ascii=False).encode('utf8'))
 raise ValueError('non-E3 type')
n=0
with gzip.open(sys.argv[1],'rt') as f:
 for l in f:
  name,obs,text=json.loads(l)
  if obs!='ordinary':continue
  lines=text.splitlines();b=len(text.encode());p=sum(size(json.loads(x))+1 for x in lines)
  print(name,len(lines),p,b,p-b);n+=1
  if n==10:break
