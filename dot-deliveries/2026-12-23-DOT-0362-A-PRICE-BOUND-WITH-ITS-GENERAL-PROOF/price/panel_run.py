import json,pathlib,argparse,hashlib,resource,time
from guard_io import Cap,Refused,compact,sha
import kernel_a as A,kernel_b as B,checker_a,checker_b
from proposer import build_a,build_b
from new_panel import raw
from native_capture import capture,inside
def make(fn,b):
 try:return fn(b),None
 except (A.Unknown,B.Unknown,Cap,MemoryError,RecursionError) as e:return None,'UNKNOWN:'+str(e)
 except (Refused,KeyError,TypeError,ValueError,IndexError,AttributeError) as e:return None,'REFUSED:'+str(e)
def run(row,exe):
 d=row['document'];r=raw(d);assert sha(r)==row['sha256']
 a,p=make(build_a,r);b,q=make(build_b,r)
 try:
  z=B.run(d);model=[z[0],z[1],z[2]]
 except (Exception,) as e:model=['model-error:'+type(e).__name__,None,None]
 out=capture(exe,r,d)
 result={'i':row['i'],'category':row['category'],'sha':row['sha256'],'model':model,'native':out}
 for key,c,err in [('a',a,p),('b',b,q)]:
  if c is None:result[key]={'problem':err};continue
  aa=checker_a.verify(r,c);bb=checker_b.verify(r,c)
  result[key]={'bounds':c['bounds'],'cert_sha':sha(compact(c)),'rows':len(c['table']),'check_a':aa,'check_b':bb,'inside_native':inside(c['bounds'],out)}
 result['model_match']=out['status'] not in ('unknown','pre-entry') and model==[out['status'],out.get('paid'),out.get('width')]
 # Json turns tuple into list, but Python compare before that must normalize.
 if out['status'] not in ('unknown','pre-entry') and model[1] is not None:
  result['model_match']=model[0]==out['status'] and list(model[1])==out.get('paid') and model[2]==out.get('width')
 return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('panel');p.add_argument('exe');p.add_argument('start',type=int);p.add_argument('stop',type=int);args=p.parse_args()
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30))
 exe=pathlib.Path(args.exe).resolve();assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 for i,line in enumerate(pathlib.Path(args.panel).open()):
  if args.start<=i<args.stop:print(json.dumps(run(json.loads(line),exe),ensure_ascii=False,separators=(',',':')),flush=True)
