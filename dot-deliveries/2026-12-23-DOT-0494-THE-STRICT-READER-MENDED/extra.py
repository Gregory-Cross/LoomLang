import copy,json,subprocess,re
from panel import base,dump,six
from compare import actual,q
import reader
from variants import norm
def deep():
 x=copy.deepcopy(base);x['start']='deep';x['grant']={'W':0,'C':0};f=x['program']['definitions']['d']
 for j in range(1999):
  a='s'+str(j);f['sites'][a]=['length','l' if j==0 else 's'+str(j-1)]
 f['root']='s1998'
 return x
def run():
 x=deep();z=reader.classify(dump(x));a=actual(x,'ordinary');print(json.dumps(['deep2000',z,a,norm(z)==norm(a)]))
 x=copy.deepcopy(base);b=dump(x)+b' '*8000001
 print(json.dumps(['counted-text-reader',len(b),reader.classify(b)]))
 for j in range(30):
  for pair in (0,1):
   for k in ('escape','duplicate','depth','mode-spelling','absent-whole-grant'):
    x=copy.deepcopy(base);x['start']=f'extra-{k}-{j}-{pair}';x['pool']['three']=j+3
    if pair:x['grant']={}
    if k=='mode-spelling':x['admission_mode']='program-choice-roots'
    if k=='absent-whole-grant':del x['grant']
    b=dump(x)
    if k=='escape':b=b.replace(b'"D494"',b'"D\\u003494"',1)
    if k=='duplicate':b=b[:-1]+b',"start":"two"}'
    if k=='depth':b=b.replace(b'"three":'+str(j+3).encode(),b'"three":'+b'['*65+b'0'+b']'*65)
    pred=reader.classify(b)
    r=subprocess.run([str(q/'new-build/evaluator'),'D494/'+x['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True,timeout=8)
    a=['refused'] if r.returncode==2 and not r.stdout else ['incomplete',r.returncode]
    print(json.dumps([x['start'],pred,a,pred[0]==a[0]]))
 for root in ('literal','builtin'):
  x=six(5);x['start']=root
  if root=='literal':x['program']['definitions']['d']['sites']['l']=['literal','bad']
  else:x['builtin_pool']=['bad']
  z=reader.classify(dump(x));a=actual(x,'ordinary');print(json.dumps([root,z,a,norm(z)==norm(a)]))
if __name__=='__main__':run()
